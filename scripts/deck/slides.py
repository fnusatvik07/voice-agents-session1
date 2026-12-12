"""Generate every slide of the Session 1 deck (dark theme, a picture or video on every slide).

Pictures are written as @img/<name>, videos as @vid/<name> and posters as @post/<name>.
write(mode="publish") swaps them for uploaded blob ids (blobs.json); mode="preview" for local files.
"""
import json, html, pathlib, sys
HERE = pathlib.Path(__file__).parent
DECK = HERE.parent / "deck1" / "project"
ROOT = pathlib.Path("/Users/datasense/Desktop/voice-agents")
BRAND = "Voice Agents Cohort · Session 1"

def img(n):  return f"@img/{n}"
def vid(n):  return f"@vid/{n}"
def post(n): return f"@post/{n}"
def esc(t):  return html.escape(t)

S = []
def add(id, cls, inner, notes): S.append((id, cls, inner, notes))
def kicker(t, c=""): return f'<p class="kicker {c}">{t}</p>'

def card(image, tag, title, body, c=""):
    return f'<div class="card {c}"><img src="{img(image)}" alt=""><div class="in"><p class="tag">{tag}</p><h3 class="{c}">{title}</h3><p class="body">{body}</p></div></div>'

def split(id, kick, title, content, image, alt, notes, kc=""):
    add(id, "split", f'''<div class="txt">{kicker(kick, kc)}
<h2>{title}</h2>
{content}
</div>
<img class="pic" src="{img(image)}" alt="{esc(alt)}">''', notes)

def video_slide(id, part, title, vname, alt, steps, takeaway, notes, kc=""):
    st = "\n".join(f'<div class="step"><p class="n">{i+1}</p><p>{s}</p></div>' for i, s in enumerate(steps))
    add(id, "", f'''{kicker(part + " · Video", kc)}
<h2>{title}</h2>
<div class="vrow">
<img class="vid" src="{post(vname)}" data-video="{vid(vname)}" data-video-sound="on" data-video-loop="off" data-video-start="click" alt="{esc(alt)}">
<div class="side">
<p class="label">What to notice</p>
{st}
<p class="takeaway">{takeaway}</p>
</div>
</div>''', notes)

def divider(id, n, title, line, image, alt, notes):
    add(id, "bleed", f'''<img class="bg" src="{img(image)}" alt="{esc(alt)}">
<div class="txt">
<p class="bignum">{n:02d}</p>
<h1>{title}</h1>
<p class="lede">{line}</p>
</div>''', notes)


def dia(n): return f"@dia/{n}"

import re as _re
KW = r"\b(async def|def|async for|await|yield|return|if|elif|for|in|try|finally|while|import|from|with)\b"

def _paint(text):
    t = esc(text)
    if t.lstrip().startswith("#"):
        return f'<span class="cm">{t}</span>'
    t = _re.sub(r"(&quot;[^&]*?&quot;|&#x27;[^&]*?&#x27;)", r'<span class="st">\1</span>', t)
    return _re.sub(KW, r'<span class="kw">\1</span>', t)

def code_lines(path, picks):
    """picks: substrings (or (substring, marker)) found in order in the file -> numbered lines, gaps shown as a dotted line."""
    lines = (ROOT / path).read_text().splitlines()
    out, i, last = [], 0, None
    for p in picks:
        mark = None
        if isinstance(p, tuple):
            p, mark = p
        j = next(k for k in range(i, len(lines)) if p in lines[k])
        if last is not None and j != last + 1:
            out.append('<div class="gap">⋮</div>')
        m = f'<span class="mk">{mark}</span>' if mark else ""
        out.append(f'<div class="ln{" on" if mark else ""}"><span class="no">{j + 1}</span><span class="tx">{_paint(lines[j])}</span>{m}</div>')
        i, last = j + 1, j
    return "\n".join(out)

def code_slide(id, cls, kick, title, path, picks, callouts, cmd, cmd_note, notes):
    cl = "\n".join(f'<div class="callout"><span class="mk">{i + 1}</span><p>{c}</p></div>' for i, c in enumerate(callouts))
    run = f'<div class="runit"><p><span>$</span> {cmd}</p><small>{cmd_note}</small></div>' if cmd else ""
    add(id, cls, f'''{kicker(kick, cls)}
<h2>{title}</h2>
<p class="file">📄 <b>{path}</b></p>
<div class="codewrap">
<div class="codebox">
{code_lines(path, picks)}
</div>
<div class="callouts">
{cl}
{run}
</div>
</div>''', notes)

def what_slide(id, cls, kick, title, diagram, keys, notes):
    k = "\n".join(f'<div class="key"><h3>{h}</h3><p>{b}</p></div>' for h, b in keys)
    add(id, cls, f'''{kicker(kick, cls)}
<h2>{title}</h2>
<img class="dia" src="{dia(diagram)}" alt="">
<div class="keys">
{k}
</div>''', notes)

P0, P1, P2, P3, P4, P5 = ("Why voice agents", "Part 1 · What voice is", "Part 2 · What a voice agent is",
                          "Part 3 · The Sandwich project", "Part 4 · Your own server", "Part 5 · The market")

# ================================================================ opening
add("cover", "bleed", f'''<img class="bg" src="{img("cover")}" alt="A glowing studio microphone; a ribbon of blue, green and orange light flows from it to a sandwich on a plate.">
<div class="txt">
<p class="kicker">Voice Agents Cohort</p>
<h1>How a voice agent works</h1>
<p class="lede">From air moving in a room to an agent that listens, takes a sandwich order and talks back.</p>
<div class="chips"><p class="chip on">Session 1</p><p class="chip">No background needed</p></div>
</div>''',
"Welcome everyone. Today has no prerequisites at all. We start from what sound physically is, air moving back and forth, and we finish with an agent you can talk to in your browser that takes a real sandwich order. If you have never touched audio or AI before, you are exactly the person this session is for. One thing to remember for the whole day: blue always means listening, green means thinking, and orange means speaking. Those colours never change, in the slides, the videos, or the notebooks.")

AG = [("why", "00", "Why voice agents", "where they are used, and why now"),
      ("voice", "01", "What voice is", "how sound becomes numbers and bytes"),
      ("agent", "02", "What a voice agent is", "listen, think, speak, and two ways to build"),
      ("project", "03", "The Sandwich project", "every part of a real agent's code"),
      ("server", "04", "Your own server", "how the browser and the agent talk"),
      ("market", "05", "The market", "which tools exist and when to use each")]
add("agenda", "", f'''{kicker("Today")}
<h2>Six parts. One working voice agent.</h2>
<div class="grid">
{"".join(f'<div class="gi"><img src="{img(i)}" alt=""><div class="in"><p class="no">{n}</p><h3>{t}</h3><p class="small">{d}</p></div></div>' for i, n, t, d in AG)}
</div>''',
"Here is the plan: six parts. Under each title is the promise: by the end of each part you should be able to explain that thing to a friend in your own words. If you can't, stop me and ask; that's the point of doing it live.")

