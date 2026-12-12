"""DEMO 2 · THINK: text -> tool calls + reply, with LangChain's `_agent_stream` (main.py).

    make think

No audio: you TYPE what the customer says. Try:
    Hi, can I get a turkey sandwich with swiss and mustard?
    Make that two. And a ham with cheddar.
    That's all, please confirm.
Empty line = quit. The agent remembers the whole conversation.
"""
import asyncio

from _common import Printer

from events import STTOutputEvent
from main import _agent_stream                   # THINK, from main.py


async def typed_customer():
    """Pretend to be LISTEN: every line you type becomes a finished sentence (stt_output)."""
    while text := (await asyncio.to_thread(input, "\nyou> ")).strip():
        yield STTOutputEvent.create(text)


async def run():
    printer = Printer()
    async for event in _agent_stream(typed_customer()):
        if event.type != "stt_output":           # you already see what you typed
            printer.show(event)


if __name__ == "__main__":
    try:
        asyncio.run(run())
    except (KeyboardInterrupt, EOFError):
        pass
