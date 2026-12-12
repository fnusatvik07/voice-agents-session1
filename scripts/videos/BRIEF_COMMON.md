# Common brief for every class-1 video

Audience: complete beginners (they don't know what a sample, byte, LLM or WebSocket is).
Each video explains ONE small idea in 15-30 seconds, silent, with big on-screen captions.
The teacher plays it in class, then runs the matching notebook cell.

## Hard rules
- Use `scripts/videos/vstyle.py` (read it first). One script per video: `scripts/videos/make_<name>.py`,
  run from the project root with `.venv/bin/python scripts/videos/make_<name>.py`.
  Import with: `import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent)); from vstyle import *`
- Call `render(name, duration, draw, title=..., subtitle=..., accent=...)` -> assets/videos/<name>.mp4 + poster.
- Stage coordinates: x 0..16, y 0..HS (≈6.68). Keep everything inside x 0.3..15.7 and y 0.2..HS-0.2.
  The caption bar sits BELOW the stage (use `captions(fig, t, [(sec, text), ...])`).
- Palette ONLY from vstyle: TEAL = sound / mic / listen, VIOLET = think / LLM, AMBER = speak / volume,
  PINK = speech-to-speech / highlight, RED = waiting time, INK/MUTED/GRID = neutral. Light *_BG fills for boxes.
- NO emoji or special symbol glyphs (DejaVu lacks many). Plain text, arrows drawn with `arrow()`.
  Characters like "×", "→", "≈", "·", "÷" are fine.
- Captions: one short plain-English sentence each (max ~60 chars), 3-6 captions per video, each shown >= 3 s.
- Animate things appearing step by step (use prog()/fade()); hold the final frame (render does 1.5 s).
- Numbers MUST match the notebooks exactly:
  * sample rate 16,000 measurements per second; a beep with PITCH 440 wiggles/second; VOLUME 8,000
  * 16,000 ÷ 440 ≈ 36 measurements per wiggle; one wiggle lasts 2.27 ms; one measurement every 0.0625 ms
  * measurement #2 of the beep = 1375 = binary 00000101 01011111 -> stored as 2 bytes [95, 5] (small half first)
  * each number = 2 bytes ("PCM16"); 1 second of voice = 32,000 bytes; 1 minute ≈ 1.9 MB
  * the customer sentence: "Hi there! Can I get a turkey sandwich with swiss cheese, lettuce and mustard?"
    = 78 bytes as text; as audio (assets/audio/turn1_greeting.wav, 16 kHz mono int16) = 111,200 numbers = 222,400 bytes ≈ 6.95 s
    (last 1.2 s is silence)
  * packets: every 100 ms the browser sends 1,600 measurements = 3,200 bytes
  * reply audio from the agent is 24,000 measurements per second
- Read real audio with: `import wave, numpy as np; w = wave.open(str(AUDIO/"turn1_greeting.wav")); x = np.frombuffer(w.readframes(w.getnframes()), np.int16)`
- Keep text >= 13 pt. Nothing may overlap. Leave breathing room.

## Verify before you finish (mandatory)
For each video, extract 4-6 frames at different times, e.g.
`ffmpeg -loglevel error -y -ss 6 -i assets/videos/<name>.mp4 -frames:v 1 <scratch>/<name>_6.png`
and LOOK at them with the Read tool. Fix any overlap, clipped text, wrong number, unreadable caption, or
empty-looking frame, then re-render. Use the scratchpad directory for extracted frames:
/private/tmp/claude-502/-Users-datasense-Desktop-voice-agents/b6d7825f-cdcd-4390-952c-86d2982b37c6/scratchpad
Do not edit vstyle.py (other agents use it); if you need a helper, put it in your own script.

## Report back
For each video: file name, duration, 1-line description of what it shows, and anything you could not do.
