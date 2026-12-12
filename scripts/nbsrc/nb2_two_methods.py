from nb_common import NB, SETUP, banner


def build():
    nb = NB()
    nb.md(banner("2", "What is a voice agent, and two ways to build one",
                 "What a voice agent does, what happens during one turn of a conversation, and the two ways to wire it up, both tried on real audio.",
                 "#6D28D9"))
    nb.code(SETUP + r'''
import numpy as np, pandas as pd
import matplotlib.pyplot as plt
from voice_agent.utils import read_wav
from voice_agent.viz import play''')

    # ------------------------------------------------------------------ 1
    nb.md(r"""
## Step 1 · What is a voice agent?
A **voice agent** is a program you **talk to**, and it **talks back**. More than a chatbot with a voice, it can also **do things** for you: place an order, book a table, look up an account.

| Where you meet them | What the agent does |
|---|---|
| ordering food by phone | takes the order, adds items, confirms it |
| customer support line | answers questions, checks your account |
| booking an appointment | finds a free slot, books it |
| voice assistant on a phone | answers, sets reminders, controls apps |

In this course we build a **sandwich shop agent** that takes your order.

Whatever the use, every voice agent does the **same three jobs**:
""")
    nb.img("20_what_is_a_voice_agent.png", "Listen → Think → Speak. THINK can also use tools to take actions.", 1000)
    nb.md(r"""
| Job | Goes in | Comes out | In our sandwich shop |
|---|---|---|---|
| **1 · LISTEN** | audio (the bytes from notebook 1) | text | *"Can I get a turkey sandwich?"* |
| **2 · THINK** | text | text + actions | calls `add_to_order("turkey sandwich", 1)` and decides to say *"Got it! Anything else?"* |
| **3 · SPEAK** | text | audio | the customer hears *"Got it! Anything else?"* |

## Step 2 · One turn of a conversation, over time
A **turn** is one back-and-forth: the customer says something, the agent answers. Here is what happens during one turn:
""")
    nb.video("v08_one_turn_latency", "one turn, and where the customer's waiting time comes from.")
    nb.md("The same turn as a still picture:")
    nb.img("21_turn_timeline.png", "The red gap is the time the customer waits. Making it small is the main challenge in voice agents.", 1000)
    nb.md(r"""
1. **The customer speaks.** The agent is already listening and receiving audio packets live.
2. **The customer stops.** There's no Enter key (notebook 1), so the agent waits a moment to be **sure** they're finished.
3. **The agent thinks** about what to do and say.
4. **The agent speaks.**

> **Latency** = the time between the customer stopping and the agent starting to speak. In a normal human conversation this gap is well under a second. Every design choice in voice agents is about keeping it small.

## Step 3 · Two ways to build it
""")
    nb.video("v09_two_ways", "the Sandwich (three parts joined by text) vs Speech-to-Speech (one audio model).")
    nb.img("22_two_ways.png", "Way 1 uses three separate services connected by text. Way 2 uses one model that works directly with audio.", 1000)
    nb.md(r"""
| | Way 1 · **The Sandwich** | Way 2 · **Speech-to-Speech** |
|---|---|---|
| How | three services: LISTEN → THINK → SPEAK | one model does all three |
| What travels between the parts | **text** you can read | nothing; it all happens inside the model |
| Named after | the AI "brain" sits between two audio layers, like the filling in a sandwich | it goes straight from speech to speech |

Now let's **try both** on the same customer:
""")
    nb.code(r'''WAV = AUDIO / "turn1_greeting.wav"
pcm, rate = read_wav(WAV)
print("The customer says (listen):")
play(pcm, rate)''')

    # ------------------------------------------------------------------ 4
    nb.md(r"""
## Step 4 · Way 1, the Sandwich, done by hand
We run each of the three jobs **ourselves, one after another**, and time each one. (Here we use OpenAI for all three to keep it short. The project in notebook 3 uses AssemblyAI to listen and Cartesia to speak.)

### 4a · LISTEN: audio → text
We send the recording to a **speech-to-text** model and get the words back.
""")
    nb.code(r'''from openai import OpenAI
client = OpenAI()

t0 = time.time()
heard = client.audio.transcriptions.create(
    model="gpt-4o-transcribe",          # a speech-to-text model
    file=open(WAV, "rb"),               # the customer's audio
).text
t_listen = time.time() - t0

print(f"heard: {heard!r}")
print(f"took : {t_listen:.2f} s")''')
    nb.md(r"""
### 4b · THINK: text → reply
We give the words to an **LLM** (a text AI model) with instructions about who it is and how to talk. We use the **LangChain** library to call it.
""")
    nb.code(r'''from langchain.chat_models import init_chat_model
llm = init_chat_model("openai:gpt-5.4-mini")      # the AI "brain"

instructions = ("You are a friendly sandwich shop assistant. "
                "Reply in one or two short sentences. No emojis or markdown, because your words will be spoken.")

t0 = time.time()
reply = llm.invoke([("system", instructions), ("user", heard)]).text
t_think = time.time() - t0

print(f"reply: {reply!r}")
print(f"took : {t_think:.2f} s")''')
    nb.md(r"""
> Notice the instruction *"No emojis or markdown"*. The reply will be **spoken**, so `**bold**` or 😀 would be read out loud or cause trouble.

### 4c · SPEAK: text → audio
We send the reply to a **text-to-speech** model and get audio bytes back: the same kind of numbers as in notebook 1.
""")
    nb.code(r'''t0 = time.time()
speech = client.audio.speech.create(
    model="gpt-4o-mini-tts",            # a text-to-speech model
    voice="coral",
    input=reply,
    response_format="pcm",              # raw numbers, 24,000 per second, 2 bytes each
).content
t_speak = time.time() - t0

print(f"got  : {len(speech):,} bytes = {len(speech) / 2 / 24000:.1f} seconds of speech")
print(f"took : {t_speak:.2f} s")
play(speech, 24000)''')
    nb.md("### 4d · How long did the customer wait?")
    nb.code(r'''def wait_chart(parts, title):
    fig, ax = plt.subplots(figsize=(10, 1.6))
    left = 0
    for label, secs, fc, ec in parts:
        ax.barh(0, secs, left=left, color=fc, edgecolor=ec, lw=1.5)
        ax.text(left + secs / 2, 0, f"{label}\n{secs:.2f}s", ha="center", va="center", fontsize=9.5, color=ec, fontweight="bold")
        left += secs
    ax.text(left + 0.05, 0, f"total wait {left:.2f}s", va="center", fontweight="bold")
    ax.set_xlim(0, left * 1.25); ax.set_yticks([]); ax.set_xlabel("seconds")
    ax.set_title(title, loc="left", fontweight="bold"); [ax.spines[s].set_visible(False) for s in ("top", "right", "left")]
    plt.show()
    return left

sandwich_wait = wait_chart([
    ("LISTEN", t_listen, "#CCFBF1", "#0F766E"),
    ("THINK",  t_think,  "#EDE9FE", "#6D28D9"),
    ("SPEAK",  t_speak,  "#FEF3C7", "#B45309"),
], "Way 1 done by hand: each job waits for the previous one")''')

    # ------------------------------------------------------------------ 5
    nb.md(r"""
## Step 5 · Way 2, Speech-to-Speech
Now **one model** (`gpt-realtime`) hears the audio and answers in audio. We keep a live connection open, stream the customer's voice into it, and collect the voice that comes back. (The connection code is a small helper in `voice_agent/s2s.py`; the idea is all that matters here.)
""")
    nb.code(r'''from voice_agent.s2s import build_s2s
from voice_agent.offline import run_conversation     # helper: streams a recording in real time, 100 ms packets

turn = (await run_conversation(build_s2s(), [WAV]))[0]
s2s_wait = turn.latency()["first_audio_ms"] / 1000

print(f"heard : {turn.transcript!r}")
print(f"reply : {turn.reply!r}")
print(f"the agent started speaking {s2s_wait:.2f}s after the customer stopped")
play(bytes(turn.audio), 24000)''')

    # ------------------------------------------------------------------ 6
    nb.md("## Step 6 · Compare")
    nb.code(r'''fig, ax = plt.subplots(figsize=(9, 2.2))
bars = ax.barh(["Way 2 · Speech-to-Speech", "Way 1 · Sandwich (by hand)"], [s2s_wait, sandwich_wait],
               color=["#FCE7F3", "#EDE9FE"], edgecolor=["#BE185D", "#6D28D9"], lw=1.5)
for b in bars:
    ax.text(b.get_width() + 0.05, b.get_y() + b.get_height() / 2, f"{b.get_width():.2f}s", va="center", fontweight="bold")
ax.set_xlabel("seconds the customer waited"); ax.set_title("How long until the customer hears an answer?", loc="left", fontweight="bold")
[ax.spines[s].set_visible(False) for s in ("top", "right")]; plt.show()''')
    nb.md(r"""
| | Way 1 · Sandwich | Way 2 · Speech-to-Speech |
|---|---|---|
| **Speed** | slower when done one after another (fixed in notebook 3) | fast |
| **Hears tone and emotion** | ❌ only the words survive | ✅ |
| **Choose any AI model** | ✅ any LLM | ❌ only a few audio models |
| **Choose any voice or vendor** | ✅ mix and match | ❌ the model's own voices |
| **Easy to check and debug** | ✅ you can read the text between steps | ⚠️ audio in, audio out |
| **Examples** | AssemblyAI / Deepgram → any LLM → Cartesia / ElevenLabs | OpenAI gpt-realtime, Google Gemini Live, Amazon Nova Sonic |

> **When to use which?** Use the **Sandwich** when you need **control**: a specific AI model, readable logs, or a brand voice. Use **Speech-to-Speech** when you need the most **natural, fast** conversation.

## Step 7 · Making the Sandwich fast: streaming
Way 1 was slow because each job **waited** for the previous one to finish completely. A real sandwich agent **streams**: each job starts on the first piece of work it gets.
""")
    nb.video("v11_waiting_vs_streaming", "the same three parts, waiting for each other vs overlapping.")
    nb.img("23_waiting_vs_streaming.png", "With streaming, the agent starts speaking the first sentence while the AI is still writing the rest.", 950)
    nb.md(r"""
That's exactly how the project in notebook 3 is built.

## ✅ Summary
| Step | Idea |
|---|---|
| 1 | A voice agent **listens, thinks (and acts with tools), speaks**. |
| 2 | One **turn** = customer speaks → agent waits to be sure → thinks → speaks. The wait is **latency**. |
| 3 | Two ways: the **Sandwich** (three services joined by text) or **Speech-to-Speech** (one model). |
| 4 | Sandwich by hand: listen + think + speak, each waiting for the previous one. |
| 5–6 | Speech-to-Speech answered faster, but you give up control and choice. |
| 7 | **Streaming** lets the Sandwich overlap its jobs. Next notebook: the full project. |
""")
    return nb
