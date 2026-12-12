# Voice Agents Cohort: Roadmap

Two sessions (2.5–3 h each). The capstone is homework. Optionally, a short third call for capstone demos.

**Core idea:** Session 1 builds everything **by hand** so students understand it. Session 2 rebuilds it with **one framework (Pipecat)** and makes it a real phone product.

## The tools, as 4 types

| Type | Tools | How we teach it |
|---|---|---|
| Building blocks (listen/speak services) | Deepgram, AssemblyAI, ElevenLabs, Cartesia, OpenAI | Session 1, used in the notebooks |
| Speech-to-speech models | OpenAI Realtime, Gemini Live | Session 1, Notebook 2 (Gemini Live = one slide) |
| Open-source frameworks | **Pipecat** (hands-on), LiveKit Agents (one line) | Session 2, build with Pipecat |
| Managed platforms | Vapi, Retell | Session 2, 10-minute demo plus trade-offs |

## Session 1 · How a voice agent works (built by hand)

| # | Topic | Material | Status |
|---|---|---|---|
| 0 | Why voice agents are taking off, use cases, ROI | slides | to prepare |
| 1 | What voice is: sound → numbers → bytes → packets | Notebook 1 | ready |
| 2 | What a voice agent is; Sandwich vs Speech-to-Speech | Notebook 2 | ready |
| 3 | The sandwich project: listen / think (tools) / speak, streaming | Notebook 3 | ready |
| 4 | Build your own WebSocket server, then a live browser demo | Notebook 4 | ready (live mic still to test) |
| 5 | The stack map: STT/TTS providers, S2S models, frameworks, platforms | 1–2 slides | to prepare |

## Session 2 · From demo to a real phone agent (built with Pipecat)

| # | Topic | Material | Status |
|---|---|---|---|
| 1 | Same agent rebuilt in Pipecat (frames = our events, processors = our stages) | Notebook 5 | to build |
| 2 | Interruptions (barge-in) and turn-taking (VAD + Smart Turn) | Notebook 5 | to build |
| 3 | Telephony: Twilio number → Pipecat, inbound calls, transfer to a human; outbound as a slide | Notebook 6 | to build (needs a Twilio account) |
| 4 | Agentic voice: call state, one RAG tool; multi-agent handoff as a diagram | Notebook 6 | to build |
| 5 | Vapi/Retell demo; build vs buy (crossover at about 10–50K min/month) | slides | to prepare |
| 6 | Evals: simulated callers (saved WAVs) plus an LLM judge | Notebook 7 | to build |
| 7 | Cost per minute, PII redaction, compliance, voice safety | Notebook 7 plus checklist | to build |
| 8 | Capstone brief: AI phone receptionist (book, transfer, log) | homework | to prepare |

## Kept deliberately small

- Multi-agent handoffs and RAG: shown as "where it plugs in", not built in depth.
- LiveKit: one line ("the other big open-source option, same ideas").
- Vapi/Retell: demo only.
