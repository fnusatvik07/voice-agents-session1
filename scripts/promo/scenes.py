"""New scenes for the two long videos. Each scene -> its own mp4 (1920x1080, 30 fps, voice-over track)."""
import base64, json, math, random, subprocess, sys, wave
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

L = Path("/private/tmp/claude-502/-Users-datasense-Desktop-voice-agents/b6d7825f-cdcd-4390-952c-86d2982b37c6/scratchpad/long")
REC = Path("/private/tmp/claude-502/-Users-datasense-Desktop-voice-agents/b6d7825f-cdcd-4390-952c-86d2982b37c6/scratchpad/promo/rec2")
ROOT = Path("/Users/datasense/Desktop/voice-agents")
FPS, W, H, SR = 30, 1920, 1080, 48000
FD = Path.home() / "Library/Fonts"
def font(w, s): return ImageFont.truetype(str(FD / f"Poppins-{w}.otf"), s)
def mono(s): return ImageFont.truetype("/System/Library/Fonts/Menlo.ttc", s)
BG, INK, INK2, MUTED, CARD, LINE = (14, 14, 17), (242, 240, 234), (200, 198, 192), (142, 142, 152), (26, 26, 32), (44, 44, 52)
BLUE, GREEN, ORANGE, VIOLET, RED = (61, 165, 255), (166, 226, 46), (255, 107, 44), (185, 140, 255), (255, 77, 94)
ease = lambda x: (lambda y: y * y * (3 - 2 * y))(max(0.0, min(1.0, x)))
mixc = lambda a, b, k: tuple(int(a[i] + (b[i] - a[i]) * k) for i in range(3))

def vo_len(name):
    with wave.open(str(L / "vo" / f"{name}.wav")) as w: return w.getnframes() / w.getframerate()
def vo_audio(name):
    with wave.open(str(L / "vo" / f"{name}.wav")) as w: return np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32768

def timeline(names, gap=0.45, lead=0.5, tail=0.8):
    """Place voice lines one after another -> (starts dict, total length)."""
    t, starts = lead, {}
    for n in names:
        starts[n] = t; t += vo_len(n) + gap
    return starts, t - gap + tail