add("how", "", f'''{kicker("How we learn each idea")}
<h2>Watch it. See it in code. Run it.</h2>
<div class="cards">
{card("watch", "Step 1", "Watch a short video", "A narrated animation explains one small idea, with no code at all.")}
{card("notebook", "Step 2", "See it in the notebook", "The same idea with real numbers and real code. Change a value and see what happens.", "think")}
{card("terminal", "Step 3", "Run it in the terminal", "One short command runs that piece of the real project, live, with real AI services.", "speak")}
</div>''',
"Every idea today comes in three passes. First a short narrated video, so you get the picture without any code. Then we open the notebook and see the very same idea with real numbers. Then, where it makes sense, we run that piece of the project from the terminal with one command. If you get lost in the code, go back to the video in your head: the code is always doing what the video showed.")

# ================================================================ part 0
divider("why-div", 0, "Why voice agents", "People still pick up the phone. Now software can answer it well.", "why",
        "Old telephones ringing on a counter while one glowing headset answers them.",
        "Before any technology, let's ask why anyone builds these. The short answer: a huge amount of business still happens on the phone, and until recently the software that answered phones was frustrating. That has changed.")

add("why-now", "", f'''{kicker(P0)}
<h2>Three parts got good at the same time</h2>
<div class="cards">
{card("listen", "Listening", "Speech-to-text", "Works live now. Words appear while you are still talking, and it can tell when you've finished.", "listen")}
{card("think", "Thinking", "Language models", "Can use tools. They don't just chat; they call your code to place an order or book a slot.", "think")}
{card("speak", "Speaking", "Text-to-speech", "Sounds human and starts talking in a fraction of a second, one sentence at a time.", "speak")}
</div>''',
"You've all used the old phone bots: press 1 for sales, press 2 for support. They were menus because computers couldn't really listen, think, or speak. In the last couple of years all three got good at the same time. Listening is live now. The thinking part, a large language model, can call tools, which just means it can run a function in our code, like add to order. And the speaking part sounds like a person and starts in a fraction of a second. Put the three together and the whole reply comes back in about a second or two. We will measure these exact numbers ourselves in Notebook 2.")

split("use-cases", P0, "Anywhere people already pick up the phone", '''<table class="tbl">
<tr><th>Where</th><th>What the agent does</th></tr>
<tr><td class="k">Restaurants</td><td>takes the order and reads it back</td></tr>
<tr><td class="k">Clinics, salons</td><td>finds a free slot and books it</td></tr>
<tr><td class="k">Support</td><td>answers common questions, checks status</td></tr>
<tr><td class="k">Front desk</td><td>answers, routes the call, takes a message</td></tr>
<tr><td class="k">Sales</td><td>calls back new leads, books a meeting</td></tr>
</table>
<p class="small" style="margin-top:28px">Today we build the first row: a sandwich shop that takes orders by voice.</p>''',
"usecases", "A shelf of small objects: a coffee cup, a tooth figurine, a calendar block, a shopping bag and a headset.",
"Look down the rows and notice that they all have the same shape. The agent listens, it thinks with a couple of tools, and it speaks. Only the tools change. A tool is simply a function the AI is allowed to call: for a restaurant it's add to order, for a clinic it's book appointment. That is why one small project, a sandwich shop, teaches you the pattern for every row on this slide.")

split("roi", P0, "Where the value comes from", '''<div style="display:flex;flex-direction:column;gap:30px;margin-top:44px">
<div><h3 class="speak">Every call answered</h3><p class="body">Nights, weekends and the lunch rush. A missed call is often a lost order.</p></div>
<div><h3 class="listen">Routine calls handled</h3><p class="body">Opening hours, bookings, order status: the repeat questions, with no queue.</p></div>
<div><h3 class="think">People free for hard calls</h3><p class="body">Staff take the complex calls, with the details already written down.</p></div>
</div>
<p class="small" style="margin-top:34px"><b>When not to use one:</b> when a mistake is costly and can't be checked, or callers need a person.</p>''',
"roi", "A small shop window at night with an old phone on the counter glowing and answering by itself.",
"Let's keep this honest. The value is not magic: it's answering more calls, making people wait less, and freeing staff for the calls that actually need a human. Ask the room: which of your own businesses or jobs have calls that fit these? And notice the last line. There are places you should not use one, and in session 2 we'll talk about testing and safety properly.")

# ================================================================ part 1
divider("voice-div", 1, "What voice is", "Before an agent can listen, we need to know what it is listening to.", "voice",
        "A glowing wave of tiny blue spheres travelling towards a studio microphone.",
        "Part 1 is the part nobody usually teaches. Most courses jump straight to code. We are going to look at what a voice actually is, physically, and how it ends up as numbers inside a computer. Once you get this, every line of audio code later on makes sense.")

video_slide("v-sound", P1, "Sound is air moving back and forth", "v01_sound_is_a_wiggle",
  "Animation: a voice box pushes rows of air dots; the push travels across as a wave and moves a thin sheet inside a microphone.",
  ["The voice box pushes and pulls the air: watch the dots.", "The push travels across as a wave. The air itself barely moves.", "The microphone's thin sheet moves in and out with it."],
  "Sound is a wiggle in the air. A microphone feels that wiggle.",
  "Play the video. Then ask: did the dots travel from the speaker to the microphone? No. Each dot only moves a little back and forth. It's the push that travels, like a wave in a stadium crowd. That push reaches the microphone and makes a thin sheet move. Everything else today starts from that sheet moving.", "listen")

video_slide("v-mic", P1, "The microphone turns sound into numbers", "v02_the_mic_measures",
  "Animation: the computer checks the microphone sheet's position again and again and writes each position down as a number.",
  ["The computer checks the sheet's position again and again.", "Each check is written down as one number.", "Pushed in is positive, pulled out is negative, rest is zero."],
  "A recording is just a long list of numbers.",
  "The key sentence here is the last one in the video: the list of numbers IS the sound. There is nothing else hidden in an audio file. If you send those numbers to a speaker, the speaker's sheet moves the same way, and you hear the voice again. For voice agents, the computer takes sixteen thousand of these measurements every second.", "listen")

video_slide("v-pitch", P1, "Pitch and sample rate are different things", "v03_pitch_vs_sample_rate",
  "Animation: a wave with changing pitch on top and dots for the computer's measurements below; with too few measurements the wave's shape is lost.",
  ["Pitch: how often the air wiggles. The speaker decides it.", "Sample rate: how often the computer measures. The computer decides it.", "Too few measurements and the shape is lost."],
  "Pitch belongs to the sound. Sample rate belongs to the recording.",
  "This is the one beginners always mix up, because both are counted per second. Use the swing analogy from the video: the child on the swing is the pitch, the camera taking photos is the sample rate. A higher voice doesn't take more storage, it just wiggles faster. In the notebook's playground, step 7, try pitch 1,500 with sample rate 2,000 and you will hear the note change, because the camera is too slow.", "listen")

