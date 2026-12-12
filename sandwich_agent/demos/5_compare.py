"""DEMO 5 · TWO WAYS TO BUILD: the Sandwich vs Speech-to-Speech, on the same customer.

    make compare

Way 1 · Sandwich, step by step: LISTEN, then THINK, then SPEAK (each waits for the previous).
Way 2 · Speech-to-Speech: ONE model hears the voice and answers with voice.
Prints how long the customer waits for each, and plays both answers.
"""
import asyncio
import sys
import time

from _common import C, CUSTOMER_TURNS, ROOT, Speaker

sys.path.insert(0, str(ROOT))
from openai import OpenAI                                    # noqa: E402

WAV = CUSTOMER_TURNS[0]
client = OpenAI()


def timed(label, colour, job):
    start = time.time()
    result = job()
    secs = time.time() - start
    shown = f"{len(result):,} bytes of voice" if isinstance(result, bytes) else result[:90]
    print(f"{C[colour]}{C['bold']}{label:<7}{C['end']}{secs:5.2f} s   {C['grey']}{shown}{C['end']}")
    return result, secs


def way1_sandwich():
    print(f"\n{C['bold']}Way 1 · Sandwich, one step after another{C['end']}")
    heard, t1 = timed("LISTEN", "blue", lambda: client.audio.transcriptions.create(
        model="gpt-4o-transcribe", file=open(WAV, "rb")).text)
    reply, t2 = timed("THINK", "green", lambda: client.responses.create(
        model="gpt-4.1-mini",
        instructions="You take sandwich orders. One or two short sentences. No emojis or markdown: it will be spoken.",
        input=heard).output_text)
    voice, t3 = timed("SPEAK", "amber", lambda: client.audio.speech.create(
        model="gpt-4o-mini-tts", voice="coral", input=reply, response_format="pcm").content)
    return voice, t1 + t2 + t3


async def way2_speech_to_speech():
    print(f"\n{C['bold']}Way 2 · Speech-to-Speech, one model{C['end']}")
    from voice_agent.offline import run_conversation       # streams the recording like a live mic
    from voice_agent.s2s import build_s2s                   # OpenAI's realtime model
    turn = (await run_conversation(build_s2s(), [WAV]))[0]
    wait = turn.latency()["first_audio_ms"] / 1000
    print(f"{C['violet']}{C['bold']}{'ONE':<7}{C['end']}{wait:5.2f} s   {C['grey']}heard: {turn.transcript[:40]}… reply: {turn.reply[:40]}…{C['end']}")
    return bytes(turn.audio), wait


def bar(label, secs, colour, longest):
    width = int(40 * secs / longest)
    print(f"  {label:<20} {C[colour]}{'█' * width}{C['end']} {secs:.2f} s")


async def run():
    voice1, wait1 = way1_sandwich()
    voice2, wait2 = await way2_speech_to_speech()
    print(f"\n{C['bold']}How long until the customer hears an answer?{C['end']}")
    longest = max(wait1, wait2)
    bar("Sandwich (by hand)", wait1, "green", longest)
    bar("Speech-to-Speech", wait2, "violet", longest)
    print(f"{C['grey']}(The project streams every step, which brings the Sandwich close to Speech-to-Speech: make agent){C['end']}")
    speaker = Speaker()
    print("\n▶ Sandwich answer");          await speaker.play(voice1); await asyncio.sleep(len(voice1) / 48000 + 0.5)
    print("▶ Speech-to-Speech answer");   await speaker.play(voice2)
    speaker.close()


if __name__ == "__main__":
    asyncio.run(run())