def text(d, xy, s, f, fill=INK, anchor="la"): d.text(xy, s, font=f, fill=fill, anchor=anchor)
def fadein(img, a): return Image.blend(Image.new("RGB", img.size, BG), img, max(0, min(1, a)))
def bg_image(name, t, dur, zoom=0.06, dark=0.55):
    im = Image.open(ROOT / f"assets/images/{name}.png").convert("RGB")
    k = 1 + zoom * (t / max(dur, 0.1)); w, h = int(W * k), int(W * k * im.height / im.width)
    im = im.resize((w, h), Image.LANCZOS).crop(((w - W) // 2, (h - H) // 2, (w - W) // 2 + W, (h - H) // 2 + H))
    return Image.blend(im, Image.new("RGB", (W, H), BG), dark)

def write(name, frame_fn, dur, voice):
    """Render frames + voice-over into L/seg/<name>.mp4"""
    out = L / "seg"; out.mkdir(exist_ok=True)
    fr = out / name; fr.mkdir(exist_ok=True)
    for f in fr.glob("*.jpg"): f.unlink()
    n = int(dur * FPS)
    for i in range(n):
        frame_fn(i / FPS).save(fr / f"{i:05d}.jpg", quality=90)
    mix = np.zeros(int((dur + 1) * SR), np.float32)
    for at, samples in voice:
        i = int(at * SR); j = min(len(mix), i + len(samples)); mix[i:j] += samples[: j - i]
    with wave.open(str(out / f"{name}.wav"), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", str(FPS), "-i", str(fr / "%05d.jpg"), "-i", str(out / f"{name}.wav"),
                    "-c:v", "libx264", "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-ar", str(SR), "-ac", "1",
                    "-t", f"{dur:.3f}", str(out / f"{name}.mp4")], check=True)
    print("wrote", name, round(dur, 1), "s")

# =================================================================== video 1 · intro
def a_intro():
    names = ["a_intro_1", "a_intro_2", "a_intro_3"]
    st, dur = timeline(names, gap=0.6, lead=0.4, tail=1.0)
    rnd = random.Random(7); digits = [rnd.randint(-32768, 32767) for _ in range(400)]
    def frame(t):
        if t < st["a_intro_2"]:                                     # 1. say a sentence: a live waveform
            img = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(img)
            a = ease(t / 0.6)
            text(d, (W // 2, 330), "Say one sentence out loud.", font("Bold", 96), mixc(BG, INK, a), "mm")
            for k in range(96):                                    # bars that move like a voice
                x = 240 + k * 15
                amp = (math.sin(k * 0.35 + t * 7) * 0.5 + 0.5) * (math.sin(k * 0.09 - t * 2.1) * 0.5 + 0.6)
                h = 12 + 230 * amp * ease((t - 0.8) / 0.6)
                d.rounded_rectangle((x, 640 - h / 2, x + 8, 640 + h / 2), 4, fill=mixc(BG, BLUE, 0.5 + 0.5 * amp))
            return img
        if t < st["a_intro_3"]:                                     # 2. 32,000 numbers a second
            lt = t - st["a_intro_2"]
            img = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(img)
            n = int(32000 * ease(lt / 3.2))
            text(d, (140, 330), f"{n:,}", font("Bold", 210), ORANGE)
            text(d, (150, 560), "numbers in one second of your voice", font("Medium", 46), INK2)
            if lt > 4.2: text(d, (150, 650), "no words · no letters · only numbers", font("Medium", 40), mixc(BG, MUTED, ease((lt - 4.2) / 0.5)))
            for col in range(5):                                    # a rain of real-looking measurements
                for row in range(22):
                    v = digits[(col * 37 + row + int(lt * 14)) % len(digits)]
                    y = row * 50 - (lt * 140 % 50)
                    c = mixc(BG, BLUE, 0.25 + 0.6 * (row / 22))
                    text(d, (1240 + col * 130, 20 + y), f"{v:+6d}", mono(26), c)
            return img
        lt = t - st["a_intro_3"]                                     # 3. what this video covers
        img = bg_image("voice", lt, dur - st["a_intro_3"], dark=0.62); d = ImageDraw.Draw(img)
        text(d, (140, 250), "VOICE AGENTS · SESSION 1", font("SemiBold", 30), ORANGE)
        text(d, (140, 300), "What is voice?", font("Bold", 120), INK)
        for i, s in enumerate(["what voice really is", "how a microphone turns it into numbers", "the simple maths every voice agent runs on"]):
            a = ease((lt - 1.2 - i * 1.6) / 0.5)
            if a > 0:
                d.ellipse((146, 498 + i * 78, 170, 522 + i * 78), fill=mixc(BG, [BLUE, GREEN, ORANGE][i], a))
                text(d, (196, 510 + i * 78), s, font("Medium", 46), mixc(BG, INK, a), "lm")
        return fadein(img, min(1, (dur - t) / 0.5))
    write("a_intro", frame, dur, [(st[n], vo_audio(n)) for n in names])

# =================================================================== video 1 · the maths
def a_math():
    names = [f"a_math_{i}" for i in range(9)]
    st, dur = timeline(names, gap=0.55, lead=0.5, tail=1.2)
    def at(n): return st[f"a_math_{n}"]
    def row(d, y, left, right, colour, a, big=False, now=False):
        if a <= 0: return
        f = font("Bold", 64 if big else 54)
        c = mixc(BG, colour if now else mixc(colour, MUTED, 0.35), a)
        text(d, (200, y), left, f, c)
        text(d, (200 + d.textlength(left, font=f) + 28, y + (10 if big else 8)), right, font("Medium", 36), mixc(BG, INK2 if now else MUTED, a))
    def frame(t):
        img = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(img, "RGBA")
        step = max([i for i in range(9) if t >= at(i) - 0.2] or [0])
        if step <= 6:
            text(d, (140, 90), "THE MATHS, SLOWLY", font("SemiBold", 30), ORANGE)
            # left panel: one second
            text(d, (140, 150), "One second of voice", font("Bold", 64), INK)
            row(d, 280, "16,000", "measurements every second", BLUE, ease((t - at(1)) / 0.4), now=step == 1)
            row(d, 380, "× 2", "bytes for each measurement", INK, ease((t - at(2)) / 0.4), now=step == 2)
            if t >= at(3) - 0.2:
                a = ease((t - at(3)) / 0.4)
                d.line((200, 470, 1000, 470), fill=mixc(BG, LINE, a), width=3)
                row(d, 495, "= 32,000", "bytes every second", ORANGE, a, big=True, now=step == 3)
            row(d, 615, "× 60", "seconds = 1,920,000 bytes, about 1.9 MB a minute", INK, ease((t - at(4)) / 0.4), now=step == 4)
            # right panel: one piece
            if t >= at(5) - 0.2:
                a = ease((t - at(5)) / 0.5)
                d.rounded_rectangle((1180, 250, 1800, 900), 26, fill=mixc(BG, CARD, a), outline=mixc(BG, BLUE if step >= 5 else LINE, a), width=3)
                text(d, (1220, 285), "One piece = 0.1 s", font("Bold", 46), mixc(BG, BLUE, a))
                text(d, (1220, 370), "16,000 × 0.1", font("Medium", 44), mixc(BG, INK2, a))
                text(d, (1220, 430), "= 1,600 measurements", font("Bold", 48), mixc(BG, INK, a))
                if t >= at(6) - 0.2:
                    b = ease((t - at(6)) / 0.4)
                    text(d, (1220, 540), "1,600 × 2 bytes", font("Medium", 44), mixc(BG, INK2, b))
                    text(d, (1220, 600), "= 3,200 bytes", font("Bold", 64), mixc(BG, ORANGE, b))
                    text(d, (1220, 700), "10 pieces every second", font("Medium", 40), mixc(BG, INK2, b))
                    for k in range(10):                               # ten little packets
                        x = 1222 + k * 54; p = ease((t - at(6) - 0.6 - k * 0.12) / 0.3)
                        d.rounded_rectangle((x, 790, x + 42, 840), 8, fill=mixc(BG, BLUE, p))
            return img
        if step == 7:                                                # text vs voice, as bars
            lt = t - at(7)
            text(d, (140, 90), "THE SAME SENTENCE, TWO WAYS", font("SemiBold", 30), ORANGE)
            text(d, (140, 150), "7 seconds × 32,000 = 224,000 bytes", font("Bold", 66), INK)
            a1 = ease((lt - 1.0) / 1.2); a2 = ease((lt - 6.5) / 0.6)
            text(d, (140, 360), "As voice", font("SemiBold", 40), BLUE)
            d.rounded_rectangle((140, 420, 140 + int(1640 * a1), 520), 14, fill=BLUE)
            text(d, (160, 470), f"{int(224000 * a1):,} bytes", font("Bold", 44), BG, "lm")
            text(d, (140, 600), "As text", font("SemiBold", 40), mixc(BG, GREEN, a2))
            d.rounded_rectangle((140, 660, 140 + max(1, int(1640 * 77 / 224000 * a2)) + 4, 760), 8, fill=mixc(BG, GREEN, a2))
            text(d, (180, 710), "77 bytes", font("Bold", 44), mixc(BG, GREEN, a2), "lm")
            text(d, (140, 860), "almost 3,000 times bigger, and not one letter inside", font("Medium", 40), mixc(BG, MUTED, ease((lt - 8) / 0.6)))
            return img
        lt = t - at(8)                                                # the point
        a = ease(lt / 0.6)
        text(d, (W // 2, 430), "No letters inside, only measurements.", font("Bold", 74), mixc(BG, INK, a), "mm")
        text(d, (W // 2, 560), "An AI has to listen to find the words.", font("Bold", 74), mixc(BG, BLUE, ease((lt - 1.5) / 0.6)), "mm")
        return fadein(img, min(1, (dur - t) / 0.5))
    write("a_math", frame, dur, [(st[n], vo_audio(n)) for n in names])

# =================================================================== video 1 · outro
def a_outro():
    st, dur = timeline(["a_outro"], lead=0.5, tail=2.0)
    nums = [("16,000", "measurements a second", BLUE), ("× 2", "bytes each", INK), ("32,000", "bytes a second", INK), ("3,200", "bytes in each piece", ORANGE)]
    def frame(t):
        img = bg_image("numbers", t, dur, dark=0.7); d = ImageDraw.Draw(img, "RGBA")
        text(d, (140, 200), "WHAT YOU NOW KNOW", font("SemiBold", 30), ORANGE)
        text(d, (140, 250), "One second of voice, in four numbers", font("Bold", 72), INK)
        for i, (v, s, c) in enumerate(nums):
            a = ease((t - 1.0 - i * 2.2) / 0.5)
            x = 140 + i * 420
            d.rounded_rectangle((x, 420, x + 390, 640), 24, fill=mixc(BG, CARD, a) + (230,), outline=mixc(BG, LINE, a), width=2)
            text(d, (x + 30, 450), v, font("Bold", 84), mixc(BG, c, a))
            text(d, (x + 32, 570), s, font("Medium", 30), mixc(BG, INK2, a))
        text(d, (140, 760), "That's everything a voice agent hears.", font("Bold", 56), mixc(BG, INK, ease((t - 10.5) / 0.6)))
        return fadein(img, min(ease(t / 0.4), (dur - t) / 0.8))
    write("a_outro", frame, dur, [(st["a_outro"], vo_audio("a_outro"))])

# =================================================================== video 2 · intro
def b_intro():
    names = ["b_intro_1", "b_intro_2", "b_intro_3"]
    st, dur = timeline(names, gap=0.6, lead=0.4, tail=1.2)
    pipe = Image.open(ROOT / "assets/diagrams/b_map_pipe_dark.png").convert("RGB")
    pipe = pipe.resize((1680, int(1680 * pipe.height / pipe.width)), Image.LANCZOS)
    def bubble(d, x, y, s, fill, ink, a, f):
        tw = d.textlength(s, font=f)
        d.rounded_rectangle((x, y, x + tw + 70, y + 120), 40, fill=mixc(BG, fill, a))
        text(d, (x + 35, y + 60), s, f, mixc(BG, ink, a), "lm")
    def frame(t):
        img = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(img)
        if t < st["b_intro_3"]:
            a = ease((t - 0.2) / 0.5)
            text(d, (160, 200), "YOU SAY", font("SemiBold", 30), mixc(BG, BLUE, a))
            bubble(d, 160, 250, "“Can I get a turkey sandwich?”", (18, 40, 64), BLUE, a, font("SemiBold", 56))
            if t >= st["b_intro_2"]:
                lt = t - st["b_intro_2"]
                secs = min(2.0, lt * 1.1)
                text(d, (160, 480), f"{secs:.1f} seconds later", font("Bold", 64), mixc(BG, INK, ease(lt / 0.3)))
                b = ease((lt - 1.9) / 0.5)
                text(d, (160, 620), "THE AGENT SAYS", font("SemiBold", 30), mixc(BG, ORANGE, b))
                bubble(d, 160, 670, "“Got it! One turkey sandwich. Anything else?”", (60, 26, 12), ORANGE, b, font("SemiBold", 50))
                c = ease((lt - 3.0) / 0.5)
                d.rounded_rectangle((1380, 860, 1780, 940), 18, fill=mixc(BG, (255, 251, 241), c))
                text(d, (1580, 900), "+ 1 × Turkey sandwich", font("SemiBold", 28), mixc(BG, (27, 26, 23), c), "mm")
            return img
        lt = t - st["b_intro_3"]
        text(d, (120, 120), "VOICE AGENTS · SESSION 1", font("SemiBold", 30), ORANGE)
        text(d, (120, 170), "One sentence, end to end", font("Bold", 96), INK)
        a = ease((lt - 0.6) / 0.8)
        img.paste(Image.blend(Image.new("RGB", pipe.size, BG), pipe, a), (120, 420))
        return fadein(img, min(1, (dur - t) / 0.5))
    write("b_intro", frame, dur, [(st[n], vo_audio(n)) for n in names])

# =================================================================== video 2 · one real request
def b_live():
    rec = json.load(open(REC / "rec.json")); click = rec["t_click"]
    frames = sorted((REC / "frames").glob("*.jpg")); ftimes = [x - click for x in rec["frames"]]
    msgs = [{**m, "r": m["t"] - click} for m in rec["msgs"]]
    sent = [{**s, "r": s["t"] - click} for s in rec["sent"]]
    LIVE = 24.0
    pre, post = vo_len("b_live_pre"), vo_len("b_live_post")
    T0 = pre + 1.0                               # live part starts here
    T1 = T0 + LIVE
    dur = T1 + 0.6 + post + 1.2
    # the message feed: collapse long runs of tts_chunk into one line that counts
    feed = []
    for m in msgs:
        if m["r"] > LIVE: break
        if m["type"] in ("cost",): continue
        if m["type"] == "agent_chunk" and feed and feed[-1]["type"] == "agent_chunk":
            feed[-1]["n"] += 1; feed[-1]["text"] += json.loads(m["json"])["text"]; continue
        if m["type"] == "tts_chunk" and feed and feed[-1]["type"] == "tts_chunk":
            feed[-1]["n"] += 1; feed[-1]["bytes"] += int(m["json"].split("<")[1].split(" ")[0]); continue
        e = {"type": m["type"], "r": m["r"], "json": m["json"], "n": 1}
        if m["type"] == "tts_chunk": e["bytes"] = int(m["json"].split("<")[1].split(" ")[0])
        if m["type"] == "agent_chunk": e["text"] = json.loads(m["json"])["text"]
        feed.append(e)
    COL = {"stt_chunk": BLUE, "stt_output": BLUE, "tool_call": VIOLET, "tool_result": VIOLET, "order": VIOLET,
           "agent_chunk": GREEN, "agent_end": GREEN, "tts_chunk": ORANGE}
    def short(e):
        j = json.loads(e["json"]); j.pop("ts", None); j.pop("ms", None)
        if e["type"] == "tts_chunk":
            return f'{{"type":"tts_chunk","audio":"…"}}  × {e["n"]}  ({e["bytes"]:,} bytes of voice)'
        if e["type"] == "agent_chunk":
            return f'{{"type":"agent_chunk","text":"…"}}  × {e["n"]}  = "{e["text"].strip()}"' if e["n"] > 1 else json.dumps({"type": "agent_chunk", "text": e["text"]})
        if e["type"] == "order":
            o = j["order"]; return '{"type":"order", lines: ' + ", ".join(f'{l["quantity"]}× {l["item"]}' for l in o["lines"]) + f', total ${o["total"]:.2f}}}'
        if e["type"] == "tool_call": j.pop("id", None)
        if e["type"] == "tool_result": j.pop("toolCallId", None)
        return json.dumps(j, ensure_ascii=False)
    def wrap(s, f, width, d):
        out, line = [], ""
        for ch in s:
            if d.textlength(line + ch, font=f) > width: out.append(line); line = "  " + ch
            else: line += ch
        return out + [line]
    MF = mono(19)
    def frame(t):
        img = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(img, "RGBA")
        r = max(0.0, min(LIVE, t - T0))
        text(d, (60, 50), "ONE REAL REQUEST", font("SemiBold", 28), ORANGE)
        text(d, (60, 88), "The dashboard, and the exact messages on the WebSocket", font("Bold", 44), INK)
        # dashboard (left)
        i = max(0, min(len(frames) - 1, int(np.searchsorted(ftimes, r)) - 1))
        shot = Image.open(frames[i]).convert("RGB").resize((1150, 719), Image.LANCZOS)
        d.rounded_rectangle((52, 172, 52 + 1166, 172 + 735), 16, fill=(0, 0, 0, 120))
        img.paste(shot, (60, 180))
        # message panel (right)
        X0, Y0, X1, Y1 = 1250, 172, 1868, 1000
        d.rounded_rectangle((X0, Y0, X1, Y1), 18, fill=(8, 8, 10), outline=LINE, width=2)
        up = sum(1 for s in sent if s["r"] <= r)
        text(d, (X0 + 24, Y0 + 22), "UP   browser -> server", mono(24), BLUE)
        text(d, (X0 + 24, Y0 + 58), f"{up:4d} voice pieces · 3,200 bytes each (binary)", mono(20), INK2)
        d.line((X0 + 20, Y0 + 100, X1 - 20, Y0 + 100), fill=LINE, width=2)
        text(d, (X0 + 24, Y0 + 116), "DOWN server -> browser (JSON)", mono(24), GREEN)
        shown = [e for e in feed if e["r"] <= r]
        lines = []
        for e in shown:
            for k, s in enumerate(wrap(short(e), MF, X1 - X0 - 60, d)):
                lines.append((s, COL.get(e["type"], INK2), k == 0, e["r"]))
        lines = lines[-(Y1 - Y0 - 170) // 27:]
        y = Y0 + 160
        for s, c, first, er in lines:
            fresh = ease((r - er) / 0.25) if t < T1 + 0.1 else 1
            text(d, (X0 + 24, y), s, MF, mixc(BG, c if first else mixc(c, INK2, 0.5), 0.35 + 0.65 * fresh))
            y += 27
        # caption
        if t < T0:
            cap = "Up: voice pieces.  Down: labelled messages."
        elif t < T1:
            last = shown[-1]["type"] if shown else ""
            cap = {"stt_chunk": "stt_chunk: what AssemblyAI has heard so far", "stt_output": "stt_output: the final sentence, the agent starts thinking",
                   "tool_call": "tool_call: the LLM uses a tool, with exact arguments", "tool_result": "tool_result: what the tool answered",
                   "order": "the database changed: the order is updated", "agent_chunk": "agent_chunk: the reply, a few words at a time",
                   "agent_end": "agent_end: the reply is complete", "tts_chunk": "tts_chunk: the voice, sent in small pieces"}.get(last, "")
        else:
            cap = "One request: pieces up, labelled messages down"
        if cap:
            tw = d.textlength(cap, font=font("Medium", 30))
            d.rounded_rectangle((60, 940, 60 + tw + 60, 1010), 20, fill=(20, 20, 26, 240), outline=LINE, width=2)
            text(d, (90, 975), cap, font("Medium", 30), INK, "lm")
        return fadein(img, min(ease(t / 0.4), (dur - t) / 0.6))
    voice = [(0.4, vo_audio("b_live_pre")), (T1 + 0.6, vo_audio("b_live_post"))]
    for s in sent:                                                # the customer
        if s["r"] <= LIVE:
            a = np.frombuffer(base64.b64decode(s["b"]), np.int16) / 32768
            voice.append((T0 + s["r"], np.interp(np.arange(0, len(a) * 3) / 3, np.arange(len(a)), a)))
    end = 0.0
    for m in msgs:                                                # the agent, queued like the page plays it
        if m["type"] == "tts_chunk":
            a = np.frombuffer(base64.b64decode(m["audio"]), np.int16) / 32768
            start = max(m["r"], end); end = start + len(a) / 24000
            if start <= LIVE:
                voice.append((T0 + start, np.interp(np.arange(0, len(a) * 2) / 2, np.arange(len(a)), a)))
    write("b_live", frame, dur, voice)

# =================================================================== video 2 · outro
def b_outro():
    st, dur = timeline(["b_outro"], lead=0.6, tail=2.2)
    pipe = Image.open(ROOT / "assets/diagrams/b_map_pipe_dark.png").convert("RGB")
    pipe = pipe.resize((1500, int(1500 * pipe.height / pipe.width)), Image.LANCZOS)
    def frame(t):
        img = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(img)
        img.paste(Image.blend(Image.new("RGB", pipe.size, BG), pipe, ease(t / 0.8)), (210, 420))
        for i, (s, c) in enumerate([("Listen.", BLUE), ("Think.", GREEN), ("Speak.", ORANGE)]):
            a = ease((t - st["b_outro"] - i * 0.7) / 0.4)
            text(d, (210 + i * 330, 200), s, font("Bold", 96), mixc(BG, c, a))
        text(d, (214, 330), "Three stages, joined by one open line.", font("Medium", 48), mixc(BG, INK2, ease((t - 3.4) / 0.5)))
        return fadein(img, min(1, (dur - t) / 0.9))
    write("b_outro", frame, dur, [(st["b_outro"], vo_audio("b_outro"))])

if __name__ == "__main__":
    for name in (sys.argv[1:] or ["a_intro", "a_math", "a_outro", "b_intro", "b_live", "b_outro"]):
        globals()[name]()
