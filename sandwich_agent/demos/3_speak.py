"""DEMO 3 · SPEAK: text -> voice, with LangChain's `_tts_stream` (main.py).

    make speak
    make speak TEXT="Any sentence you want to hear."

Sends the text in small pieces (like an LLM writes it), plays the voice as it arrives.
"""
import asyncio
import sys
import time

from _common import C, Speaker

from events import AgentChunkEvent, AgentEndEvent
from main import _tts_stream                     # SPEAK, from main.py

TEXT = " ".join(sys.argv[1:]) or "Got it! One turkey sandwich with swiss and mustard. Anything else?"


async def reply_pieces():
    """Pretend to be THINK: the reply, a few words at a time."""
    for word in TEXT.split():
        yield AgentChunkEvent.create(word + " ")
        await asyncio.sleep(0.05)
    yield AgentEndEvent.create()
    await asyncio.sleep(4)                       # keep the line open while the voice comes back


async def run():
    speaker, start, total = Speaker(), time.time(), 0
    print(f"{C['green']}text:{C['end']} {TEXT}")
    async for event in _tts_stream(reply_pieces()):
        if event.type == "tts_chunk":
            if not total:
                print(f"{C['amber']}{C['bold']}SPEAK  {C['end']}first sound after {time.time() - start:.2f} s")
            total += len(event.audio)
            await speaker.play(event.audio)      # you hear it while more is arriving
    speaker.close()
    print(f"{C['amber']}{C['bold']}SPEAK  {C['end']}{total:,} bytes = {total / 48000:.1f} s of voice")


if __name__ == "__main__":
    asyncio.run(run())
