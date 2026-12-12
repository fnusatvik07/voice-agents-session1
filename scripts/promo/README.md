# How the three Session 1 videos were made

| Video | Made by |
|---|---|
| `assets/videos/session1_intro.mp4` (2 min) | `record.py` (records Agent Studio during a real call) → `render.py` |
| `assets/videos/session1_what_is_voice.mp4` (4.7 min) | `scenes.py` (new scenes) + the class clips → `assemble.py` (joins them, adds the music) |
| `assets/videos/session1_how_a_voice_agent_works.mp4` (4.7 min) | `record2.py` (records a call with every message) → `scenes.py` → `assemble.py` |

Voice-over: OpenAI `gpt-4o-mini-tts`, voice `cedar`. Music: generated in `assemble.py` (no licence needed).
(Paths at the top of each script point to the folder they were first run in; adjust them to re-run.)
