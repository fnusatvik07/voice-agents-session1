"""Run a whole voice conversation from WAV files - no microphone, no browser.

Audio is streamed in real time (100 ms frames, like the browser does), so the
latency numbers you get here are honest. Used by the notebooks and by
`python -m voice_agent.offline`.
"""

from __future__ import annotations

import asyncio
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import AsyncIterator, Callable

from .utils import chunk_bytes, read_wav, resample_pcm16

FRAME_MS = 100


@dataclass
class Turn:
    user_audio_s: float = 0.0
    speech_end: float = 0.0          # wall-clock when the user stopped talking
    transcript: str = ""
    t_transcript: float | None = None
    t_first_token: float | None = None
    t_first_audio: float | None = None
    t_agent_end: float | None = None
    reply: str = ""
    tools: list[dict] = field(default_factory=list)
    audio: bytearray = field(default_factory=bytearray)

    def latency(self) -> dict[str, float | None]:
        ms = lambda t: None if t is None else round((t - self.speech_end) * 1000)
        return {
            "stt_final_ms": ms(self.t_transcript),
            "llm_first_token_ms": ms(self.t_first_token),
            "first_audio_ms": ms(self.t_first_audio),  # <- what the user feels
            "agent_done_ms": ms(self.t_agent_end),
        }


async def run_conversation(
    pipeline,
    wav_paths: list[str | Path],
    input_rate: int = 16_000,
    on_event: Callable | None = None,
    quiet_after_reply_s: float = 1.5,
) -> list[Turn]:
    turns: list[Turn] = []
    turn_done = asyncio.Event()
    last_audio = 0.0

    async def mic() -> AsyncIterator[bytes]:
        silence = b"\x00" * int(input_rate * FRAME_MS / 1000) * 2
        for path in wav_paths:
            pcm, rate = read_wav(path)
            pcm = resample_pcm16(pcm, rate, input_rate)
            turn = Turn(user_audio_s=len(pcm) / 2 / input_rate)
            turns.append(turn)
            turn_done.clear()
            for frame in chunk_bytes(pcm, input_rate, FRAME_MS):
                yield frame
                await asyncio.sleep(FRAME_MS / 1000)
            # fixtures end with 1.2 s of padding silence; speech ended ~1.2 s before here
            turn.speech_end = time.time() - 1.2
            # keep streaming silence (a real mic never stops) until the agent has replied
            deadline = time.time() + 45
            while not turn_done.is_set() and time.time() < deadline:
                yield silence
                await asyncio.sleep(FRAME_MS / 1000)

    async def watchdog():
        while True:
            await asyncio.sleep(0.1)
            t = turns[-1] if turns else None
            if t and t.t_agent_end and time.time() - max(last_audio, t.t_agent_end) > quiet_after_reply_s:
                turn_done.set()

    wd = asyncio.create_task(watchdog())
    try:
        async for ev in pipeline.atransform(mic()):
            now = time.time()
            t = turns[-1]
            if on_event:
                on_event(ev)
            if ev.type == "stt_output":
                if t.t_transcript is not None:      # VAD split the turn: keep the 1st timing
                    t.transcript += " " + ev.transcript
                else:
                    t.transcript, t.t_transcript = ev.transcript, now
            elif ev.type == "agent_chunk":
                t.t_first_token = t.t_first_token or now
                t.reply += ev.text
            elif ev.type == "tool_call":
                t.tools.append({"name": ev.name, "args": ev.args})
            elif ev.type == "agent_end":
                t.t_agent_end = now
            elif ev.type == "tts_chunk":
                t.t_first_audio = t.t_first_audio or now
                t.audio.extend(ev.audio)
                last_audio = now
    finally:
        wd.cancel()
    return turns