video_slide("v-bytes", P1, "Each number is stored as two bytes", "v04_numbers_to_bytes",
  "Animation: one measurement, 1375, is written in bits, split into two bytes, 95 and 5, and repeated 16,000 times per second.",
  ["A bit is a 0 or a 1. Eight bits make one byte.", "One byte only counts to 255, so each measurement uses two.", "This format is called PCM16. You'll see it in the code."],
  "Two bytes, 16,000 times a second: 32,000 bytes for every second of voice.",
  "Don't worry about the binary in detail. The take-home is the arithmetic: two bytes per measurement, sixteen thousand measurements per second, so thirty two thousand bytes per second. When you see pcm underscore s16le or PCM16 in the code later, this is all it means: sixteen-bit numbers, one after the other.", "listen")

add("key-numbers", "withbg", f'''<img class="bg" src="{img("numbers")}" alt="">
{kicker(P1, "listen")}
<h2>One second of voice, in four numbers</h2>
<div class="nums">
<div class="num"><p class="v listen">16,000</p><p class="d">measurements every second. This is the <b>sample rate</b>.</p></div>
<div class="num"><p class="v">×2</p><p class="d">bytes for each measurement. This format is <b>PCM16</b>.</p></div>
<div class="num"><p class="v">32,000</p><p class="d">bytes for one second of voice.</p></div>
<div class="num"><p class="v speak">3,200</p><p class="d">bytes in each small packet the browser sends, ten times a second.</p></div>
</div>
<p class="body" style="margin-top:44px">A high voice and a low voice take <span class="hl">exactly the same space</span>. Only the sample rate decides the size.</p>''',
"Write these four numbers on the board. Sixteen thousand times two is thirty two thousand. A tenth of that is three thousand two hundred, which is the size of every packet the browser sends to our agent. Small detail for the curious: the agent's reply comes back at twenty four thousand measurements per second, so a little higher quality going out than coming in.")

video_slide("v-text", P1, "The same sentence as text and as voice", "v05_voice_vs_text",
  "Animation: the sentence typed as text takes 77 bytes; the same sentence spoken takes 222,400 bytes of air-pressure numbers.",
  ["Text stores one number per letter.", "Voice stores air pressure, 16,000 times a second.", "77 bytes as text, 222,400 bytes as voice."],
  "Nothing in the voice bytes says 'turkey'. An AI has to listen to find the words.",
  "This is why voice is harder than text. The text version is seventy seven bytes and the letters are right there. The voice version is almost three thousand times bigger, and there are no letters in it at all, only pressure measurements. So the first job of any voice agent is to turn those measurements back into words. In Notebook 1, step 11, you will do this comparison with your own sentence.", "listen")

add("statement-ai", "bleed statement", f'''<img class="bg" src="{img("statement")}" alt="A huge glowing blue waveform with faint green spheres hidden inside it.">
<div class="txt" style="width:1000px">
<p class="kicker">Remember this</p>
<h2>A computer can't read the words in a recording. <span class="listen">An AI has to listen for them.</span></h2>
</div>''',
"Pause here and let this land. Everything we build later exists because of this one fact. The listening part of the agent, speech to text, is an AI model whose whole job is to find words inside those numbers.")

video_slide("v-packets", P1, "Your voice travels in small packets", "v06_packets_travel",
  "Animation: every 100 milliseconds the browser sends a packet of 3,200 bytes to the server while the person is still talking.",
  ["The browser doesn't wait for you to finish.", "Every 100 ms it sends the newest sound: one packet.", "Each packet is 1,600 measurements, 3,200 bytes."],
  "The agent starts working while you are still talking.",
  "A packet is just a small bundle of data sent over the network. Ten per second. The important idea is the last one: because packets arrive while you are still speaking, the listening AI can start working before your sentence is finished. That's one of the main reasons modern voice agents feel fast.", "listen")

video_slide("v-enter", P1, "There is no Enter key in voice", "v07_no_enter_key",
  "Animation: a waveform with short pauses mid-sentence and a long silence at the end; only the long silence ends the turn.",
  ["Typing ends with Enter. Talking just stops.", "A short pause to breathe is not the end.", "Enough silence means the customer is done."],
  "Too short and you cut people off. Too long and the agent feels slow.",
  "This is called end of turn detection. When you type, you press Enter. When you talk, the agent has to guess when you're done by listening to silence. In Notebook 1 step 13 we build a tiny detector ourselves with one setting, how many quiet packets to wait for. Set it to 3 and it cuts the customer off mid-sentence. That's a great live moment.", "listen")

def nb(id, kick, title, path, rows, head, image, alt, notes):
    tr = "".join(f'<tr><td class="k {c}">{a}</td><td>{b}</td>' + (f"<td>{d}</td>" if d else "") + "</tr>" for c, a, b, d in rows)
    split(id, kick, title, f'''<p class="body" style="margin-top:22px">Open <code>{path}</code></p>
<table class="tbl"><tr>{"".join(f"<th>{h}</th>" for h in head)}</tr>{tr}</table>''', image, alt, notes)
    i = [s[0] for s in S].index(id)
    s = S[i]
    S[i] = (s[0], s[1], s[2].replace(f'<p class="kicker ">{kick}</p>', f'<p class="badge">{kick}</p>'), s[3])

nb("nb1", "Switch to your laptop", "Notebook 1 · What voice is", "notebooks/1_what_is_voice.ipynb",
   [("", "4", "Build a beep, one measurement at a time", ""),
    ("", "7", "Sound playground: try pitch 1,500 and sample rate 2,000", ""),
    ("", "10", "Record your own voice: whisper, then shout", ""),
    ("", "11", "Your sentence as text and as voice", ""),
    ("", "13", "Build an end of turn detector, set the wait to 3", "")],
   ["Step", "What we do"], "nb1", "A laptop glowing with a blue sound wave.",
   "Switch to your laptop now. In the playground, move the sliders while sound is playing. In step 10 ask a volunteer to whisper and then shout into the microphone and compare the biggest number. In step 13 change WAIT_PACKETS to 3 and watch the detector end the turn in the middle of the sentence, then set it to 30 and watch it wait far too long.")

# ================================================================ part 2
divider("agent-div", 2, "What a voice agent is", "Every voice agent does three jobs: listen, think and speak.", "agent",
        "A glowing blue ear, a green crystal and an orange megaphone in a row, joined by a line of light.",
        "Now that we know what voice is, let's see what an agent does with it. The good news: every voice agent in the world does the same three jobs.")

add("three-jobs", "", f'''{kicker(P2, "think")}
<h2>Listen, think, speak</h2>
<div class="pipe">
<div class="stage"><img src="{img("listen")}" alt=""><h3 class="listen">Listen · STT</h3><p class="small">audio becomes text</p><p class="say">"Can I get a turkey sandwich?"</p></div>
<p class="arr">→</p>
<div class="stage"><img src="{img("think")}" alt=""><h3 class="think">Think · LLM</h3><p class="small">decides, can call our tools</p><p class="say"><code>add_to_order("turkey")</code></p></div>
<p class="arr">→</p>
<div class="stage"><img src="{img("speak")}" alt=""><h3 class="speak">Speak · TTS</h3><p class="small">text becomes audio</p><p class="say">"Got it! Anything else?"</p></div>
</div>''',
"Read the example left to right. The customer says can I get a turkey sandwich. The listening part turns that into text. The thinking part, the LLM, reads it and decides to call our function add to order with turkey. Then it writes a reply, got it, anything else. The speaking part turns that reply into audio. Three new short names to learn: STT, LLM and TTS. That's it.")

