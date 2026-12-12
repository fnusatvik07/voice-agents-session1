from nb_common import NB, SETUP, banner


def build():
    nb = NB()
    nb.md(banner("1", "What is voice, really?",
                 "From air vibrating to numbers to bytes, one small step at a time, with sounds you can hear.",
                 "#0F766E"))
    nb.code(SETUP + r'''
import numpy as np, pandas as pd
import matplotlib.pyplot as plt
from voice_agent.viz import play

def plot(y, title, rate=16000, dots=False, color="#0F766E", ylim=33000):
    """Draw a list of numbers as a line (x axis = time in milliseconds)."""
    plt.figure(figsize=(11, 2.4))
    plt.plot(np.arange(len(y)) / rate * 1000, y, color=color, lw=1.4, marker="o" if dots else None, markersize=3.5)
    plt.axhline(0, color="#94A3B8", lw=0.8)
    plt.title(title, loc="left", fontweight="bold"); plt.xlabel("time (milliseconds)")
    plt.ylim(-ylim, ylim); plt.show()''')

    # ------------------------------------------------------------------ 1-2
    nb.md(r"""
## Step 1 · What is sound?
When you speak, your vocal cords **vibrate**. They push the air in front of you back and forth, very fast:

```
   push  pull  push  pull  push  pull ...
    ▶     ◀     ▶     ◀     ▶     ◀
 🗣️ ))))))))))))))))))))))))))))))))))))  👂
```
That moving air reaches someone's ear, pushes their eardrum back and forth the same way, and their brain hears it as sound.

> **Sound = air being pushed back and forth.** One "push and pull" is called **one wiggle** (scientists call it a *cycle*).
""")
    nb.video("v01_sound_is_a_wiggle", "your voice pushes the air, and the push travels to the microphone.")
    nb.md(r"""
## Step 2 · What does a microphone do?
A microphone is an **electronic ear**. Inside it is a thin sheet that moves with the air, just like an eardrum.

Again and again, the computer checks: *"Where is the sheet right now?"* and writes the answer down as **a number**:

| Sheet position | Number written down |
|---|---|
| pushed **in** a lot | big positive, e.g. `+20000` |
| pushed in a little | small positive, e.g. `+300` |
| **resting** (silence) | `0` |
| pulled **out** a little | small negative, e.g. `-300` |
| pulled out a lot | big negative, e.g. `-20000` |

So a recording is just **a long list of these numbers**, one for every time the computer checked.
""")
    nb.video("v02_the_mic_measures", "the computer checks the sheet again and again and writes down a number each time.")

    # ------------------------------------------------------------------ 3
    nb.md(r"""
## Step 3 · ⚠️ Two different "per second" numbers. Don't mix them up!
This is the part that confuses everyone, so let's be very clear. There are **two separate things** happening every second:

| | ① **PITCH**: the *sound* | ② **SAMPLE RATE**: the *recording* |
|---|---|---|
| What is counted? | how many times the **air** wiggles each second | how many times the **computer measures** the air each second |
| Who decides it? | the person speaking or singing | the microphone / software settings |
| What it changes | how **high or low** it sounds | how much **detail** we capture |
| Example | note "A" on a piano = **440** wiggles/sec | voice agents = **16,000** measurements/sec |
| Unit | Hz (hertz) | Hz (hertz). Same unit, *different meaning* |

### 🎠 An analogy: a swing and a camera
* A child on a swing goes **back and forth 1 time per second**. That's the **pitch**, a property of the swing.
* You film it with a camera taking **30 photos per second**. That's the **sample rate**, a property of your camera.
* Each photo = **one number**: *"where is the swing right now?"*
* So you get **30 photos for every swing**. Faster camera = smoother video. The swing doesn't care how fast your camera is.

Sound works exactly the same way. Watch the two numbers change separately:
""")
    nb.video("v03_pitch_vs_sample_rate", "PITCH changes the sound. SAMPLE RATE changes how often we measure it.")
    nb.md("The same idea as still pictures:")
    nb.img("11_pitch_vs_sample_rate.png", "Left: the air wiggles 440 times per second (the sound). Right: zoom into ONE wiggle; the computer took about 36 measurements of it.", 1000)
    nb.md("Here is the same idea as a zoom, from 1 whole second down to one single wiggle:")
    nb.img("12_zoom_one_second.png", "1 second → 10 milliseconds → one wiggle. The dots only appear when you zoom all the way in.", 950)

    # ------------------------------------------------------------------ 4
    nb.md(r"""
## Step 4 · Build a beep yourself, one measurement at a time
Let's make a 1-second beep with three settings. Read each comment; it tells you which of the two numbers it is:
""")
    nb.code(r'''SAMPLE_RATE = 16000   # ② RECORDING: the computer measures the air 16,000 times per second
PITCH       = 440     # ① SOUND: the air wiggles 440 times per second (the note "A")
VOLUME      = 8000    # how hard the air is pushed (the biggest allowed number is 32,767)''')
    nb.img("13_one_measurement.png", "For each of the 16,000 measurements we do these 4 steps.", 1000)
    nb.md(r"""
### 4a · *When* does the computer measure?
16,000 times a second means one measurement every **1 ÷ 16,000 second = 0.0625 milliseconds**:
""")
    nb.code(r'''times = np.arange(SAMPLE_RATE) / SAMPLE_RATE      # 0, 1/16000, 2/16000, ... up to 1 second

print("How many measurements in 1 second:", len(times))
print("The first 5 moments (in milliseconds):", (times[:5] * 1000).round(4).tolist())''')
    nb.md(r"""
### 4b · *Where* is the air at each of those moments?
We use `np.sin`. You don't need the math: it's a recipe that draws a **smooth up-and-down wave between -1 and +1**. Multiplying by `PITCH` makes the wave repeat **440 times per second**.

* `+1` = air pushed in all the way, `0` = resting, `-1` = pulled out all the way
""")
    nb.code(r'''position = np.sin(2 * np.pi * PITCH * times)      # where the air is, at each moment (-1 ... +1)
print("Air position at the first 5 moments:", position[:5].round(2).tolist())''')
    nb.md(r"""
### 4c · Turn it into whole numbers using the volume
""")
    nb.code(r'''beep = (position * VOLUME).astype(np.int16)        # e.g. 0.17 × 8000 = 1375
print("The first 5 numbers of our beep:", beep[:5].tolist())''')
    nb.md(r"""
### 4d · Look at ONE full wiggle as a table
One wiggle lasts 1 ÷ 440 = **2.27 milliseconds**. In that time the computer measured **16,000 ÷ 440 ≈ 36 times**. Here are all 36 measurements:
""")
    nb.code(r'''n = round(SAMPLE_RATE / PITCH)                    # ≈ 36 measurements per wiggle
table = pd.DataFrame({
    "measurement #": np.arange(1, n + 1),
    "time (ms)": (times[:n] * 1000).round(4),
    "air position (-1..+1)": position[:n].round(2),
    "number stored": beep[:n],
})
table["picture"] = [("".rjust(int((p + 1) * 10)) + "●") for p in position[:n]]
(table.set_index("measurement #").style
      .format({"time (ms)": "{:.4f}", "air position (-1..+1)": "{:+.2f}"})
      .set_properties(subset=["picture"], **{"font-family": "monospace", "white-space": "pre"}))''')
    nb.md(r"""
Read the table top to bottom: the number **climbs** to about +8,000 (air pushed in), **falls** through 0, drops to about -8,000 (pulled out), and comes back. That's **one wiggle**. Measurement #37 starts wiggle number 2, and so on, 440 times in one second.

The same 36 numbers as dots:
""")
    nb.code(r'''plot(beep[:n], f"ONE wiggle = {n} measurements = 2.27 ms", dots=True)''')
    nb.md("### 4e · Check both numbers in our beep")
    nb.code(r'''wiggles = int(np.sum((beep[:-1] < 0) & (beep[1:] >= 0)))   # count every time the wave crosses 0 going up
print(f"② numbers in the list (measurements) : {len(beep):>6,}   ← SAMPLE_RATE")
print(f"① wiggles counted in the list         : {wiggles + 1:>6,}   ← PITCH")
print(f"   numbers per wiggle                  : {len(beep) / (wiggles + 1):>6.1f}")''')
    nb.md("### 4f · Now listen to those 16,000 numbers")
    nb.code(r'''play(beep, SAMPLE_RATE)''')
    nb.md(r"""
> 🎯 **That's all audio is:** a list of numbers. The speaker pushes its own sheet in and out by those amounts, the air moves, and you hear a beep.

## Step 5 · Change the SOUND (pitch and volume). The sample rate stays 16,000
A small helper makes a beep from the same three settings:
""")
    nb.code(r'''def make_beep(pitch, volume, sample_rate=16000, seconds=1.0):
    times = np.arange(int(sample_rate * seconds)) / sample_rate
    return (volume * np.sin(2 * np.pi * pitch * times)).astype(np.int16)''')
    nb.md("### Change VOLUME → louder or quieter (bigger or smaller numbers)")
    nb.code(r'''quiet = make_beep(pitch=440, volume=1000)
loud  = make_beep(pitch=440, volume=20000)
plot(quiet[:80], "VOLUME = 1,000 (quiet): numbers stay small", dots=True, color="#94A3B8"); display(play(quiet, 16000))
plot(loud[:80],  "VOLUME = 20,000 (loud): numbers get big",   dots=True, color="#B45309"); display(play(loud, 16000))''')
    nb.md("### Change PITCH → higher or lower (faster or slower wiggles)")
    nb.code(r'''low  = make_beep(pitch=220, volume=8000)
high = make_beep(pitch=880, volume=8000)
plot(low[:160],  "PITCH = 220: slow wiggles → low note",   color="#6D28D9"); display(play(low, 16000))
plot(high[:160], "PITCH = 880: fast wiggles → high note", color="#BE185D"); display(play(high, 16000))
print("Measurements per second in BOTH beeps:", len(low), "and", len(high), " ← sample rate didn't change")''')
    nb.md("### VOLUME = 0 → silence (all zeros)")
    nb.code(r'''silence = make_beep(pitch=440, volume=0)
print("first 10 numbers:", silence[:10].tolist())
play(silence, 16000)''')
    nb.md(r"""
| You change… | It belongs to… | The numbers… | You hear… |
|---|---|---|---|
| **VOLUME** ↑ | the sound | get **bigger** | louder |
| **PITCH** ↑ | the sound | wiggle **faster** | higher note |
| VOLUME = 0 | the sound | are all **0** | silence |

## Step 6 · Change the RECORDING (sample rate). The sound stays the same
Now we keep the **sound** fixed and only change **how often the computer measures** it:
""")
    nb.code(r'''smooth_t = np.linspace(0, 0.004, 2000)
fig, axes = plt.subplots(1, 3, figsize=(13, 2.8), sharey=True)
for ax, rate in zip(axes, [16000, 4000, 2000]):
    t = np.arange(0, 0.004, 1 / rate)
    ax.plot(smooth_t * 1000, np.sin(2 * np.pi * 750 * smooth_t), color="#CBD5E1", lw=3, label="the real air (same in all 3)")
    ax.plot(t * 1000, np.sin(2 * np.pi * 750 * t), "o-", color="#0F766E", markersize=4, lw=1, label="what the computer wrote down")
    ax.set_title(f"SAMPLE RATE = {rate:,}\n= {rate // 750} measurements per wiggle", fontweight="bold"); ax.set_xlabel("ms")
axes[0].legend(fontsize=8, loc="lower left")
fig.suptitle("Same sound (PITCH = 750), measured more or less often", x=0.01, ha="left", fontweight="bold")
plt.tight_layout(); plt.show()''')
    nb.md(r"""
Too few measurements per wiggle and the computer **misses the shape**. Hear it on a real voice: same recording, measured fewer and fewer times per second:
""")
    nb.code(r'''from voice_agent.utils import read_wav, resample_pcm16
voice_bytes, voice_rate = read_wav(AUDIO / "turn1_greeting.wav")

for rate in [16000, 8000, 4000, 2000]:
    fewer = resample_pcm16(voice_bytes, 16000, rate)          # keep only `rate` measurements per second
    back  = resample_pcm16(fewer, rate, 16000)                # stretch back so we can play it
    label = {16000: "← what voice agents use", 8000: "← old phone line"}.get(rate, "")
    display(Markdown(f"**SAMPLE RATE = {rate:,}** {label}")); display(play(back, 16000))''')
    nb.md(r"""
> **Simple rule:** you need **at least 2 measurements per wiggle** to capture a sound. The important parts of speech wiggle up to about **8,000 times per second**, so we need **16,000 measurements per second**. That's why voice agents use 16,000. (Music goes higher, so CDs use 44,100.)

## Step 7 · 🎛️ Try it yourself: a sound playground
Change the three numbers at the top of the cell, then run it again (**Shift + Enter**). **PITCH** and **VOLUME** change the *sound*; **SAMPLE RATE** changes the *recording*. You get a new picture and a new sound each time.
""")
    nb.code(r'''PITCH = 440            # how many wiggles per second (try 100 to 3,000)
VOLUME = 8000          # how big each wiggle is (try 0 to 30,000)
SAMPLE_RATE = 16000    # how many measurements per second (try 1000, 2000, 4000, 8000, 16000)

seconds = 1.0
t = np.arange(int(SAMPLE_RATE * seconds)) / SAMPLE_RATE              # the moments we measure
numbers = (VOLUME * np.sin(2 * np.pi * PITCH * t)).astype(np.int16)   # the list of numbers

fig, ax = plt.subplots(figsize=(11, 2.6))
smooth = np.linspace(0, 0.005, 2000)
ax.plot(smooth * 1000, VOLUME * np.sin(2 * np.pi * PITCH * smooth), color="#CBD5E1", lw=3, label="the real air")
shown = t < 0.005
ax.plot(t[shown] * 1000, numbers[shown], "o-", color="#0F766E", ms=4, lw=1, label="what the computer wrote down")
ax.set_ylim(-33000, 33000); ax.set_xlabel("time (milliseconds), first 5 ms only"); ax.legend(loc="upper right", fontsize=8)
ax.set_title(f"PITCH {PITCH} · VOLUME {VOLUME:,} · SAMPLE RATE {SAMPLE_RATE:,}  →  {SAMPLE_RATE / PITCH:.1f} measurements per wiggle",
             loc="left", fontweight="bold", fontsize=10)
plt.show(); plt.close(fig)
print(f"numbers in 1 second: {len(numbers):,}   bytes: {len(numbers) * 2:,}   first 6 numbers: {numbers[:6].tolist()}")
display(play(np.interp(np.arange(16000) / 16000, t, numbers).astype(np.int16), 16000))   # stretched back to 16,000 so every computer can play it''')
    nb.md(r"""
**Things to try in class**
1. Raise **PITCH** from 440 to 2,000 → higher note; the dots get further apart *within each wiggle*, but there are still 16,000 of them per second.
2. Drop **SAMPLE RATE** to 2,000 with PITCH 440 → the dots barely follow the wave, and it sounds rough.
3. Set **PITCH 1,500** and **SAMPLE RATE 2,000** → fewer than 2 measurements per wiggle. The computer writes down the **wrong** wave (listen: the note changes!). This is why you need at least 2 measurements per wiggle.
4. **VOLUME 0** → all zeros, silence.

## Step 8 · From numbers to bytes
""")
    nb.video("v04_numbers_to_bytes", "one measurement (1375) becomes 16 bits, then 2 bytes.")
    nb.md(r"""
Computers only understand **0** and **1**. Each 0 or 1 is called a **bit**.

* **8 bits = 1 byte.** One byte can count from **0 to 255** (256 possible values).
* Our numbers go from -32,768 to +32,767, which is too big for one byte.
* So each number uses **2 bytes = 16 bits**, which gives **65,536** possible values. That's where the range comes from.

This format, *a list of numbers, 2 bytes each*, is called **PCM16**. Almost every voice API speaks it.

Let's take measurement #2 of our beep (`1375`) and turn it into bytes:
""")
    nb.code(r'''number = int(beep[1])                          # 1375
bits = format(number, "016b")

print(f"The number              : {number}")
print(f"In binary (16 bits)     : {bits[:8]} {bits[8:]}")
print(f"Split into 2 bytes      : {int(bits[:8], 2)} and {int(bits[8:], 2)}")
print(f"How the computer stores : {list(np.int16(number).tobytes())}   (small half first, a computer convention)")''')
    nb.code(r'''examples = [0, 1, 300, 1375, -300, 20000, -20000, 32767]
pd.DataFrame({
    "number": examples,
    "meaning": ["silence", "tiny push", "small push", "our measurement #2", "small pull", "big push", "big pull", "biggest push"],
    "2 bytes stored": [list(np.int16(n).tobytes()) for n in examples],
}).set_index("number")''')
    nb.md(r"""
(Negative numbers use a standard computer trick for storing a minus sign inside the bits. You don't need the details; just know every number becomes exactly 2 bytes.)

**So how many bytes is one second of voice?**
""")
    nb.code(r'''print("SAMPLE_RATE × 2 bytes =", 16000, "×", 2, "=", 16000 * 2, "bytes per second")
print("One minute of voice    =", f"{16000 * 2 * 60:,}", "bytes ≈ 1.9 MB")
print("(Notice the PITCH doesn't matter here: a high note and a low note take the same space.)")''')

    # ------------------------------------------------------------------ 8
    nb.md(r"""
## Step 9 · Now look at a real customer's voice
Everything above applies to a real recording. Here is a customer ordering a sandwich:
""")
    nb.code(r'''samples = np.frombuffer(voice_bytes, dtype=np.int16)    # bytes → numbers (2 bytes each)

print("Sample rate (measurements per second):", voice_rate)
print("Total numbers                        :", f"{len(samples):,}")
print("Length                               :", round(len(samples) / voice_rate, 2), "seconds")
print("Total bytes                          :", f"{len(voice_bytes):,}  (= numbers × 2)")
print("Some of the numbers                  :", samples[8000:8012].tolist())
play(voice_bytes, voice_rate)''')
    nb.code(r'''seconds = np.arange(len(samples)) / voice_rate
plt.figure(figsize=(11, 2.8))
plt.plot(seconds, samples, color="#0F766E", lw=0.4)
plt.axvspan(seconds[-1] - 1.2, seconds[-1], color="#FEF3C7", label="silence at the end")
plt.title("The whole sentence: 111,200 numbers. Tall = loud, flat = quiet", loc="left", fontweight="bold")
plt.xlabel("seconds"); plt.legend(loc="upper right"); plt.show()''')
    nb.md(r"""
Zoom into **20 milliseconds** (320 measurements). A real voice isn't one clean wiggle like our beep: it's **many pitches mixed together** (the low hum of the voice plus the higher sounds of each letter):
""")
    nb.code(r'''zoom = samples[16000:16320]
fig, axes = plt.subplots(1, 2, figsize=(13, 2.6))
axes[0].plot(beep[:320], color="#94A3B8", marker="o", markersize=2); axes[0].set_title("Our beep: ONE pitch (clean)", fontweight="bold")
axes[1].plot(zoom, color="#0F766E", marker="o", markersize=2);       axes[1].set_title("Real voice: MANY pitches mixed", fontweight="bold")
for ax in axes: ax.set_xlabel("measurement # (320 measurements = 20 ms)")
plt.tight_layout(); plt.show()''')

    # ------------------------------------------------------------------ 9
    nb.md(r"""
## Step 10 · 🎤 Now record YOUR voice
Everything we did with the customer's recording works on your own voice. Run the cell, then **speak for 4 seconds** (say something like *"Can I get a turkey sandwich?"*).

*(The first time, your computer may ask for microphone permission. If there's no microphone, the cell uses the customer recording instead.)*
""")
    nb.code(r'''SECONDS = 4
USE_MY_MIC = not os.getenv("NB_BUILD")        # automatic builds have no one to speak

my_voice = None
if USE_MY_MIC:
    try:
        import sounddevice as sd
        print("🎤 Recording... speak now!")
        recording = sd.rec(int(SECONDS * 16000), samplerate=16000, channels=1, dtype="int16")   # 16,000 measurements/s, 2 bytes each
        sd.wait()
        my_voice = recording[:, 0].tobytes()
        print("✅ done")
    except Exception as e:
        print("No microphone available:", e)
if my_voice is None:
    my_voice = voice_bytes[: SECONDS * 32000]
    print("(using the customer recording instead)")

mine = np.frombuffer(my_voice, dtype=np.int16)
print(f"numbers recorded : {len(mine):,}  (= {SECONDS} s × 16,000)")
print(f"bytes            : {len(my_voice):,}  (= numbers × 2)")
print(f"loudest number   : {np.abs(mine).max():,}  (the limit is 32,767)")
print(f"some numbers     : {mine[16000:16010].tolist()}")
play(my_voice, 16000)''')
    nb.code(r'''fig, axes = plt.subplots(2, 1, figsize=(11, 4.4))
secs = np.arange(len(mine)) / 16000
axes[0].plot(secs, mine, color="#0F766E", lw=0.4); axes[0].set_title("Your voice: the whole recording", loc="left", fontweight="bold")
loud = int(np.argmax(np.abs(mine)))
z = mine[loud - 160: loud + 160]
axes[1].plot(np.arange(len(z)) / 16, z, "o-", color="#0F766E", ms=2, lw=0.8)
axes[1].set_title("Zoom: 20 ms around your loudest moment (320 measurements)", loc="left", fontweight="bold")
axes[1].set_xlabel("milliseconds"); plt.tight_layout(); plt.show()''')
    nb.md(r"""
**Try it in class:** record yourself **whispering**, then **shouting** → the numbers get smaller or bigger (VOLUME). Record a **low** "ooo", then a **high** "eee" → the zoomed wiggles get slower or faster (PITCH). The number of measurements is always 64,000 for 4 seconds (SAMPLE RATE).

## Step 11 · Text is also bytes. So what's different?
""")
    nb.video("v05_voice_vs_text", "the same sentence as text and as voice.")
    nb.md(r"""
Text is stored as numbers too: every letter has a number code (`H` = 72, `i` = 105…):
""")
    nb.code(r'''word = "Hi"
print("Text  :", word)
print("Bytes :", list(word.encode()), " (one number per letter)")''')
    nb.md("**Your turn:** type what you said in your recording and compare the sizes.")
    nb.code(r'''what_i_said = "Can I get a turkey sandwich?"      # ← change this to what you said
print(f"as text : {len(what_i_said.encode()):>7,} bytes")
print(f"as voice: {len(my_voice):>7,} bytes  →  {len(my_voice) / len(what_i_said.encode()):,.0f} times bigger")''')
    nb.md(r"""
### Side by side
""")
    nb.code(r'''sentence = "Hi there! Can I get a turkey sandwich with swiss cheese, lettuce and mustard?"
pd.DataFrame({
    "": ["What each number means", "Size of the same sentence", "How it arrives", "Do we know when it ends?", "Carries tone and emotion?", "Background noise?"],
    "📝 Text": ["a letter (a symbol)", f"{len(sentence.encode())} bytes", "all at once", "yes, the user presses Enter", "no", "no"],
    "🎤 Voice": ["a measurement of air pressure", f"{len(voice_bytes):,} bytes", "a little at a time, live",
                 "NO: the agent must guess from silence", "yes", "yes: noise, echo, other people"],
}).set_index("")''')
    nb.md(r"""
> **The big ideas**
> 1. Text bytes are **symbols** that a computer can read directly. Voice bytes are **measurements**, so an AI model is needed to work out which words they contain.
> 2. Voice is **thousands of times bigger** than the same words as text.
> 3. There's **no Enter key** in voice. The agent has to listen to silence and guess when you're done. This causes most of the hard problems in voice agents.

## Step 12 · How the voice travels to the agent
""")
    nb.video("v06_packets_travel", "the browser cuts your voice into small packets and sends them while you talk.")
    nb.md(r"""
The browser doesn't wait for you to finish speaking. Every **100 milliseconds** it takes the latest **1,600 measurements** (16,000 × 0.1 s) = **3,200 bytes** and sends them to the server as one small **packet**:
""")
    nb.img("09_voice_journey.png", "From your mouth to the agent.")
    nb.code(r'''from voice_agent.utils import chunk_bytes
packets = list(chunk_bytes(voice_bytes, voice_rate, ms=100))
print(f"This sentence was sent as {len(packets)} packets of {len(packets[0])} bytes each\n")
for i in range(0, len(packets), 5):
    loudness = int(np.abs(np.frombuffer(packets[i], dtype=np.int16)).mean())
    print(f"packet {i:2d}  ({i/10:.1f}s)  {'█' * (loudness // 120) or '· silence'}")''')
    nb.md(r"""
The long bars are packets with speech; the dots are silence. Those last silent packets are how the agent figures out *"the customer has stopped talking, my turn to answer"*.

## Step 13 · There is no Enter key: how does the agent know you finished?
""")
    nb.video("v07_no_enter_key", "the agent listens to the silence and decides when your turn is over.")
    nb.md(r"""
Let's build the simplest possible "end of turn" detector: **count quiet packets in a row**. If we see enough of them, the customer is done.
""")
    nb.code(r'''QUIET = 300            # a packet quieter than this counts as silence
WAIT_PACKETS = 9       # 9 quiet packets in a row = 0.9 s of silence = "they finished"

def find_end_of_turn(audio_bytes):
    quiet_in_a_row = 0
    for i, packet in enumerate(chunk_bytes(audio_bytes, 16000, ms=100)):
        loudness = np.abs(np.frombuffer(packet, dtype=np.int16)).mean()
        quiet_in_a_row = quiet_in_a_row + 1 if loudness < QUIET else 0     # a loud packet resets the count
        if quiet_in_a_row == WAIT_PACKETS:
            return i
    return None

for name, audio in [("customer recording", voice_bytes), ("your recording", my_voice)]:
    i = find_end_of_turn(audio)
    print(f"{name:20s}: " + (f"END OF TURN at packet {i} ({(i + 1) / 10:.1f} s) → the agent may answer now" if i is not None
                              else "never went quiet long enough → the agent keeps listening"))''')
    nb.md(r"""
Change `WAIT_PACKETS` and run again:
* **Smaller** (e.g. 3): the agent answers sooner, but a short pause in the middle of a sentence ends your turn. **It cuts you off.**
* **Bigger** (e.g. 20): it never cuts you off, but you wait 2 seconds for every answer. **It feels slow.**

Real services (like AssemblyAI in our project) are smarter: they also look at the **words** ("Can I get a…" is clearly not finished). But the trade-off is the same one you just saw.

## ✅ Summary
| Step | Idea |
|---|---|
| 1–2 | Sound is air pushed back and forth. A mic writes down how far, as **numbers**. |
| 3 | **PITCH** = how often the *air* wiggles (the sound). **SAMPLE RATE** = how often the *computer* measures (the recording). |
| 4 | Each measurement: *when?* → *where is the air?* → × volume → a number. 16,000 of them = 1 second. |
| 5 | Changing the sound: bigger numbers are **louder**, faster wiggles are **higher**. |
| 6 | Changing the recording: fewer measurements = less detail. Voice needs **16,000/second**. |
| 7 | The playground: PITCH and VOLUME change the sound; SAMPLE RATE changes the recording. |
| 8 | Each number = **2 bytes**, so 1 second = **32,000 bytes**. |
| 9 | A real voice = many pitches mixed together, then silence. |
| 10 | Your own voice is exactly the same: a list of numbers. |
| 11 | Text bytes are letters; voice bytes are measurements. Voice is thousands of times bigger. |
| 12 | Voice travels **live**, in 100 ms packets (3,200 bytes each), to the server. |
| 13 | There's **no Enter key**: the agent decides from the silence when you've finished. Too short cuts people off; too long feels slow. |

**Next:** notebook 2, the two ways an agent turns these bytes into a spoken answer.
""")
    return nb
