"""Build the 2-minute intro video: frames (PIL) + audio (numpy) -> mp4 (ffmpeg)."""
import base64, json, math, subprocess, wave
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

P = Path("/private/tmp/claude-502/-Users-datasense-Desktop-voice-agents/b6d7825f-cdcd-4390-952c-86d2982b37c6/scratchpad/promo")
ROOT = Path("/Users/datasense/Desktop/voice-agents")
OUT = P / "out"; OUT.mkdir(exist_ok=True)
for f in OUT.glob("*.jpg"): f.unlink()
FPS, W, H, SR = 30, 1920, 1080, 48000
F = Path.home() / "Library/Fonts"
def font(w, s): return ImageFont.truetype(str(F / f"Poppins-{w}.otf"), s)
BG, INK, MUTED = (14, 14, 17), (242, 240, 234), (150, 150, 160)
BLUE, GREEN, ORANGE, VIOLET = (61, 165, 255), (166, 226, 46), (255, 107, 44), (185, 140, 255)
ease = lambda x: max(0, min(1, x)) ** 2 * (3 - 2 * max(0, min(1, x)))

# ------------------------------------------------------------------ timeline (seconds in the video)
rec = json.load(open(P / "rec.json")); click = rec["t_click"]
msgs = [{**m, "r": m["t"] - click} for m in rec["msgs"]]
sent = [{**s, "r": s["t"] - click} for s in rec["sent"]]
loud = [s["r"] for s in sent if np.abs(np.frombuffer(base64.b64decode(s["b"]), np.int16)).max() > 1500]
turn3_start = min(r for r in loud if r > 20) - 0.6
LIVE = [(0.0, turn3_start), (turn3_start, 37.0)]           # one continuous stretch of the call                  # parts of the recorded call we show
A, B, C, D1 = (0, 12), (12, 34), (34, 47), (47, 55)
L1 = (55, 55 + LIVE[0][1] - LIVE[0][0]); L2 = (L1[1], L1[1] + LIVE[1][1] - LIVE[1][0])
D2 = (L2[1], L2[1] + 11); E = (D2[1], D2[1] + 7)
TOTAL = E[1]
print("total", round(TOTAL, 1), "s; live windows", LIVE)

def video_to_rec(t):
    if L1[0] <= t < L1[1]: return LIVE[0][0] + t - L1[0]
    if L2[0] <= t < L2[1]: return LIVE[1][0] + t - L2[0]
    return None

