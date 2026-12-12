<div align="center">

<img src="assets/images/cover.png" alt="A glowing microphone whose sound becomes a sandwich order" width="720">

# Voice Agents · Session 1

### How a voice agent works: from a sound wave to an agent that takes your order

**Listen → Think → Speak**, built on LangChain, streamed end to end, explained line by line.

![Python](https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white)
![LangChain](https://img.shields.io/badge/LangChain-agent-1C3C3C?logo=langchain&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-WebSocket-009688?logo=fastapi&logoColor=white)
![uv](https://img.shields.io/badge/uv-managed-DE5FE9)
![Beginner friendly](https://img.shields.io/badge/level-beginner-2ea44f)

</div>

---

## ✨ What you build

A **voice agent for a sandwich shop**. You talk; it hears you, checks the menu in a database, takes the order, applies a coupon, and talks back, while a live dashboard shows **every step** as it happens.

<div align="center">
<img src="assets/images/agent-studio.jpg" alt="Agent Studio: the pipeline, the conversation with tool calls, the order ticket from the database, the cost of the call and every message from the server" width="100%">
<br><sub><b>Agent Studio</b> (<code>make studio</code>): the pipeline lighting up, live transcript, tool calls, the order from the database, waiting time per sentence, and what the call costs.</sub>
</div>

## 🎯 What this session teaches

1. **What voice is:** sound is air moving; a microphone turns it into numbers (16,000 a second, 2 bytes each).
2. **How voice travels:** small 0.1-second pieces, streamed while you are still talking.
3. **What a voice agent is:** three jobs (**listen**, **think**, **speak**) and two ways to build it (the *Sandwich* vs *Speech-to-Speech*).
4. **The real code:** LangChain's voice agent, one stage at a time, with tools and memory.
5. **A real server:** a WebSocket that connects a browser microphone to the agent, plus a live dashboard to watch it work.

## 🧠 How it works

<div align="center"><img src="assets/diagrams/b_map_pipe.png" alt="Caller → LISTEN (_stt_stream, AssemblyAI) → THINK (_agent_stream, LLM + tools) → SPEAK (_tts_stream, Cartesia) → Speaker" width="100%"></div>

| Stage | Function in `sandwich_agent/main.py` | Service | In → Out |
|---|---|---|---|
| 👂 **Listen** | `_stt_stream` | AssemblyAI (streaming speech-to-text) | voice pieces → text |
| 🧠 **Think** | `_agent_stream` | an LLM via LangChain `create_agent`, with tools and memory | text → tool calls + reply |
| 🗣️ **Speak** | `_tts_stream` | Cartesia (streaming text-to-speech) | reply text → voice |
| 🔗 **Join** | `pipeline = LISTEN \| THINK \| SPEAK` | | voice → voice |

Each stage passes small **labelled messages** to the next (`stt_chunk`, `stt_output`, `tool_call`, `agent_chunk`, `tts_chunk`). Every stage starts work **before the previous one has finished**. That streaming is why the agent answers in about a second.

## 🚀 Quick start

You need **Python 3.11+**, [**uv**](https://docs.astral.sh/uv/) and three API keys.

```bash
git clone https://github.com/fnusatvik07/voice-agents-session1.git && cd voice-agents-session1
cp .env.example .env          # paste your keys (see below)
make setup                    # install everything
make keys                     # check the keys work
make studio                   # open http://localhost:8010 and click "🎤 Talk to it"
```

| Key in `.env` | Where to get it | Used for |
|---|---|---|
| `OPENAI_API_KEY` | platform.openai.com | the LLM (THINK), `make compare`, the notebooks |
| `ASSEMBLYAI_API_KEY` | assemblyai.com | LISTEN |
| `CARTESIA_API_KEY` | cartesia.ai | SPEAK |

> 🎧 **Use headphones** when you talk to the agent, or it will hear its own voice.

## 🧪 Every command

| Command | What you see |
|---|---|
| `make lab` | Jupyter, for **Notebook 1 · What voice is** |
| `make compare` | the same sentence through the *Sandwich* (step by step) and *Speech-to-Speech*, with waiting times |
| `make listen` · `make listen-mic` | 👂 a recording, or **your voice**, turning into text live |
| `make think` | 🧠 type as the customer; watch tool calls and the reply |
| `make speak` · `make speak TEXT="…"` | 🗣️ text turning into voice, played as it arrives |
| `make agent` · `make agent-mic` | the whole agent: three recorded sentences, or **you** talking to it |
| `make studio` | 🖥️ **Agent Studio** in the browser, at http://localhost:8010 |
| `make app` | LangChain's original web app, at http://localhost:8000 |
| `make` | list everything |

Every terminal demo prints the same kind of line, so it matches the slides:

```text
+6.7s  LISTEN stt_output   Hi there! Can I get a turkey sandwich with Swiss cheese, lettuce, and mustard?
+7.5s  THINK  tool_call    add_to_order({'item': 'Turkey sandwich', 'quantity': 1, 'notes': 'swiss, lettuce, mustard'})
+8.1s  THINK  reply        Got it. Anything else?
+8.5s  SPEAK  first sound  1.8 s after the customer finished
```

## 🗺️ Read the code in this order

**1 · The agent:** [`sandwich_agent/main.py`](sandwich_agent/main.py) (LangChain's example; every fix is marked `# ENHANCED:`)

| # | Where | What it is |
|---|---|---|
| 1 | `pipeline` (bottom) | the whole agent in one line |
| 2 | `_stt_stream` | LISTEN: send voice pieces, give out what was heard |
| 3 | `add_to_order`, `confirm_order`, `create_agent` | THINK: tools, instructions, memory |
| 4 | `_agent_stream` | THINK: run the agent on each finished sentence |
| 5 | `_tts_stream` | SPEAK: one sentence at a time, voice comes back while the AI writes |
| 6 | `websocket_endpoint` | the server, commented step by step |

Full tour with line numbers: [`sandwich_agent/README.md`](sandwich_agent/README.md).

**2 · The terminal demos:** [`sandwich_agent/demos/`](sandwich_agent/demos): `1_listen.py` → `2_think.py` → `3_speak.py` → `4_full_agent.py` → `5_compare.py`. Each one is a few lines that import the real function from `main.py`.

**3 · Agent Studio:** [`agent_studio/`](agent_studio)

| # | File | What it is |
|---|---|---|
| 1 | `shop.py` | the shop: a SQLite database, **12 tools**, the agent, plugged into LangChain's pipeline |
| 2 | `server.py` | WebSocket: voice in → pipeline → every message out, plus the cost of the call |
| 3 | `web/app.js` | the page in 4 parts: connect · send voice · show messages · play voice |
| 4 | `web/mic.js`, `web/mic-worklet.js` | the microphone: a 3,200-byte piece every 0.1 s |
| 5 | `web/ui.js`, `web/index.html`, `web/style.css` | drawing only (light and dark theme) |

## 🥪 Things to say to the agent

| Say | Tool it uses |
|---|---|
| “What sandwiches do you have?” | `get_menu` |
| “What's today's special?” | `todays_special` |
| “Does the cookie have nuts?” | `check_allergens` |
| “A turkey with swiss, and a lemonade” | `add_to_order` |
| “Can I get roast beef?” (sold out) | `add_to_order` refuses it |
| “Actually, make that two” | `change_quantity` |
| “What do I have so far?” | `view_order` |
| “Use coupon student ten” | `apply_coupon` |
| “I'll pick it up at 1 pm” | `set_pickup_time` |
| “That's all, I'm Sam, please confirm” | `confirm_order` |
| “What's the status of order 1?” / “Cancel order 1” | `order_status` / `cancel_order` |
| “Where are you, and when do you close?” | `store_info` |

## 💰 What it costs

| Service | Free to start | Paid (list prices, Dec 2026) |
|---|---|---|
| **AssemblyAI** (listen) | $50 free credit on sign-up, no card | about $0.15–$0.30 per hour of streaming |
| **Cartesia** (speak) | 20,000 credits a month (≈ 1 per character, about 20 minutes of speech), non-commercial | from $5 a month for 100,000 credits |
| **OpenAI** (think, `make compare`, notebooks) | pay as you go | `gpt-5.4-mini`: $0.75 / $4.50 per million input / output tokens |

A whole Agent Studio call measured **about $0.06 per minute**. The live cost meter on the page shows the estimate for your call. Cartesia's free credits are the first limit you'll hit; a $5 plan covers a full class. Prices change, so check each provider's pricing page.

## 📁 What's in the repo

```text
sandwich_agent/     the agent (LangChain's sandwich-shop example) + demos/ for the terminal
agent_studio/       the live dashboard: shop database, 12 tools, WebSocket server, web page
notebooks/          1 · What voice is (used in class) · 2 · Two ways to build (optional)
voice_agent/        helpers for the notebooks and `make compare` (audio, charts, speech-to-speech)
assets/             videos, diagrams, pictures, the recorded customer
scripts/            how the notebooks, videos, diagrams and pictures are made
CLASS1_GUIDE.md     the run of show for teaching the session
ROADMAP.md          the plan for session 2 (Pipecat, interruptions, phone calls, testing and cost)
```

## 🙏 Credits

The agent in `sandwich_agent/` is LangChain's open-source **[voice-sandwich-demo](https://github.com/langchain-ai/voice-sandwich-demo)**, kept as close to the original as possible. Fixes are marked in the code with `# ENHANCED:` and a short reason. Speech-to-text by AssemblyAI, text-to-speech by Cartesia, the LLM by OpenAI.