split("words", P2, "Five words we use from now on", '''<table class="tbl">
<tr><th>Word</th><th>Plain meaning</th></tr>
<tr><td class="k listen">STT</td><td>speech-to-text: an AI that writes down what it hears</td></tr>
<tr><td class="k think">LLM</td><td>large language model: reads text and writes a reply</td></tr>
<tr><td class="k">Tool</td><td>a function in our code the LLM is allowed to call</td></tr>
<tr><td class="k speak">TTS</td><td>text-to-speech: an AI that reads text out loud</td></tr>
<tr><td class="k" style="color:var(--red)">Latency</td><td>the silence between the customer stopping and the agent's first sound</td></tr>
</table>''', "words", "Five glowing glass blocks in an arc: blue, green, white, orange and red.",
"Leave this slide up for a minute. If anyone asks later what one of these means, come back here. Latency is the one we care about most as engineers: it's the silence after the customer stops talking.", "think")

video_slide("v-turn", P2, "Where the waiting time comes from", "v08_one_turn_latency",
  "Animation: a timeline of one turn; the customer speaks, the agent detects the end, thinks, then speaks; the gap is shown in red.",
  ["First the agent must be sure the customer stopped.", "Then it thinks about what to do and say.", "Then it starts speaking."],
  "The red gap is latency. Keeping it small is the main job.",
  "Each block on this timeline adds waiting. Making sure the customer stopped takes some silence. Thinking takes time. Even starting to speak takes time. The red gap is what the customer experiences as awkward silence. Most of the engineering in voice agents is about shrinking that red gap.", "think")

video_slide("v-two-ways", P2, "Two ways to build a voice agent", "v09_two_ways",
  "Animation: way one stacks speech-to-text, the AI brain and text-to-speech like a sandwich; way two is one model that hears and speaks audio directly.",
  ["Way 1, the Sandwich: three separate parts joined by text.", "Way 2, Speech-to-Speech: one model hears and speaks.", "Sandwich gives control. Speech-to-Speech gives speed."],
  "Today we build the Sandwich, because you can see every step.",
  "The sandwich name is easy to remember: the AI brain is the filling between two layers of audio. Speech to speech is one model, like OpenAI's realtime model, that takes audio in and gives audio out directly. In Notebook 2 we run both on the same customer recording and compare.", "think")

add("compare", "", f'''{kicker(P2, "think")}
<h2>Which one to choose</h2>
<div class="cards">
<div class="card think"><img src="{img("sandwich")}" alt="Three glowing slabs stacked like a sandwich: blue, green, orange."><div class="in">
<h3>The Sandwich</h3>
<p class="body">✓ pick any model and any voice<br>✓ easy to debug: read the text between parts<br>✗ only the words get through, not the tone</p>
<p class="small">AssemblyAI → any LLM → Cartesia</p></div></div>
<div class="card s2s"><img src="{img("orb")}" alt="One glowing violet glass sphere."><div class="in">
<h3>Speech-to-Speech</h3>
<p class="body">✓ fastest: about 0.9 s to first sound in our test<br>✓ hears tone of voice<br>✗ only the model's own voices, harder to debug</p>
<p class="small">OpenAI Realtime, Gemini Live</p></div></div>
</div>''',
"These numbers are from Notebook 2, on the same customer recording. The sandwich in that test wasn't streaming, which is why it took 3.7 seconds. The next video shows how streaming brings it down to around a second. Most production agents today are sandwiches, because companies want control over every step.")

video_slide("v-streaming", P2, "Waiting compared with streaming", "v11_waiting_vs_streaming",
  "Animation: two timelines; when each part waits, first sound comes at 3.7 seconds; when parts overlap, first sound comes at about 1.2 seconds.",
  ["Waiting: each part finishes before the next starts.", "The customer hears nothing until the very end.", "Streaming: speak the first sentence while the rest is written."],
  "Same parts, nothing faster. They just stop waiting for each other.",
  "This is the bridge into the project. The Sandwich project is built entirely around streaming: every part passes along what it has as soon as it has it. Keep this picture in your head when we read the code, because every function we read is written as a stream for exactly this reason.", "think")


add("run-compare", "", f"""{kicker("Run it", "think")}
<h2>Both ways, same customer, in the terminal</h2>
<div class="term" style="margin-top:40px"><div class="bar"><i></i><i></i><i></i></div>
<pre><span class="p">$</span> make compare

<span class="listen">LISTEN</span>  1.91 s   Hi there! Can I get a turkey sandwich with Swiss cheese...
<span class="think">THINK</span>   1.29 s   Sure, one turkey sandwich with Swiss cheese, lettuce and mustard.
<span class="speak">SPEAK</span>   1.72 s   80,640 bytes of voice
<span class="s2s">ONE</span>     0.70 s   one model heard it and answered with voice

  Sandwich (by hand)   <span class="think">████████████████████████████</span> 4.91 s
  Speech-to-Speech     <span class="s2s">████</span> 0.70 s</pre></div>
<p class="body" style="margin-top:30px">Done one step after another, the Sandwich is slow. The project fixes that by <b>streaming</b>: every part starts before the previous one has finished.</p>""",
"Run make compare live. It sends the same recorded sentence two ways. First the Sandwich, step by step: speech to text, then the LLM, then text to speech, each waiting for the one before. Then Speech-to-Speech: one model hears and answers. The numbers change every run; that's normal. The point: done one after another, the Sandwich makes the customer wait several seconds. The next part shows how the real project removes that wait by streaming. Both answers play at the end so the room can hear the difference in voice too.")

# ================================================================ part 3
divider("project-div", 3, "The Sandwich project", "LangChain's voice agent, one stage at a time: what it does, the code, then run it.", "project",
        "A sandwich on a conveyor belt passing blue, green and orange stations.",
        "Now the real code. This is LangChain's sandwich-shop voice agent, in sandwich_agent/main.py, with a few fixes marked ENHANCED. For each stage we do three things: what it does, the code, and we run it in the terminal.")

what_slide("arch", "", P3, "The whole agent is three stages joined together", "b_map_pipe_dark",
  [("1 · LISTEN", "<code>_stt_stream</code> sends the voice to AssemblyAI and gives back text."),
   ("2 · THINK", "<code>_agent_stream</code> runs the LangChain agent on each finished sentence."),
   ("3 · SPEAK", "<code>_tts_stream</code> sends the reply to Cartesia and gives back voice.")],
  "This is the map for the whole part. Three functions in main.py, one per job, and one line at the bottom joins them: pipeline equals LISTEN pipe THINK pipe SPEAK. We'll take them one at a time, always in the same order: what it does, the code, run it.")

