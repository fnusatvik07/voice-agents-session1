# Agent Studio: watch the Sandwich agent work, live

```bash
make studio          # then open http://localhost:8010
```

* **▶ Play demo customer** streams the recorded order (no microphone needed).
* **🎤 Talk to it** uses your microphone. Use headphones, or the agent hears itself.

## Read the code in this order

| # | File | Lines | What it does |
|---|---|---|---|
| 1 | `shop.py` | ~190 | the shop: a SQLite database (menu, orders), 6 tools, the agent, and LangChain's pipeline with this agent as the brain |
| 1b | `server.py` | ~45 | accepts the WebSocket, pushes the voice pieces through the pipeline, sends every message back |
| 2 | `web/app.js` | ~110 | the page in 4 parts: **1** connect · **2** send voice (mic or recording) · **3** show each message · **4** play the agent's voice |
| 3 | `web/mic.js` + `web/mic-worklet.js` | ~20 + ~30 | the microphone: 16,000 measurements a second, a 3,200-byte piece every 0.1 s |
| 4 | `web/ui.js` | | only drawing: boxes lighting up, chat bubbles, order ticket, timings |
| 5 | `../sandwich_agent/main.py` | | the agent itself (LangChain, unchanged): `_stt_stream`, `_agent_stream`, `_tts_stream`, `pipeline` |

What travels over the WebSocket:

| Direction | What | Example |
|---|---|---|
| browser → server | voice pieces (binary) | 3,200 bytes every 0.1 s |
| server → browser | messages (JSON) | `{"type": "stt_output", "transcript": "Can I get…", "ms": 6539}` |

## The shop agent (`shop.py`)

| Tool | What the customer says | What it does in the database |
|---|---|---|
| `get_menu` | "What do you have?" | reads `menu` (prices, sold out today) |
| `add_to_order` | "A turkey with swiss, and a lemonade" | adds rows to `order_items` (refuses sold-out items) |
| `change_quantity` | "Make that two" / "No ham, actually" | changes or removes a row |
| `view_order` | "What do I have so far?" | reads the open order and its total |
| `confirm_order` | "That's all, I'm Sam, please confirm" | marks the order `sent to kitchen`, gives an order number |
| `order_status` | "What's the status of order 3?" | looks up an earlier order |

Roast beef is **sold out** on purpose: ask for it to show the agent checking the database.

LISTEN (`_stt_stream`) and SPEAK (`_tts_stream`) are LangChain's, unchanged. Only THINK's agent is ours:
`main.agent = agent`, then the same `pipeline = LISTEN | THINK | SPEAK` as `main.py`.
