"""Join scenes + existing clips into the two long videos, then add a soft background music bed."""
import subprocess, sys, wave
from pathlib import Path
import numpy as np

L = Path("/private/tmp/claude-502/-Users-datasense-Desktop-voice-agents/b6d7825f-cdcd-4390-952c-86d2982b37c6/scratchpad/long")
ROOT = Path("/Users/datasense/Desktop/voice-agents")
VID = ROOT / "assets/videos"
SR = 48000
NORM = L / "norm"; NORM.mkdir(exist_ok=True)

VIDEOS = {
    "session1_what_is_voice": ["seg:a_intro", "v01_sound_is_a_wiggle", "v03_pitch_vs_sample_rate", "v04_numbers_to_bytes",
                               "seg:a_math", "v06_packets_travel", "seg:a_outro"],
    "session1_how_a_voice_agent_works": ["seg:b_intro", "v09_two_ways", "v12_http_vs_websocket", "v07_no_enter_key",
                                         "v10_the_pipeline_events", "seg:b_live", "v11_waiting_vs_streaming", "seg:b_outro"],
}

def ff(*args): subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *map(str, args)], check=True)

def normalised(part):
    """Every part as 1920x1080, 30 fps, 48 kHz mono, so they join cleanly."""
    src = L / "seg" / f"{part[4:]}.mp4" if part.startswith("seg:") else VID / f"{part}.mp4"
    out = NORM / f"{part.replace(':', '_')}.mp4"
    if not out.exists() or out.stat().st_mtime < src.stat().st_mtime:
        ff("-i", src, "-vf", "scale=1920:1080:flags=lanczos,fps=30,format=yuv420p", "-c:v", "libx264", "-crf", "19",
           "-c:a", "aac", "-b:a", "160k", "-ar", SR, "-ac", "1", out)
    return out

# ------------------------------------------------------------------ the music: soft chords + a quiet arpeggio
def music(seconds, seed=1):
    rng = np.random.default_rng(seed)
    n = int(seconds * SR); t = np.arange(n) / SR
    note = lambda m: 440 * 2 ** ((m - 69) / 12)
    chords = [[48, 55, 64, 71], [45, 52, 60, 67], [41, 48, 57, 64], [43, 50, 59, 64]]   # Cmaj7, Am7, Fmaj7, G6
    bar = 4.0
    pad = np.zeros(n)
    for k in range(int(seconds / bar) + 2):
        ch = chords[k % 4]; s = k * bar - 1.0; e = s + bar + 2.0
        i0, i1 = max(0, int(s * SR)), min(n, int(e * SR))
        if i0 >= i1: continue
        tt = t[i0:i1] - s
        env = np.minimum(1, tt / 1.5) * np.minimum(1, (e - s - tt) / 1.5)
        for m in ch:
            f = note(m)
            for det in (-0.003, 0.003):
                ph = rng.uniform(0, 6.28)
                pad[i0:i1] += env * (np.sin(2 * np.pi * f * (1 + det) * tt + ph) + 0.3 * np.sin(4 * np.pi * f * tt + ph) + 0.1 * np.sin(6 * np.pi * f * tt))
    arp = np.zeros(n)
    step = 0.5
    for j in range(int(seconds / step)):
        ch = chords[int(j * step / bar) % 4]
        m = ch[[0, 2, 1, 3, 2, 1, 3, 0][j % 8]] + 24
        i0 = int(j * step * SR); i1 = min(n, i0 + int(1.4 * SR))
        tt = t[i0:i1] - j * step
        arp[i0:i1] += np.exp(-tt / 0.45) * np.sin(2 * np.pi * note(m) * tt) * (0.55 + 0.45 * (j % 2 == 0))
    x = pad / np.abs(pad).max() * 0.8 + arp / np.abs(arp).max() * 0.35
    x *= 1 + 0.12 * np.sin(2 * np.pi * 0.07 * t)                             # a slow swell
    x = np.convolve(x, np.ones(24) / 24, mode="same")                         # soften the top end
    x *= np.minimum(1, t / 3) * np.minimum(1, (seconds - t) / 4)               # fade in / out
    return x / np.sqrt(np.mean(x ** 2))                                       # RMS = 1

def build(name, parts):
    files = [normalised(p) for p in parts]
    joined = L / f"{name}.joined.mp4"
    inputs = sum([["-i", f] for f in files], [])
    graph = "".join(f"[{i}:v][{i}:a]" for i in range(len(files))) + f"concat=n={len(files)}:v=1:a=1[v][a]"
    ff(*inputs, "-filter_complex", graph, "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "19", "-preset", "medium",
       "-pix_fmt", "yuv420p", "-c:a", "pcm_s16le", "-ar", SR, "-ac", "1", L / f"{name}.joined.mkv")
    ff("-i", L / f"{name}.joined.mkv", "-vn", "-ac", "1", "-ar", SR, L / f"{name}.voice.wav")
    with wave.open(str(L / f"{name}.voice.wav")) as w:
        voice = np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32768
    secs = len(voice) / SR
    bgm = music(secs, seed=len(name))
    # duck the music under speech: quiet while anyone talks, a little louder in the gaps
    win = int(0.25 * SR)
    env = np.sqrt(np.convolve(voice ** 2, np.ones(win) / win, mode="same"))
    talking = np.clip(env / 0.03, 0, 1)
    talking = np.convolve(talking, np.ones(int(0.6 * SR)) / int(0.6 * SR), mode="same")   # smooth the changes
    gain = 0.045 - 0.028 * talking                                                         # about -27 dB in gaps, -35 dB under voice
    mix = voice + bgm[: len(voice)] * gain
    mix = mix / max(1.0, np.abs(mix).max() / 0.97)
    with wave.open(str(L / f"{name}.mix.wav"), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())
    out = VID / f"{name}.mp4"
    ff("-i", L / f"{name}.joined.mkv", "-i", L / f"{name}.mix.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy",
       "-c:a", "aac", "-b:a", "192k", "-ac", "2", "-movflags", "+faststart", out)
    print(f"wrote {out.relative_to(ROOT)}  {secs / 60:.1f} min")

if __name__ == "__main__":
    for name in (sys.argv[1:] or VIDEOS):
        build(name, VIDEOS[name])