what_slide("messages", "", P3, "The stages talk with small labelled messages", "b_belt_events_dark",
  [("A label and some data", "Each message has a <code>type</code>, like <code>stt_output</code>, and what it carries: text, a tool call or voice."),
   ("Pass everything on", "Each stage passes every message it receives to the next one, then adds its own."),
   ("The browser sees it all", "At the end, every message goes to the browser. That's how the page shows each step.")],
  "LangChain calls these messages events; they're defined in events.py. Don't worry about the classes, just the labels. stt_chunk: a guess of what was said so far. stt_output: the final sentence. tool_call: the AI used a tool. agent_chunk: a few words of the reply. tts_chunk: a bit of voice. You'll see these exact names in the terminal and in the browser.")

video_slide("v-pipeline", P3, "Messages moving through three stages", "v10_the_pipeline_events",
  "Animation: messages pass through _stt_stream, _agent_stream and _tts_stream; each stage adds its own and passes every message on to the browser.",
  ["<code>_stt_stream</code> adds what the customer said.", "<code>_agent_stream</code> adds tool calls and reply text.", "<code>_tts_stream</code> adds the reply voice."],
  "Every stage passes all messages on, so the browser sees everything.",
  "Play the video. The names on screen are the real function names in main.py and the real message labels in events.py.")

# ---- LISTEN
what_slide("listen-what", "listen", P3 + " · LISTEN", "LISTEN: voice in, text out", "b_map_listen_dark",
  [("Two jobs at once", "Keep <b>sending</b> voice pieces to AssemblyAI, and keep <b>receiving</b> what it heard."),
   ("A guess, then the final", "<code>stt_chunk</code> while you talk; <code>stt_output</code> once you have finished."),
   ("AssemblyAI decides the end", "It listens for silence to know the customer has stopped talking.")],
  "LISTEN is speech to text, done live. The trick is doing two things at once: sending the voice while receiving the words. If it sent everything first, nothing would come back until the customer finished. The final sentence, stt_output, is the only thing THINK reacts to.")

code_slide("listen-code", "listen", P3 + " · LISTEN", "<code>_stt_stream</code>, line by line", "sandwich_agent/main.py",
  ["async def _stt_stream(", "audio_stream: AsyncIterator[bytes]", ") -> AsyncIterator[VoiceAgentEvent]:",
   ("stt = AssemblyAISTT(sample_rate=16000)", 1), "async def send_audio():",
   ("async for audio_chunk in audio_stream:", 2), "await stt.send_audio(audio_chunk)", "await stt.close()",
   ("send_task = asyncio.create_task(send_audio())", 3), ("async for event in stt.receive_events():", 4), "yield event"],
  ["<b>Connect</b> to AssemblyAI. 16,000 measurements a second, like Notebook 1.",
   "Take each voice piece as it arrives and <b>send</b> it straight away.",
   "Run the sender <b>in the background</b>, so we can listen at the same time.",
   "Meanwhile <b>receive</b> what AssemblyAI heard and give it out with <code>yield</code>."],
  "make listen-mic", "talk, and watch stt_chunk guesses turn into the final stt_output",
  "Walk the four numbered lines. yield means give this one out now. Then run make listen-mic and say a sentence: grey guesses appear while you speak, then the blue final sentence. make listen does the same with the recorded customer.")

# ---- THINK
what_slide("think-what", "think", P3 + " · THINK", "THINK: text in, reply and tool calls out", "b_map_think_dark",
  [("An agent", "An LLM plus <b>instructions</b>, <b>tools</b> and <b>memory</b>, made with LangChain's <code>create_agent</code>."),
   ("Tools", "Normal Python functions the AI may call, like <code>add_to_order</code>. It reads each description."),
   ("Only on a full sentence", "It waits for <code>stt_output</code>, then streams its reply a few words at a time.")],
  "THINK is the LangChain part. An agent is four ingredients: the model, the instructions, the tools, and memory so it remembers earlier sentences in the same call. Tools are just Python functions; the text under each def is what the AI reads to decide when to use it.")

code_slide("think-tools", "think", P3 + " · THINK", "The tools and the agent", "sandwich_agent/main.py",
  [("def add_to_order(item: str, quantity: int) -> str:", 1), ("\"\"\"Add an item to the customer's sandwich order.", 2),
   "return f\"Added {quantity} x {item} to the order.\"",
   "def confirm_order(order_summary: str) -> str:", "\"\"\"Send the final order to the kitchen.",
   ("agent = create_agent(", 3), "model=os.getenv(", "tools=[add_to_order, confirm_order],",
   "system_prompt=system_prompt,", ("checkpointer=InMemorySaver(),", 4), ")"],
  ["A <b>tool</b> is a normal function. The AI fills in <code>item</code> and <code>quantity</code>.",
   "The <b>description</b> tells the AI when to use it.",
   "<code>create_agent</code>: the model, the tools and the instructions together.",
   "<b>Memory</b>, so \"make that two\" makes sense in the next sentence."],
  "make think", "type as the customer and watch the tool calls",
  "Point at add_to_order: it just returns a sentence. The AI decides when to call it by reading the description. Then create_agent: model, tools, system prompt, memory. Run make think and type: can I get a ham sandwich with cheddar. You'll see tool_call add_to_order, then the reply.")

code_slide("think-code", "think", P3 + " · THINK", "<code>_agent_stream</code>, line by line", "sandwich_agent/main.py",
  ["async def _agent_stream(", ("thread_id = str(uuid4())", 1), "async for event in event_stream:", ("yield event", 2),
   ("if event.type == \"stt_output\":", 3), ("stream = agent.astream(", 4), "{\"messages\": [HumanMessage(content=event.transcript)]},",
   "stream_mode=[\"messages\", \"updates\"],", "async for mode, payload in stream:",
   ("yield AgentChunkEvent.create(message.text)", 5), "yield ToolCallEvent.create(", "yield AgentEndEvent.create()"],
  ["One id per phone call: the agent's <b>memory</b> for this caller.",
   "<b>Pass every message on</b>, so nothing gets lost.",
   "Only a <b>finished sentence</b> starts the agent.",
   "Run the agent and get its work <b>as it happens</b>.",
   "Give out each piece of the reply (<code>agent_chunk</code>) and each tool call."],
  "make think", "", 
  "Five lines to point at. The pattern, pass everything on, react to the one you care about, add your own messages, is the same in all three stages.")

# ---- SPEAK
what_slide("speak-what", "speak", P3 + " · SPEAK", "SPEAK: reply text in, voice out", "b_map_speak_dark",
  [("One sentence at a time", "As soon as a sentence is complete, send it to Cartesia. Don't wait for the whole reply."),
   ("Two jobs at once", "Keep <b>sending</b> sentences, and keep <b>receiving</b> voice. <code>merge_async_iters</code> does both."),
   ("Voice in pieces", "<code>tts_chunk</code> messages carry the voice. The browser plays each one as it arrives.")],
  "SPEAK is text to speech. The key trick, one of our fixes: send each finished sentence right away. The customer hears the first sentence while the AI is still writing the second. That's the streaming from the earlier video, in code.")

