"""DEMO 4 · THE WHOLE AGENT: LangChain's `pipeline` = LISTEN | THINK | SPEAK (main.py).

    make agent         3 recorded customer sentences
    make agent-mic     talk to it yourself (USE HEADPHONES)
"""
import asyncio
import sys

from _common import CUSTOMER_TURNS, Printer, Speaker, packets_from_mic, packets_from_wav

from main import pipeline                        # the three stages joined with |


async def run():
    live = "--mic" in sys.argv
    voice = packets_from_mic() if live else packets_from_wav(CUSTOMER_TURNS, then_silence_s=9)
    printer, speaker = Printer(show_guesses=live), Speaker()
    async for event in pipeline.atransform(voice):
        printer.show(event)
        if event.type == "tts_chunk":
            await speaker.play(event.audio)      # play the agent's voice as it arrives
    speaker.close()


if __name__ == "__main__":
    try:
        asyncio.run(run())
    except KeyboardInterrupt:
        pass
