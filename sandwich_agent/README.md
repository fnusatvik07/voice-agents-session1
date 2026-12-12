# The Sandwich Project: code tour

A voice agent that takes sandwich orders. You talk, it **listens**, **thinks** (and calls tools), then **speaks** back.

```
 your voice ──► LISTEN ──► THINK ──► SPEAK ──► the agent's voice
   (bytes)      AssemblyAI   LLM agent  Cartesia    (bytes)
                speech→text  + tools    text→speech
```

This is LangChain's sandwich-shop demo. Every change we made is marked in the code with an `# ENHANCED:` comment explaining why.

---

## The folder

```
sandwich_agent/
├── events.py            ① the "messages" that flow through the agent
├── utils.py             ② one helper: run two streams at the same time
├── assemblyai_stt.py    ③ LISTEN: talks to AssemblyAI (speech → text)
├── cartesia_tts.py      ④ SPEAK: talks to Cartesia (text → speech)
├── cartesia_prompts.py  ⑤ rules that make the AI write speakable text
├── main.py              ⑥ THE AGENT: tools, LLM, the 3 stages, the pipeline, the server
├── web/                 ⑦ the browser page (mic button, speaker, live transcript), already built
└── demos/               ⑧ run each part by itself in the terminal (for class)
    ├── 1_listen.py        LISTEN only
    ├── 2_think.py         THINK only (you type)
    ├── 3_speak.py         SPEAK only
    ├── 4_full_agent.py    all three together
    └── 5_compare.py       the Sandwich vs Speech-to-Speech, same customer
```

## Reading order for class

Open the files in this order. The bold column is the one line to remember for each file.

| # | File | Open it and point at… | One line to remember |
|---|---|---|---|
| 1 | `main.py` lines 313–317 | `pipeline = RunnableGenerator(_stt_stream) \| … \| …` | **The whole agent is these 3 stages joined by `\|`.** Start here, then explain each one. |
| 2 | `events.py` | `STTChunkEvent`, `STTOutputEvent`, `AgentChunkEvent`, `ToolCallEvent`, `TTSChunkEvent`; `event_to_dict` at the bottom | **Everything that happens is an event with a `type`.** The browser receives these as JSON. |
| 3 | `main.py` `_stt_stream` (line 102) | `send_audio()` runs in the background; `async for event in stt.receive_events(): yield event` | **LISTEN sends bytes up and yields text events back, at the same time.** |
| 4 | `assemblyai_stt.py` | the `URL params` and the `end_of_turn and turn_is_formatted` check (ENHANCED) | **AssemblyAI decides when the customer has finished.** |
| 5 | `main.py` tools (lines 54–78) | `add_to_order`, `confirm_order` and their docstrings | **A tool is a normal Python function. The AI reads the docstring to know when to use it.** |
| 6 | `main.py` `system_prompt` + `create_agent` (lines 81–99) | instructions, `tools=[…]`, `checkpointer=InMemorySaver()` | **Agent = LLM + instructions + tools + memory.** |
| 7 | `cartesia_prompts.py` | "No Special Characters", "numbers as words" | **The reply will be spoken, so no emoji, markdown or lists.** |
| 8 | `main.py` `_agent_stream` (line 162) | `yield event` first, then `if event.type == "stt_output": agent.astream(...)` | **Pass every event on; when a final transcript arrives, run the agent.** |
| 9 | `main.py` `_tts_stream` (line 240) | the sentence-by-sentence `buffer` (ENHANCED) and `merge_async_iters(...)` | **Send each finished sentence to Cartesia straight away; audio comes back while the AI is still writing.** |
| 10 | `cartesia_tts.py` | `send_text` (`"continue": True`) and `end_turn` | **One Cartesia "context" per reply keeps the voice smooth across sentences.** |
| 11 | `utils.py` | `merge_async_iters` | **Take items from two streams, whichever is ready first.** |
| 12 | `main.py` `websocket_endpoint` (line 333) | `receive_bytes()` → `pipeline.atransform(...)` → `send_json(...)` | **The server: browser bytes in, events out as JSON.** (Agent Studio's `server.py` is the same shape.) |

### The 3 rules every stage follows
1. It **receives a stream** of events (or bytes) and **returns a stream** of events (`async def … yield`).
2. It **passes every incoming event on** (`yield event`), so the browser sees everything.
3. It **adds its own events** when it has something new.

## Run each part by itself (from the project root)

| Command | What it shows | Keys used |
|---|---|---|
| `make listen` | a recorded customer becomes text: grey = live guesses, blue = final sentence | AssemblyAI |
| `make listen-mic` | the same with **your** voice | AssemblyAI |
| `make think` | type as the customer; watch tool calls and the reply stream in | OpenAI |
| `make speak` · `make speak TEXT="..."` | text becomes voice, played as it arrives | Cartesia |
| `make agent` | 3 recorded sentences through the whole agent, spoken aloud | all three |
| `make agent-mic` | talk to the whole agent in the terminal (**headphones!**) | all three |
| `make compare` | the same sentence through the Sandwich step by step and through Speech-to-Speech | OpenAI |
| `make app` | LangChain's own web app: open http://localhost:8000 | all three |
| `make studio` | Agent Studio: watch every step live, with a shop database: http://localhost:8010 | all three |

Every demo prints the same kind of line:
```
+6.7s  LISTEN stt_output   Hi there! Can I get a turkey sandwich...
+7.5s  THINK  tool_call    add_to_order({'item': '...', 'quantity': 1})
+8.1s  THINK  reply        Got it. Anything else?
+8.5s  SPEAK  first sound  1.8 s after the customer finished
```
The demos import the **real** functions from `main.py` (`_stt_stream`, `_agent_stream`, `_tts_stream`, `pipeline`), not copies.
The helpers they share (recordings, microphone, speaker, that printer) are in `demos/_common.py`.

## Settings you can change (`.env`)

| Setting | What it changes | Try |
|---|---|---|
| `LLM_MODEL` | the AI brain | `openai:gpt-5.4-mini` (default here), `anthropic:claude-haiku-4-5` |
| `ASSEMBLYAI_EOT_CONFIDENCE` | how sure AssemblyAI must be that you finished (0–1) | `0.8`; lower = answers sooner, more interruptions |
| `ASSEMBLYAI_MIN_EOT_SILENCE_MS` | minimum silence before ending your turn | `900`; try `400` and `1500` and feel the difference |
| voice id in `cartesia_tts.py` | the agent's voice | any voice id from the Cartesia playground |
