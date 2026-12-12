"""Small helpers shared by every stage of the voice pipeline.

- merge_async_iters: copied from the official LangChain demo (run N async iterators concurrently)
- resample_pcm16:    convert 16 kHz mic audio to the 24 kHz OpenAI Realtime expects
- SentenceChunker:   turn a token stream into speakable sentences (streaming TTS)
- wav helpers:       read/write the fixture files used by the notebooks
"""

from __future__ import annotations

import asyncio
import re
import wave
from pathlib import Path
from typing import Any, AsyncIterator, Iterator, TypeVar

import numpy as np

T = TypeVar("T")


async def merge_async_iters(*aiters: AsyncIterator[T]) -> AsyncIterator[T]:
    """Yield items from several async iterators as soon as any of them produces one."""
    queue: asyncio.Queue[Any] = asyncio.Queue()
    sentinel = object()

    async def producer(aiter: AsyncIterator[Any]) -> None:
        async for item in aiter:
            await queue.put(item)
        await queue.put(sentinel)

    async with asyncio.TaskGroup() as tg:
        for aiter in aiters:
            tg.create_task(producer(aiter))

        finished = 0
        while finished < len(aiters):
            item = await queue.get()
            if item is sentinel:
                finished += 1
            else:
                yield item


# --------------------------------------------------------------------------- audio
def resample_pcm16(pcm: bytes, src_rate: int, dst_rate: int) -> bytes:
    """Linear-interpolation resampler for mono 16-bit PCM (good enough for speech)."""
    if src_rate == dst_rate or not pcm:
        return pcm
    x = np.frombuffer(pcm, dtype=np.int16)
    n = max(1, int(round(len(x) * dst_rate / src_rate)))
    y = np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x)
    return y.astype(np.int16).tobytes()


def read_wav(path: str | Path) -> tuple[bytes, int]:
    with wave.open(str(path), "rb") as w:
        assert w.getnchannels() == 1 and w.getsampwidth() == 2, "expect mono 16-bit"
        return w.readframes(w.getnframes()), w.getframerate()


def write_wav(path: str | Path, pcm: bytes, rate: int) -> None:
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(pcm)


def chunk_bytes(pcm: bytes, rate: int, ms: int = 100) -> Iterator[bytes]:
    """Split PCM into fixed-duration frames, exactly like the browser AudioWorklet does."""
    step = int(rate * ms / 1000) * 2
    for i in range(0, len(pcm), step):
        yield pcm[i : i + step]


# --------------------------------------------------------------------------- text
_SENTENCE_END = re.compile(r"(?<=[.!?])\s+")


class SentenceChunker:
    """Buffer LLM tokens and release whole sentences.

    Why: TTS sounds unnatural if you feed it 3-character fragments, but waiting
    for the *entire* reply (what the official Python demo does) adds the full
    LLM generation time to your latency. Sentences are the sweet spot.
    """

    def __init__(self, min_chars: int = 12):
        self.buf = ""
        self.min_chars = min_chars

    def push(self, text: str) -> list[str]:
        self.buf += text
        parts = _SENTENCE_END.split(self.buf)
        if len(parts) == 1:
            return []
        ready, self.buf = parts[:-1], parts[-1]
        out: list[str] = []
        carry = ""
        for s in ready:
            carry = f"{carry} {s}".strip()
            if len(carry) >= self.min_chars:
                out.append(carry)
                carry = ""
        if carry:
            self.buf = f"{carry} {self.buf}".strip()
        return out

    def flush(self) -> str:
        out, self.buf = self.buf.strip(), ""
        return out