code_slide("speak-code", "speak", P3 + " · SPEAK", "<code>_tts_stream</code>, line by line", "sandwich_agent/main.py",
  ["async def _tts_stream(", ("tts = CartesiaTTS()", 1), "async def process_upstream()", "buffer = \"\"",
   "async for event in event_stream:", "yield event", "if event.type == \"agent_chunk\":", "buffer += event.text",
   ("*finished, buffer = re.split(", 2), ("await tts.send_text(sentence)", 3), "await tts.end_turn()",
   ("async for event in merge_async_iters(process_upstream(), tts.receive_events()):", 4), "yield event"],
  ["<b>Connect</b> to Cartesia.",
   "Cut off every <b>complete sentence</b> (ends in . ! or ?).",
   "<b>Send it now</b>, while the AI keeps writing.",
   "Pass the messages on <b>and</b> receive the voice, at the same time."],
  "make speak", "type a sentence and hear it, piece by piece",
  "Point at the split line: it cuts off finished sentences from the text collected so far. Then send_text straight away. merge_async_iters runs two loops at once: our messages going through, and Cartesia's voice coming back. Run make speak.")

# ---- join
code_slide("pipe-code", "", P3, "Join them: the whole agent in one line", "sandwich_agent/main.py",
  [("pipeline = (", 1), "RunnableGenerator(_stt_stream)", "| RunnableGenerator(_agent_stream)", ("| RunnableGenerator(_tts_stream)", 2), ")"],
  ["<code>RunnableGenerator</code> wraps each stage so LangChain can join them.",
   "<code>|</code> means <b>feed into</b>: LISTEN → THINK → SPEAK, in the order the sound flows."],
  "make agent", "the whole order, three sentences, spoken aloud (make agent-mic: talk to it)",
  "This is the line we started from. Now every part of it means something. Run make agent: the three recorded sentences go through, you see every message and hear every reply. Then make agent-mic with headphones and order yourself.")

add("terminal", "", f"""{kicker(P3)}
<h2>Every part runs from the terminal</h2>
<div class="term big" style="margin-top:44px"><div class="bar"><i></i><i></i><i></i></div>
<pre><span class="p">$</span> make listen-mic   <span class="dim"># </span><span class="listen">LISTEN</span><span class="dim">: talk, see the text</span>
<span class="p">$</span> make think        <span class="dim"># </span><span class="think">THINK</span><span class="dim">: type, see tool calls and the reply</span>
<span class="p">$</span> make speak        <span class="dim"># </span><span class="speak">SPEAK</span><span class="dim">: type, hear it</span>
<span class="p">$</span> make agent        <span class="dim"># all three: the whole order, spoken</span>
<span class="p">$</span> make agent-mic    <span class="dim"># talk to the whole agent (headphones)</span></pre></div>
<p class="small" style="margin-top:30px">Each command runs the real function from <code>sandwich_agent/main.py</code>. The scripts are in <code>sandwich_agent/demos/</code>.</p>""",
"A recap of the commands. make on its own lists every command. Each one is a few lines in sandwich_agent/demos, importing the real function from main.py.")

# ================================================================ part 4
divider("server-div", 4, "Your own server", "The browser holds the microphone. The server holds the agent. A WebSocket connects them.", "server",
        "Two tin-can telephones joined by a string of light, one by a laptop and one by a server.",
        "So far everything ran in the terminal. A real voice agent lives on a server and the customer talks from a browser or a phone. One small piece of code connects them.")

video_slide("v-websocket", P4, "Why we use a WebSocket", "v12_http_vs_websocket",
  "Animation: HTTP sends a letter and gets one reply before the line closes; a WebSocket stays open while voice goes up and answers come down at the same time.",
  ["HTTP is like letters: one question, one answer, done.", "A WebSocket is like a phone call: the line stays open.", "Voice goes up while answers come down, at the same time."],
  "The browser holds the mic and speaker; the server holds the keys and the agent.",
  "HTTP is what normal web pages use: you ask, you get an answer, the line closes. A WebSocket opens once and stays open, like a phone call. And the API keys stay on the server, never in the browser.")

code_slide("server-code", "", P4, "The server, line by line", "sandwich_agent/main.py",
  [("@app.websocket(\"/ws\")", 1), "async def websocket_endpoint(websocket: WebSocket):", "await websocket.accept()",
   ("async def websocket_audio_stream()", 2), "while True:", "data = await websocket.receive_bytes()", "yield data",
   ("output_stream = pipeline.atransform(websocket_audio_stream())", 3), "async for event in output_stream:",
   ("await websocket.send_json(event_to_dict(event))", 4)],
  ["The browser connects to <code>/ws</code>. One call of this function = one phone call.",
   "The browser's voice pieces, one at a time.",
   "Push them through the <b>pipeline</b>: LISTEN | THINK | SPEAK.",
   "Send <b>every message</b> back to the browser as JSON."],
  "", "",
  "This is the bottom of main.py. Ten lines: accept the call, turn the incoming voice pieces into a stream, push it through the pipeline, send every message back. Agent Studio's server.py is this same code plus a timestamp.")

add("studio", "", f"""{kicker("Live demo")}
<h2>Agent Studio: watch every step while you talk</h2>
<img class="shot" src="{dia("studio")}" alt="Agent Studio: the pipeline boxes, the conversation with tool calls, the order ticket from the database, and the message list.">
<p class="small" style="margin-top:22px"><code>make studio</code> → <code>localhost:8010</code> · 🎤 talk to it, or ▶ play the demo customer · use headphones</p>""",
"Run make studio and open localhost 8010. Click Talk to it, with headphones, and order. Point at each area: the pipeline boxes light up as each stage works, the conversation shows the live transcript and the tool calls, the ticket on the right comes straight from the database, and the right-hand list is every message the server sent. Try asking for roast beef: it's sold out in the database.")

code_slide("studio-shop", "think", P4, "Agent Studio's shop: a database and twelve tools", "agent_studio/shop.py",
  [("def add_to_order(item: str, quantity: int = 1, notes: str = \"\") -> str:", 1), "row = find_item(item)",
   ("if not row[\"in_stock\"]:", 2), "return f\"Sorry, {row['name']} is sold out today.",
   ("con.execute(\"INSERT INTO order_items VALUES", 3), ("TOOLS = [get_menu, todays_special, check_allergens,", 4),
   "add_to_order, change_quantity, view_order, apply_coupon, set_pickup_time,",
   "confirm_order, cancel_order, order_status, store_info]", ("main.agent = agent", 5)],
  ["The same kind of tool, now with notes for toppings.",
   "It <b>checks the database</b>: sold out = refused.",
   "It <b>writes the order</b> to the database.",
   "Twelve tools: menu, specials, allergens, order, coupons, pickup, confirm, cancel, status, shop info.",
   "LISTEN and SPEAK stay LangChain's: <b>only the brain changes</b>."],
  "make studio", "read shop.py → server.py → web/app.js",
  "The only new idea here is that tools can read and write a real database. add_to_order looks the item up in the menu table, refuses it if it's sold out, and inserts the line. The agent gets six tools. And we plug it into LangChain's pipeline by setting main.agent. Then the reading order for the folder: shop.py, server.py, then the page's app.js.")

# ================================================================ part 5
divider("market-div", 5, "The market", "The models, frameworks and platforms you'll hear about, layer by layer.", "market",
        "Four small floating islands, each a different colour, joined by bridges of light.",
        "Last part. There are hundreds of voice AI products and the names change every month. The good news: every one of them fits a layer of what you built today. Let's walk the layers.")

