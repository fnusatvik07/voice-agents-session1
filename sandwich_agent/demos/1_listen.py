"""DEMO 1 · LISTEN: voice -> text, with LangChain's `_stt_stream` (main.py).

    make listen        a recorded customer
    make listen-mic    YOUR voice (Ctrl+C to stop)

stt_chunk  = AssemblyAI's live guess while the person is still talking
stt_output = the final sentence, once AssemblyAI is sure they stopped
"""
import asyncio
import sys

from _common import CUSTOMER_TURNS, Printer, packets_from_mic, packets_from_wav

from main import _stt_stream                     # LISTEN, from main.py


async def run():
    voice = packets_from_mic() if "--mic" in sys.argv else packets_from_wav(CUSTOMER_TURNS[:1])
    printer = Printer()
    async for event in _stt_stream(voice):       # voice pieces in -> messages out
        printer.show(event)


if __name__ == "__main__":
    try:
        asyncio.run(run())
    except KeyboardInterrupt:
        pass
