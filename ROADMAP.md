# Voice Agents Cohort: Roadmap

**The course teaches voice AI engineering:** how to build, ship and run voice agents. Model internals appear only as short walkthroughs where they help an engineering decision.

## What "everything in a voice AI agent" means: five layers

| Layer | The question it answers | Where |
|---|---|---|
| 1 · Pipeline | How does voice become a reply and come back? | Session 1 ✅ |
| 2 · Conversation | Does it feel like talking to a person? (interruptions, turn-taking, pauses, fillers) | Session 2 |
| 3 · Connection | How do real callers reach it? (phone numbers, WebRTC, transfers, outbound) | Session 2 |
| 4 · Brain | Can it do real work? (flows, tools, knowledge, actions after the call) | Session 2 |
| 5 · Production | Can you trust it with customers? (latency, testing, monitoring, cost, deploy, safety) | Session 3 |

---

## Session 1 · How a voice agent works (done)
Built by hand: what voice is (Notebook 1), the Sandwich vs Speech-to-Speech (`make compare`), LangChain's sandwich agent stage by stage (`make listen / think / speak / agent`), the WebSocket server, Agent Studio (`make studio`), the market map.

---

## Session 2 · Build a real voice agent
**Goal:** students leave with an agent they can phone, that handles interruptions and does real work.

| # | Topic | What students see and do |
|---|---|---|
| 1 | **From hand-built to Pipecat** | The same sandwich agent in a real framework. Walkthrough: our messages = frames, our stages = processors, our WebSocket = transport. |
| 2 | **Conversation that feels human** | Interruptions (barge-in); turn-taking: silence timer vs Smart Turn; fillers ("let me check that…") while a slow tool runs. Live: the same call with and without interruptions. |
| 3 | **Real phone calls (Twilio)** | A number on screen; students call it. Walkthrough: phone audio is 8,000 measurements/s (Session 1's maths). Transfer to a human, voicemail detection; outbound calls as a slide. |
| 4 | **A brain that does real work** | Conversation flows (greet → order → confirm → pay); a knowledge base (the shop's FAQ); after the call: summary, order to a system, follow-up message. |
| 5 | **Swap any part** | AssemblyAI ↔ Deepgram, Cartesia ↔ ElevenLabs, sandwich ↔ speech-to-speech: one line each, compared live. |

**Homework:** give the agent your own use case (clinic, salon, support) and call it.
**Needs before class:** a Twilio account with one number; Pipecat installed; a Deepgram key (free credit).

---

## Session 3 · Make it production-ready
**Goal:** students know how to test, run and trust a voice agent with real customers.

| # | Topic | What students see and do |
|---|---|---|
| 1 | **Latency engineering** | Measure every stage, find the slow one, fix it (faster models, streaming, closer region). |
| 2 | **Testing** | Simulated callers phone the agent 50 times (happy path, angry, noisy, accents); an AI judge scores each call; failures become regression tests. |
| 3 | **Monitoring** | Every call's transcript, recording, timings and errors; dashboards for success rate and drop-offs. |
| 4 | **Cost** | Cost per minute per part (the Agent Studio meter) and how to cut it. |
| 5 | **Deploy and scale** | Many calls at once: Pipecat Cloud / LiveKit Cloud, or your own server. |
| 6 | **Safety and compliance** | Personal-data redaction, recording consent, AI disclosure, guardrails, voice prompt-injection. |
| 7 | **Build vs buy** | The same agent in Vapi or Retell; when a platform beats building. |
| 8 | **Capstone** | An AI phone receptionist: books, answers questions, transfers to a human, logs everything. Students demo. |

---

## Format
**Recommended: two sessions.** Setup (Pipecat, Twilio, keys) needs class time; the gap lets students build their own agent, which Session 3 then tests and hardens; each session has its own payoff (Session 2: phone your agent · Session 3: your agent survives 50 simulated callers).

**If only one session is possible:** all of Session 2, then a closing block on latency, testing and cost from Session 3 (slides + Agent Studio); deploy, monitoring and safety become a reading list.