def layer(title, sub, colour, chips):
    c = "".join(f'<p class="c2{" us" if x.startswith("✓") else ""}">{x}</p>' for x in chips)
    return f'<div class="layer" style="--lc:{colour}"><h3>{title}<small>{sub}</small></h3><div class="chips2">{c}</div></div>'

add("stack", "", f"""{kicker(P5)}
<h2>The voice AI stack, layer by layer</h2>
<div class="stack">
{layer("Phone & browser", "how the voice arrives", "#8E8E98", ["✓ WebSocket", "WebRTC", "Twilio", "Telnyx", "Vonage", "Plivo"])}
{layer("1 · Listen", "speech-to-text", "var(--blue)", ["✓ AssemblyAI", "Deepgram", "ElevenLabs Scribe", "Speechmatics", "Cartesia Ink", "OpenAI Whisper"])}
{layer("2 · Think", "the LLM", "var(--lime)", ["✓ OpenAI GPT", "Anthropic Claude", "Google Gemini", "Llama on Groq"])}
{layer("3 · Speak", "text-to-speech", "var(--orange)", ["✓ Cartesia Sonic", "ElevenLabs", "Inworld", "Deepgram Aura", "Rime", "OpenAI TTS"])}
{layer("…or one model", "speech-to-speech", "var(--violet)", ["OpenAI Realtime", "Gemini Live", "Amazon Nova Sonic", "Kyutai Moshi"])}
{layer("The glue", "frameworks", "var(--lime)", ["✓ LangChain", "Pipecat", "LiveKit Agents", "TEN Framework"])}
{layer("All-in-one", "hosted platforms", "var(--orange)", ["Vapi", "Retell", "Bland", "ElevenLabs Agents", "Deepgram Voice Agent", "Synthflow"])}
{layer("Testing", "practice callers, quality checks", "#8E8E98", ["LangSmith", "Coval", "Hamming", "Cekura"])}
</div>
<p class="legend2"><b>✓</b> what we used or showed today</p>""",
"This is the whole map on one slide, and the point is: you already know every layer. The browser and WebSocket brought the voice in. AssemblyAI listened. An OpenAI model thought. Cartesia spoke. LangChain glued it together. Everything else on this slide is an alternative for one of those layers. Platforms like Vapi bundle all the layers for you. Speech-to-speech models replace the middle three with one model. Names change every few months, but the layers don't.")

split("stt-models", P5 + " · Listen", "Speech-to-text: who listens best", """<table class="tbl tight">
<tr><th>Provider · model</th><th>Known for</th></tr>
<tr><td class="k listen">AssemblyAI ✓</td><td>accurate live transcripts, smart end-of-turn detection</td></tr>
<tr><td class="k">Deepgram Nova-3 · Flux</td><td>among the fastest final transcripts; Flux built for voice agents</td></tr>
<tr><td class="k">ElevenLabs Scribe</td><td>very fast final transcripts, many languages</td></tr>
<tr><td class="k">Speechmatics</td><td>strong on accents; can run on your own servers</td></tr>
<tr><td class="k">Cartesia Ink</td><td>streaming speech-to-text from the makers of Sonic</td></tr>
<tr><td class="k">OpenAI Whisper</td><td>open-source; run it yourself for free</td></tr>
</table>
<p class="small" style="margin-top:22px">What matters for a voice agent: <b>time to the final sentence</b>, <b>words it gets wrong</b>, and <b>not cutting people off</b>.</p>""",
"listen", "A glowing blue ear-shaped shell.",
"Benchmarks disagree and each vendor's own test puts itself first, so the honest advice is: try two or three on your own recordings. For a voice agent, three things matter: how fast the final sentence arrives, how many words it gets wrong, and whether it decides too early that the caller has finished. AssemblyAI is what we used. Deepgram is the other common choice when speed matters most. Whisper is the famous open-source one.", "listen")

split("tts-models", P5 + " · Speak", "Text-to-speech: who speaks best", """<table class="tbl tight">
<tr><th>Provider · model</th><th>Known for</th></tr>
<tr><td class="k speak">Cartesia Sonic ✓</td><td>one of the fastest to the first sound</td></tr>
<tr><td class="k">ElevenLabs Flash</td><td>the biggest library of voices and languages</td></tr>
<tr><td class="k">Inworld TTS</td><td>fast and low cost</td></tr>
<tr><td class="k">Deepgram Aura-2</td><td>fast voices built for business calls</td></tr>
<tr><td class="k">Rime</td><td>natural, conversational voices for phone calls</td></tr>
<tr><td class="k">OpenAI TTS</td><td>easy to start; the Cedar voice in our videos</td></tr>
</table>
<p class="small" style="margin-top:22px">What matters: <b>time to the first sound</b>, how <b>natural</b> it sounds, and the <b>price per character</b>.</p>""",
"speak", "An orange megaphone with sound rings.",
"For speaking, the first number to watch is time to the first sound: anything slow here is silence the caller hears. Cartesia, which we used, is one of the fastest. ElevenLabs is the one people pick when they need a particular voice or language. Then price: these are charged per character, which is why the cost meter showed Speak as the biggest share.", "speak")

add("brains", "", f"""{kicker(P5 + " · Think")}
<h2>The brain: an LLM, or one model for everything</h2>
<div class="cards">
<div class="card think"><img src="{img("think")}" alt="A glowing green crystal."><div class="in">
<p class="tag">LLM · the Sandwich</p><h3>Pick any text model</h3>
<p class="body"><b>OpenAI GPT</b> ✓ · <b>Anthropic Claude</b> · <b>Google Gemini</b> · <b>Llama on Groq</b> for speed.<br>Choose a small, fast model: the caller is waiting.</p></div></div>
<div class="card s2s"><img src="{img("orb")}" alt="A violet glass sphere."><div class="in">
<p class="tag">Speech-to-speech · one model</p><h3>Hears and speaks itself</h3>
<p class="body"><b>OpenAI Realtime</b> · <b>Gemini Live</b> · <b>Amazon Nova Sonic</b> · <b>Kyutai Moshi</b> (open).<br>Fastest and hears tone; fewer choices and less control.</p></div></div>
</div>""",
"Two ways again, the same as Part 2. In the Sandwich, the brain is any text model, and for voice you usually want a small fast one, because the caller is waiting. Groq runs open models like Llama very fast. Or skip the Sandwich and use one speech-to-speech model: OpenAI Realtime, which we ran in make compare, Gemini Live, or Amazon Nova Sonic.")

add("frameworks", "", f"""{kicker(P5 + " · Frameworks")}
<h2>Frameworks: the glue, so you don't write it all</h2>
<div class="cards four">
{card("sandwich", "Today ✓", "LangChain", "What we used: three stages joined with <code>|</code>, you see every line.", "think")}
{card("scaffold", "Session 2", "Pipecat", "Open-source Python. A pipeline of processors: our three stages, plus interruptions and phone calls built in.", "listen")}
{card("bricks", "Open source", "LiveKit Agents", "Your agent joins a live audio room (WebRTC). Built-in turn detection; good for video and many people.", "speak")}
{card("platform", "Open source", "TEN Framework", "Agora's open framework for real-time voice and video agents.", "s2s")}
</div>""",
"A framework does the plumbing we wrote by hand: streaming, passing messages, and the hard parts we skipped, like the caller interrupting the agent, and connecting real phone lines. Pipecat is closest to what we built: what we called stages, it calls processors; our messages are its frames. That's where session 2 starts. LiveKit Agents puts your agent into a live audio room, which is great for video or several people.")

