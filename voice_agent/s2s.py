"""Speech-to-speech (S2S) agent on the OpenAI Realtime API.

ONE model hears audio and speaks audio. There is no separate STT or TTS call,
but we keep the *same* tools, the *same* system prompt and the *same* event
protocol as the sandwich pipeline, so the browser UI and the offline runner
work unchanged. That makes it an apples-to-apples comparison for students.

    browser 16 kHz PCM --resample--> 24 kHz --> [ gpt-realtime ] --> 24 kHz PCM --> browser
                                                   |  ^
                                         function_call |  function_call_output
                                                   v  |
                                            add_to_order / confirm_order
"""

from __future__ import annotations

import asyncio
import base64
import contextlib
import json
import os
from typing import AsyncIterator

import websockets
from langchain_core.runnables import RunnableGenerator
from langchain_core.utils.function_calling import convert_to_openai_tool

from .agent import SYSTEM_PROMPT, TOOLS
from .config import Settings, settings as default_settings
from .events import (
    AgentChunkEvent,
    AgentEndEvent,
    STTChunkEvent,
    STTOutputEvent,
    ToolCallEvent,
    ToolResultEvent,
    TTSChunkEvent,
    VoiceAgentEvent,
)
from .utils import resample_pcm16

RATE = 24_000
TOOL_FNS = {t.__name__: t for t in TOOLS}


def realtime_tools() -> list[dict]:
    """LangChain/OpenAI-chat tool schema -> Realtime API tool schema (flattened)."""
    out = []
    for t in TOOLS:
        fn = convert_to_openai_tool(t)["function"]
        out.append({"type": "function", "name": fn["name"], "description": fn["description"], "parameters": fn["parameters"]})
    return out


def session_config(s: Settings) -> dict:
    return {
        "type": "realtime",
        "model": s.realtime_model,
        "instructions": SYSTEM_PROMPT,
        "output_modalities": ["audio"],
        "audio": {
            "input": {
                "format": {"type": "audio/pcm", "rate": RATE},
                "noise_reduction": {"type": "near_field"},
                # side-channel transcript of what the user said (for UI/logs only;
                # the model itself listens to the raw audio)
                "transcription": {"model": "gpt-4o-mini-transcribe"},
                "turn_detection": {"type": "semantic_vad", "eagerness": "high", "interrupt_response": True},
            },
            "output": {"format": {"type": "audio/pcm", "rate": RATE}, "voice": s.realtime_voice},
        },
        "tools": realtime_tools(),
        "tool_choice": "auto",
    }


def build_s2s(s: Settings | None = None):
    s = s or default_settings

    async def s2s_stream(audio_stream: AsyncIterator[bytes]) -> AsyncIterator[VoiceAgentEvent]:
        ws = await websockets.connect(
            f"wss://api.openai.com/v1/realtime?model={s.realtime_model}",
            additional_headers={"Authorization": f"Bearer {os.environ['OPENAI_API_KEY']}"},
            max_size=None,
        )
        await ws.send(json.dumps({"type": "session.update", "session": session_config(s)}))

        async def pump_audio():
            async for chunk in audio_stream:
                pcm = resample_pcm16(chunk, s.input_sample_rate, RATE)
                await ws.send(json.dumps({"type": "input_audio_buffer.append", "audio": base64.b64encode(pcm).decode()}))
            await ws.close()

        pump = asyncio.create_task(pump_audio())
        user_partial = ""
        try:
            async for raw in ws:
                m = json.loads(raw)
                kind = m["type"]
                if kind == "conversation.item.input_audio_transcription.delta":
                    user_partial += m.get("delta", "")
                    yield STTChunkEvent.create(user_partial)
                elif kind == "conversation.item.input_audio_transcription.completed":
                    user_partial = ""
                    yield STTOutputEvent.create(m.get("transcript", "").strip())
                elif kind == "response.output_audio_transcript.delta":
                    yield AgentChunkEvent.create(m["delta"])
                elif kind == "response.output_audio.delta":
                    yield TTSChunkEvent.create(base64.b64decode(m["delta"]))
                elif kind == "response.function_call_arguments.done":
                    args = json.loads(m.get("arguments") or "{}")
                    yield ToolCallEvent.create(id=m["call_id"], name=m["name"], args=args)
                    result = str(TOOL_FNS[m["name"]](**args))
                    yield ToolResultEvent.create(tool_call_id=m["call_id"], name=m["name"], result=result)
                    await ws.send(json.dumps({"type": "conversation.item.create", "item": {
                        "type": "function_call_output", "call_id": m["call_id"], "output": result}}))
                elif kind == "response.done":
                    outputs = m.get("response", {}).get("output", [])
                    if any(o.get("type") == "function_call" for o in outputs):
                        # tool results are in the conversation: ask the model to keep talking
                        await ws.send(json.dumps({"type": "response.create"}))
                    else:
                        yield AgentEndEvent.create()
                elif kind == "error":
                    print("[S2S] error:", m.get("error"))
        except websockets.exceptions.ConnectionClosed:
            pass
        finally:
            pump.cancel()
            with contextlib.suppress(asyncio.CancelledError, Exception):
                await pump
            await ws.close()

    return RunnableGenerator(s2s_stream)


if __name__ == "__main__":
    import sys
    from pathlib import Path

    from .offline import run_conversation

    root = Path(__file__).resolve().parent.parent
    wavs = sys.argv[1:] or sorted(str(p) for p in (root / "assets" / "audio").glob("turn*.wav"))
    print(f"S2S model={default_settings.realtime_model} voice={default_settings.realtime_voice}")
    for i, t in enumerate(asyncio.run(run_conversation(build_s2s(), wavs)), 1):
        print(f"\n--- turn {i}\n USER : {t.transcript}\n AGENT: {t.reply}\n TOOLS: {t.tools}\n {t.latency()}  reply_audio={len(t.audio)/48000:.1f}s")
