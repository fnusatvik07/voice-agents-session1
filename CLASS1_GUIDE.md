# Session 1 · Run of show

**Goal:** students who know nothing about audio or AI leave able to explain how a voice agent works, and have talked to one whose code they have read.

**Rhythm:** slide → short video → (Part 1) the notebook, (Parts 2–4) the code on the slide and the command in the terminal.

## Before class
1. `make setup`, then `make keys`: OpenAI, AssemblyAI and Cartesia must show ✔.
2. `make lab` and run Notebook 1's setup cell (Part 1).
3. Microphone permission: run `make listen-mic` once and say something (macOS asks to allow the terminal).
4. `make studio`, open http://localhost:8010, click **🎤 Talk to it** and order one sandwich **with headphones**.
5. Open the project in the editor: `sandwich_agent/main.py`, `sandwich_agent/demos/`, `agent_studio/`.

## Part 0 · Why voice agents
Slides only.

## Part 1 · What voice is: Notebook 1
| Video | Then in Notebook 1 |
|---|---|
| `v01` sound is a wiggle, `v02` the mic measures | Steps 1–2 |
| `v03` pitch vs sample rate | Steps 3–6, then **Step 7 playground**: PITCH 1500, SAMPLE_RATE 2000 |
| `v04` numbers to bytes | Step 8 |
| — | **Step 10: record a student** (whisper, then shout) |
| `v05` voice vs text | Step 11 |
| `v06` packets, `v07` no Enter key | Steps 12–13: set `WAIT_PACKETS` to 3, then 20 |

## Part 2 · What a voice agent is
Slides and videos `v08` (waiting time), `v09` (two ways), `v11` (streaming).
**Terminal:** `make compare`: the same sentence through the Sandwich step by step, then Speech-to-Speech. Both answers play at the end.

## Part 3 · The Sandwich project: slide → code → terminal
| Slide | Point at (in `sandwich_agent/main.py`) | Run |
|---|---|---|
| The whole agent | `pipeline` at the bottom | |
| Labelled messages + video `v10` | the labels: `stt_chunk`, `stt_output`, `tool_call`, `agent_chunk`, `tts_chunk` | |
| LISTEN | `_stt_stream`: the 4 numbered lines | `make listen-mic` |
| THINK | the tools, `create_agent`, then `_agent_stream` | `make think` |
| SPEAK | `_tts_stream`: the sentence split, `send_text`, `merge_async_iters` | `make speak` |
| Join them | `pipeline = ... \| ... \| ...` | `make agent`, then `make agent-mic` (headphones) |

## Part 4 · Your own server
Video `v12` (WebSocket) → the server code slide (`websocket_endpoint` in `main.py`) →
**Live demo: `make studio`** at http://localhost:8010. Talk to it (headphones). Ask for roast beef (sold out), "make that two", then "confirm, I'm Sam".
Then the shop slide, and open `agent_studio/` in this order: `shop.py` → `server.py` → `web/app.js`.

## Part 5 · The market, recap, next session
Slides only. Homework: `make agent-mic`, order a sandwich, then change one tool.

## If something breaks
| Problem | Fix |
|---|---|
| A key shows ✗ in `make keys` | check `.env`, then `make keys` again |
| The agent answers itself | use headphones |
| No sound from the terminal demos | check the Mac's output device; `NO_SOUND=1` mutes them on purpose |
| Port 8010 in use | stop the old `make studio` with Ctrl+C |