add("platforms", "", f"""{kicker(P5 + " · Platforms")}
<h2>Platforms, phone lines and testing</h2>
<div class="cards">
{card("platform", "All-in-one, hosted", "Vapi · Retell · Bland", "Pick the parts in a dashboard, connect a phone number, pay per minute. Fastest to launch, least control. Also: ElevenLabs Agents, Synthflow.", "speak")}
{card("phone", "Phone lines", "Twilio · Telnyx · Vonage · Plivo", "Give your agent a real phone number. The call's audio comes in over a WebSocket, just like our browser.", "listen")}
{card("testing", "Testing", "Coval · Hamming · Cekura · LangSmith", "Practice callers that phone your agent hundreds of times and score the calls, before real customers do.", "think")}
</div>""",
"Three more pieces you'll hear about. Platforms like Vapi and Retell bundle every layer: fastest to launch, but you trade away control and pay per minute. Phone providers like Twilio give your agent a real number; the nice surprise is that phone audio arrives over a WebSocket too, so everything you learned today still applies. And testing tools call your agent hundreds of times with fake customers and score the calls. We'll use them in session 2.")

add("choose", "", f"""{kicker(P5)}
<h2>How to choose</h2>
<div class="choose">
<div class="pick" style="--lc:var(--lime)"><h3>To learn or to own it</h3><p>Build it: <b>LangChain</b> or <b>Pipecat</b>, with your own choice of listen, think and speak. You control every step.</p></div>
<div class="pick" style="--lc:var(--orange)"><h3>To launch this week</h3><p>A platform: <b>Vapi</b> or <b>Retell</b>, plus a phone number. Little code, pay per minute.</p></div>
<div class="pick" style="--lc:var(--violet)"><h3>Fastest, most natural</h3><p>One model: <b>OpenAI Realtime</b> or <b>Gemini Live</b>. Hears tone; fewer choices and less control.</p></div>
<div class="pick" style="--lc:var(--blue)"><h3>Whatever you pick</h3><p><b>Test on your own call recordings.</b> Measure the time to the first sound, and how often it cuts the caller off.</p></div>
</div>""",
"Close the market part with how to choose. If you want to learn, or voice is your product, build it with LangChain or Pipecat. If you need something live this week, a platform like Vapi or Retell. If you want the fastest, most natural conversation and can live with fewer choices, a speech-to-speech model. And whatever you pick, test it on your own call recordings, not on the vendor's benchmark.")

RC = [("v01_sound_is_a_wiggle", "Voice", "air wiggles; a mic measures it 16,000 times a second"),
      ("v06_packets_travel", "Packets", "3,200 bytes, ten times a second, while you talk"),
      ("v07_no_enter_key", "End of turn", "no Enter key, so the agent decides from silence"),
      ("v09_two_ways", "Two ways", "Sandwich for control, Speech-to-Speech for speed"),
      ("v10_the_pipeline_events", "The project", "three streaming stages passing events along"),
      ("v12_http_vs_websocket", "The server", "a WebSocket: audio up, events down")]
add("recap", "", f'''{kicker("Recap")}
<h2>What you can now explain</h2>
<div class="thumbs">
{"".join(f'<div class="th"><img src="{post(v)}" alt=""><div class="in"><h3>{t}</h3><p class="small">{d}</p></div></div>' for v, t, d in RC)}
</div>''',
"Ask students to explain one card each, in their own words, with the slide hidden. If someone gets stuck, play that video again.")

add("next", "", f'''{kicker("Session 2")}
<h2>From a demo to a real phone agent</h2>
<div class="cards four">
{card("scaffold", "Framework", "Pipecat", "Today's agent, rebuilt with a framework.", "think")}
{card("interrupt", "Barge-in", "Interruptions", "When the caller talks over the agent.", "listen")}
{card("phone", "Telephony", "Phone calls", "A real number, and handing off to a person.", "speak")}
{card("testing", "Quality", "Testing and cost", "Practice callers and the price per minute.", "think")}
</div>
<p class="body" style="margin-top:36px"><b>Homework:</b> run <code>make agent-mic</code> and order your own sandwich. Then change one tool and see what happens.</p>''',
"Close by connecting forward. Everything you built by hand today is what the framework does for you in session 2, plus interruptions and real phone calls. For homework, change something small, like adding a tool for drinks, and see if the agent uses it.")

# ================================================================ write
def resolve(text, mode):
    import re
    if mode == "publish":
        B = json.loads((HERE / "blobs2.json").read_text())
        return re.sub(r"@(img|vid|post|dia)/([A-Za-z0-9_]+)", lambda m: B[m.group(1)][m.group(2)], text)
    m = {"img": lambda n: f"file://{HERE}/up2/img_{n}.jpg",
         "post": lambda n: f"file://{ROOT}/assets/videos/posters/{n}.png",
         "vid": lambda n: f"file://{ROOT}/assets/videos/{n}.mp4",
         "dia": lambda n: f"file://{HERE}/up3/{n}.png" if (HERE / "up3" / f"{n}.png").exists() else f"file://{HERE}/up3/{n}.jpg"}
    import re
    return re.sub(r"@(img|vid|post|dia)/([A-Za-z0-9_]+)", lambda x: m[x.group(1)](x.group(2)), text)

def build(mode):
    out = []
    for n, (id, cls, inner, notes) in enumerate(S, 1):
        foot = "" if id == "cover" else f'<div class="foot"><p>{BRAND}</p><p>{n:02d}</p></div>'
        c = f' class="{cls}"' if cls else ""
        out.append((id, resolve(f'<section id="{id}"{c}>\n{inner}\n{foot}\n<aside>{html.escape(notes, quote=False)}</aside>\n</section>\n', mode)))
    return out

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "preview"
    slides = build(mode)
    if mode == "publish":
        for id, h in slides:
            (DECK / "slides" / f"{id}.html").write_text(h)
        json.dump([i for i, _ in slides], open(HERE / "order.json", "w"))
    else:
        css = (DECK / "deck.css").read_text()
        fonts = '<link href="https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;600&display=swap" rel="stylesheet">'
        for k, rng in ((f"q{i}", slides[i*12:(i+1)*12]) for i in range((len(slides)+11)//12)):
            body = "".join(h.replace("<section", '<section style="position:relative;width:1920px;height:1080px;box-sizing:border-box;margin-bottom:20px"', 1) for _, h in rng)
            (HERE / f"{k}.html").write_text(f"<!doctype html><html><head><meta charset=utf-8>{fonts}<style>body{{margin:0;background:#000}} aside{{display:none}} *{{animation:none!important}} {css}</style></head><body>{body}</body></html>")
    print(len(slides), "slides", mode)
