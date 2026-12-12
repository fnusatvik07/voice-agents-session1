"""Small helpers shared by the demo scripts (NOT part of the agent itself).

They let each demo:
  * import the project's files (main.py, events.py ...) from the folder above,
  * read a recording, or listen to your real microphone,
  * play audio on your speakers,
  * print events in colour.
"""

import asyncio
import os
import sys
import time
import wave
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent          # .../sandwich_agent
ROOT = PROJECT.parent                                     # .../voice-agents
sys.path.insert(0, str(PROJECT))                          # so `import main` works
os.chdir(PROJECT)

from dotenv import load_dotenv  # noqa: E402

load_dotenv(ROOT / ".env")

AUDIO = ROOT / "assets" / "audio"
CUSTOMER_TURNS = [AUDIO / "turn1_greeting.wav", AUDIO / "turn2_add.wav", AUDIO / "turn3_confirm.wav"]

PACKET_MS = 100                    # the browser sends one packet every 100 ms
IN_RATE = 16_000                   # we send 16,000 measurements per second
PACKET_BYTES = IN_RATE * 2 * PACKET_MS // 1000   # = 3,200 bytes per packet
OUT_RATE = 24_000                  # Cartesia sends back 24,000 measurements per second

# ---- colours for the terminal ------------------------------------------------------------
C = {"teal": "\033[36m", "violet": "\033[35m", "amber": "\033[33m", "grey": "\033[90m",
     "blue": "\033[94m", "green": "\033[92m", "bold": "\033[1m", "red": "\033[31m", "end": "\033[0m"}


def say(colour: str, label: str, text: str = "") -> None:
    print(f"{C[colour]}{C['bold']}{label:<13}{C['end']}{C[colour]}{text}{C['end']}", flush=True)


# ---- audio in ------------------------------------------------------------------------------
def read_wav(path) -> bytes:
    with wave.open(str(path)) as w:
        assert w.getframerate() == IN_RATE and w.getsampwidth() == 2 and w.getnchannels() == 1
        return w.readframes(w.getnframes())


async def packets_from_wav(paths, then_silence_s: float = 3.0):
    """Send recordings exactly like a live microphone: one 3,200-byte packet every 100 ms."""
    for path in paths:
        pcm = read_wav(path)
        for i in range(0, len(pcm), PACKET_BYTES):
            yield pcm[i:i + PACKET_BYTES]
            await asyncio.sleep(PACKET_MS / 1000)
        # a real microphone never stops: keep sending silence while the agent answers
        for _ in range(int(then_silence_s * 1000 / PACKET_MS)):
            yield b"\x00" * PACKET_BYTES
            await asyncio.sleep(PACKET_MS / 1000)


async def packets_from_mic(seconds: float | None = None):
    """Your real microphone, as 3,200-byte packets every 100 ms (needs `sounddevice`)."""
    import sounddevice as sd

    loop = asyncio.get_running_loop()
    queue: asyncio.Queue[bytes] = asyncio.Queue()

    def on_audio(data, frames, t, status):          # called by the sound card, ~10 times a second
        loop.call_soon_threadsafe(queue.put_nowait, bytes(data))

    start = time.time()
    with sd.RawInputStream(samplerate=IN_RATE, channels=1, dtype="int16",
                           blocksize=IN_RATE * PACKET_MS // 1000, callback=on_audio):
        say("grey", "[mic]", "listening... speak now (Ctrl+C to stop)")
        while seconds is None or time.time() - start < seconds:
            yield await queue.get()


# ---- audio out -----------------------------------------------------------------------------
class Speaker:
    """Plays audio bytes on your speakers as they arrive, without slowing the agent down."""

    def __init__(self, rate: int = OUT_RATE):
        self.silent = bool(os.getenv("NO_SOUND"))       # NO_SOUND=1: don't play (for testing)
        if self.silent:
            return
        import queue, threading
        import sounddevice as sd
        self.stream = sd.RawOutputStream(samplerate=rate, channels=1, dtype="int16")
        self.stream.start()
        self.queue = queue.Queue()
        self.thread = threading.Thread(target=self._play_forever, daemon=True)
        self.thread.start()

    def _play_forever(self):
        while (audio := self.queue.get()) is not None:
            self.stream.write(audio)

    async def play(self, audio: bytes) -> None:
        if self.silent:
            return
        self.queue.put(audio)            # returns immediately; a background thread plays it

    def close(self) -> None:
        if self.silent:
            return
        self.queue.put(None)             # let the queued audio finish, then stop
        self.thread.join()
        self.stream.stop(); self.stream.close()


def save_wav(path, audio: bytes, rate: int = OUT_RATE) -> None:
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate); w.writeframes(audio)


# ---- one printer for every demo: the same lines you see on the slides ----------------------
#   +6.7s  LISTEN  stt_output   Hi there! Can I get a turkey sandwich?
#   +7.5s  THINK   tool_call    add_to_order({'item': 'turkey sandwich', 'quantity': 1})
#   +8.1s  THINK   reply        Got it. Anything else?
#   +8.3s  SPEAK   first sound  1.6 s after the customer finished
STAGE = {"stt_chunk": ("blue", "LISTEN"), "stt_output": ("blue", "LISTEN"),
         "tool_call": ("violet", "THINK"), "tool_result": ("violet", "THINK"),
         "agent_chunk": ("green", "THINK"), "agent_end": ("green", "THINK"), "tts_chunk": ("amber", "SPEAK")}


class Printer:
    def __init__(self, show_guesses=True):
        self.start = time.time()
        self.show_guesses = show_guesses
        self.heard_at = None          # when the final sentence arrived (for "first sound")
        self.in_reply = False

    def line(self, colour, stage, label, text=""):
        if self.in_reply:
            print()
            self.in_reply = False
        t = f"+{time.time() - self.start:4.1f}s"
        print(f"{C['grey']}{t}{C['end']}  {C[colour]}{C['bold']}{stage:<7}{C['end']}{C[colour]}{label:<13}{C['end']}{text}", flush=True)

    def show(self, event):
        colour, stage = STAGE.get(event.type, ("grey", ""))
        if event.type == "stt_chunk" and self.show_guesses:
            self.line("grey", stage, "stt_chunk", event.transcript)
        elif event.type == "stt_output":
            self.line(colour, stage, "stt_output", event.transcript)
            self.heard_at = time.time()
        elif event.type == "tool_call":
            self.line(colour, stage, "tool_call", f"{event.name}({event.args})")
        elif event.type == "tool_result":
            self.line(colour, stage, "tool_result", event.result)
        elif event.type == "agent_chunk":
            if not self.in_reply:
                self.line(colour, stage, "reply")
                print(" " * 27, end="")
                self.in_reply = True
            print(f"{C['green']}{event.text}{C['end']}", end="", flush=True)
        elif event.type == "agent_end":
            if self.in_reply:
                print()
                self.in_reply = False
        elif event.type == "tts_chunk" and self.heard_at:
            self.line(colour, stage, "first sound", f"{time.time() - self.heard_at:.1f} s after the customer finished")
            self.heard_at = None