# ------------------------------------------------------------------ helpers
def text(d, xy, s, f, fill=INK, anchor="la"): d.text(xy, s, font=f, fill=fill, anchor=anchor)
def fade(img, a): return Image.blend(Image.new("RGB", img.size, BG), img, max(0, min(1, a)))
def cover_img(name, t, dur, zoom=0.08):
    im = Image.open(ROOT / f"assets/images/{name}.png").convert("RGB")
    k = 1 + zoom * (t / dur); w, h = int(W * k), int(W * k * im.height / im.width)
    im = im.resize((w, h), Image.LANCZOS)
    return im.crop(((w - W) // 2, (h - H) // 2, (w - W) // 2 + W, (h - H) // 2 + H))
def gradient_left(img, strength=0.92):
    """Fade the picture into the dark background on the left, so the text there is easy to read."""
    x = np.linspace(0, 1, W)
    m = np.clip((x - 0.18) / 0.5, 0, 1) ** 1.3
    mask = Image.fromarray(np.tile((m * 255).astype(np.uint8), (H, 1)))
    return Image.composite(img, Image.new("RGB", (W, H), BG), mask)
def pill(d, xy, s, col, f):
    x, y = xy; tw = d.textlength(s, font=f)
    d.rounded_rectangle((x, y, x + tw + 36, y + 52), 26, fill=col); text(d, (x + 18, y + 26), s, f, (20, 12, 6), "lm")

# ------------------------------------------------------------------ scene A: the hook
HOOK = [("why", "Restaurants: taking orders"), ("usecases", "Clinics: booking appointments"), ("roi", "Support: answering every call")]
def scene_a(t):
    i = min(2, int(t / 4)); lt = t - i * 4
    img = gradient_left(cover_img(HOOK[i][0], lt, 4))
    d = ImageDraw.Draw(img)
    a = ease(t / 0.8)
    text(d, (120, 380), "Voice AI agents", font("Bold", 92), tuple(int(c * a) for c in INK))
    text(d, (120, 490), "are answering the phone.", font("Bold", 92), tuple(int(c * a) for c in INK))
    for k in range(i + 1):
        col = [BLUE, GREEN, ORANGE][k]
        pill(d, (124, 640 + k * 74), HOOK[k][1], col, font("SemiBold", 28))
    return fade(img, min(ease(t / 0.5), ease((12 - t) / 0.4)))

# ------------------------------------------------------------------ scene B: what you'll learn
LEARN = [("1", "What voice is, and how a computer hears it", BLUE, 0.13),
         ("2", "How your voice travels to an agent, piece by piece", BLUE, 0.31),
         ("3", "The 3 jobs of every voice agent: listen, think, speak", GREEN, 0.50),
         ("4", "A real LangChain voice agent, line by line", GREEN, 0.69),
         ("5", "A server and a live dashboard you can talk to", ORANGE, 0.84)]
def scene_b(t):
    img = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(img)
    text(d, (160, 150), "IN THIS SESSION", font("SemiBold", 30), ORANGE)
    text(d, (160, 195), "What you'll learn", font("Bold", 86), INK)
    for n, s, col, at in LEARN:
        a = ease((t - (0.4 + at * 20.85)) / 0.45)
        if a <= 0: continue
        y = 360 + (int(n) - 1) * 122 + int((1 - a) * 24)
        c = tuple(int(BG[j] + (col[j] - BG[j]) * a) for j in range(3))
        d.ellipse((160, y, 236, y + 76), fill=c)
        text(d, (198, y + 38), n, font("Bold", 36), BG, "mm")
        text(d, (270, y + 38), s, font("Medium", 44), tuple(int(BG[j] + (INK[j] - BG[j]) * a) for j in range(3)), "lm")
    return fade(img, min(ease(t / 0.4), ease((22 - t) / 0.4)))

# ------------------------------------------------------------------ scene C: what voice is (a clip from video 1)
clipdir = P / "v01"; clipdir.mkdir(exist_ok=True)
if not any(clipdir.iterdir()):
    subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", "6", "-t", "13", "-i", str(ROOT / "assets/videos/v01_sound_is_a_wiggle.mp4"),
                    "-vf", f"fps={FPS},scale={W}:{H}", str(clipdir / "c%04d.jpg")], check=True)
clip = sorted(clipdir.glob("*.jpg"))
def scene_c(t):
    img = Image.open(clip[min(len(clip) - 1, int(t * FPS))]).convert("RGB")
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle((0, 930, W, H), fill=(14, 14, 17, 255))
    text(d, (W // 2, 1000), "Voice = air moving · a mic measures it 16,000 times a second", font("Medium", 34), INK, "mm")
    return fade(img, min(ease(t / 0.4), ease((13 - t) / 0.4)))

# ------------------------------------------------------------------ scene D: the dashboard
frames = sorted((P / "frames").glob("*.jpg")); ftimes = [t - click for t in rec["frames"]]
boxes = rec["boxes"]; S = 1.2                                       # css px -> recorded px
WIN = (176, 32, 176 + 1568, 32 + 980)                               # where the dashboard sits in the video
k = (WIN[2] - WIN[0]) / 1920                                         # recorded px -> video px
def frame_at(r):
    i = max(0, min(len(frames) - 1, np.searchsorted(ftimes, r) - 1))
    return frames[i]
def box(name, pad=8):
    x, y, w, h = boxes[name]
    return (WIN[0] + x * S * k - pad, WIN[1] + y * S * k - pad, WIN[0] + (x + w) * S * k + pad, WIN[1] + (y + h) * S * k + pad)
def turn_of(r):
    ends = [m["r"] for m in msgs if m["type"] == "agent_end"]
    return sum(1 for e in ends if e < r - 9)
def stage_at(r):
    """What is happening at recorded time r: (box names, colour, caption)."""
    sp = [m["r"] for m in msgs if m["type"] == "tts_chunk"]
    for m in msgs:
        if m["type"] == "tool_call" and 0 <= r - m["r"] < 1.6:
            return (["node-think", "tools"], VIOLET, f"THINK uses a tool:  {m['text']}()  reads and writes the database")
    for m in msgs:
        if m["type"] == "stt_output" and 0 <= r - m["r"] < 1.2:
            return (["node-think"], GREEN, "THINK: the LLM reads the sentence and decides what to do")
    if any(0 <= r - s < 1.2 for s in sp):
        return (["node-speak", "node-speaker"], ORANGE, "SPEAK: Cartesia turns the reply into voice, first sound in about 1 second")
    chunks = [m["r"] for m in msgs if m["type"] == "stt_chunk" and m["r"] <= r + 0.2]
    if chunks and r - chunks[-1] < 1.2:
        return (["node-listen", "chat"], BLUE, "LISTEN: AssemblyAI turns the voice into text while you talk")
    if any(0 <= r - s < 8 for s in sp):
        return (["node-speak", "node-speaker"], ORANGE, "SPEAK: the reply plays while more voice streams in")
    return ([], None, "")
CAP = font("Medium", 32)
def dashboard(img_path, t_local, dur, highlights=(), colour=None, caption="", zoom=0.0):
    base = Image.new("RGB", (W, H), BG)
    shot = Image.open(img_path).convert("RGB").resize((WIN[2] - WIN[0], WIN[3] - WIN[1]), Image.LANCZOS)
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ds = ImageDraw.Draw(shadow)
    ds.rounded_rectangle((WIN[0] + 6, WIN[1] + 18, WIN[2] + 6, WIN[3] + 18), 22, fill=(0, 0, 0, 160))
    base.paste(shadow.filter(ImageFilter.GaussianBlur(18)), (0, 0), shadow.filter(ImageFilter.GaussianBlur(18)))
    mask = Image.new("L", shot.size, 0); ImageDraw.Draw(mask).rounded_rectangle((0, 0, *shot.size), 18, fill=255)
    base.paste(shot, WIN[:2], mask)
    d = ImageDraw.Draw(base, "RGBA")
    for name in highlights:
        x0, y0, x1, y1 = box(name)
        d.rounded_rectangle((x0, y0, x1, y1), 16, outline=colour + (255,), width=6)
        d.rounded_rectangle((x0 - 6, y0 - 6, x1 + 6, y1 + 6), 20, outline=colour + (90,), width=6)
    if caption:
        tw = d.textlength(caption, font=CAP)
        d.rounded_rectangle((W // 2 - tw / 2 - 34, 968, W // 2 + tw / 2 + 34, 1052), 24, fill=(14, 14, 17, 236), outline=(colour or INK) + (255,), width=3)
        text(d, (W // 2, 1010), caption, CAP, INK, "mm")
    if zoom:
        z = 1 + zoom * ease(t_local / dur); w, h = int(W * z), int(H * z)
        base = base.resize((w, h), Image.LANCZOS).crop(((w - W) // 2, (h - H) // 2, (w - W) // 2 + W, (h - H) // 2 + H))
    return base

def scene_d1(t):
    img = dashboard(frames[0], t, 8, (), None, "The project: a voice agent for a sandwich shop, with a live dashboard", zoom=0.04)
    return fade(img, ease(t / 0.4))
def scene_live(t):
    r = video_to_rec(t)
    names, col, cap = stage_at(r)
    return dashboard(frame_at(r), 0, 1, names, col, cap)
D2_STEPS = [(0, ["chat"], GREEN, "Every sentence: heard, understood and answered"),
            (3.5, ["tools"], VIOLET, "12 tools that read and write a real database"),
            (7, ["node-speaker"], ORANGE, "About 1 second to the first sound · a few cents a minute")]
def scene_d2(t):
    _, names, col, cap = [s for s in D2_STEPS if s[0] <= t][-1]
    img = dashboard(frames[-1], t, 11, names, col, cap)
    return fade(img, ease((11 - t) / 0.4))
def scene_e(t):
    img = gradient_left(cover_img("cover", t, 7, 0.05), 0.95); d = ImageDraw.Draw(img)
    a = ease((t - 0.2) / 0.6)
    col = lambda c: tuple(int(BG[j] + (c[j] - BG[j]) * a) for j in range(3))
    text(d, (120, 360), "VOICE AGENTS", font("SemiBold", 32), col(ORANGE))
    text(d, (120, 410), "Session 1", font("Bold", 110), col(INK))
    text(d, (124, 560), "From a sound wave", font("Medium", 50), col((200, 198, 192)))
    text(d, (124, 625), "to an agent you can talk to.", font("Medium", 50), col((200, 198, 192)))
    for i, (s, c) in enumerate([("LISTEN", BLUE), ("THINK", GREEN), ("SPEAK", ORANGE)]):
        pill(d, (124 + i * 190, 740), s, c, font("SemiBold", 26))
    return fade(img, min(ease(t / 0.5), ease((7 - t) / 0.8)))

SCENES = [(A, scene_a), (B, scene_b), (C, scene_c), (D1, scene_d1), (L1, scene_live), (L2, scene_live), (D2, scene_d2), (E, scene_e)]
n = int(TOTAL * FPS)
for i in range(n):
    t = i / FPS
    for (s, e), fn in SCENES:
        if s <= t < e:
            img = fn(t - s if fn is not scene_live else t); break
    img.save(OUT / f"v{i:05d}.jpg", quality=90)
print("frames", n)

# ------------------------------------------------------------------ audio
mix = np.zeros(int((TOTAL + 1) * SR), np.float32)
def put(samples, rate, at, gain=1.0):
    if at < 0: return
    x = np.interp(np.arange(0, len(samples) * SR / rate) * rate / SR, np.arange(len(samples)), samples)
    i = int(at * SR); j = min(len(mix), i + len(x)); mix[i:j] += gain * x[: j - i]
def vo(name, at):
    raw = (P / "vo" / f"{name}.fixed.wav")
    with wave.open(str(raw)) as w:
        a = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, 2)[:, 0] / 32768
    put(a, SR, at, 1.0)
vo("a_hook", 0.8); vo("b_learn", 12.4); vo("c_voice", 34.5); vo("d_intro", 47.3); vo("d_after", D2[0] + 0.5); vo("e_out", E[0] + 0.8)
def rec_to_video(r):
    for (a, b), (s, e) in zip(LIVE, (L1, L2)):
        if a <= r < b: return s + r - a
    return None
for s in sent:                                             # the customer's voice
    v = rec_to_video(s["r"])
    if v is not None:
        put(np.frombuffer(base64.b64decode(s["b"]), np.int16) / 32768, 16000, v, 0.9)
end = 0.0
for m in msgs:                                             # the agent's voice, queued like the page plays it
    if m["type"] == "tts_chunk":
        a = np.frombuffer(base64.b64decode(m["audio"]), np.int16) / 32768
        start = max(m["r"], end); end = start + len(a) / 24000
        v = rec_to_video(start)
        if v is not None:
            put(a, 24000, v, 0.95)
mix = np.clip(mix, -1, 1)
with wave.open(str(P / "mix.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", str(FPS), "-i", str(OUT / "v%05d.jpg"), "-i", str(P / "mix.wav"),
                "-c:v", "libx264", "-crf", "20", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k",
                "-shortest", "-movflags", "+faststart", str(ROOT / "assets/videos/session1_intro.mp4")], check=True)
print("wrote assets/videos/session1_intro.mp4")
