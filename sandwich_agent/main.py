import asyncio
import contextlib
import os
import re
from pathlib import Path
from typing import AsyncIterator
from uuid import uuid4

import uvicorn
from dotenv import load_dotenv
from fastapi import FastAPI, WebSocket
from fastapi.middleware.cors import CORSMiddleware
from langchain.agents import create_agent
from langchain.messages import AIMessage, HumanMessage, ToolMessage
from langchain_core.runnables import RunnableGenerator
from langgraph.checkpoint.memory import InMemorySaver
from starlette.staticfiles import StaticFiles

from assemblyai_stt import AssemblyAISTT
from cartesia_prompts import CARTESIA_TTS_SYSTEM_PROMPT
from cartesia_tts import CartesiaTTS  # ENHANCED: was `components.python.src.cartesia_tts`, which crashed on start
from events import (
    AgentChunkEvent,
    AgentEndEvent,
    ToolCallEvent,
    ToolResultEvent,
    VoiceAgentEvent,
    event_to_dict,
)
from utils import merge_async_iters

load_dotenv()

# Static files are served from the shared web build output
STATIC_DIR = Path(__file__).parent / "web"  # ENHANCED: the web page now lives next to this file

if not STATIC_DIR.exists():
    raise RuntimeError(
        f"Web build not found at {STATIC_DIR}. "
        "Run 'make build-web' or 'make dev-py' from the project root."
    )

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def add_to_order(item: str, quantity: int) -> str:
    """Add an item to the customer's sandwich order.

    Args:
        item: ONE complete sandwich including meat, cheese and toppings,
            e.g. "turkey sandwich with swiss, lettuce and mustard".
            Never add cheese or toppings as separate items.
        quantity: How many of this exact sandwich to add.
    """
    # ENHANCED: a clearer docstring. The AI reads it to decide HOW to call the tool;
    # with the one-line version it added "swiss", "lettuce"... as separate items.
    return f"Added {quantity} x {item} to the order."


def confirm_order(order_summary: str) -> str:
    """Send the final order to the kitchen.

    Only call this AFTER the customer has said the order is complete
    and asked you to confirm it.

    Args:
        order_summary: Short summary of every item and quantity.
    """
    # ENHANCED: says WHEN to use it (it used to confirm orders nobody asked to confirm).
    return f"Order confirmed: {order_summary}. Sending to kitchen."


# ENHANCED: an f-string, so {CARTESIA_TTS_SYSTEM_PROMPT} is really inserted
# (the original used JavaScript-style ${...}, so the AI got that text literally)
system_prompt = f"""
You are a helpful sandwich shop assistant. Your goal is to take the user's order.
Be concise and friendly.

Available toppings: lettuce, tomato, onion, pickles, mayo, mustard.
Available meats: turkey, ham, roast beef.
Available cheeses: swiss, cheddar, provolone.

{CARTESIA_TTS_SYSTEM_PROMPT}
"""

agent = create_agent(
    model=os.getenv("LLM_MODEL", "anthropic:claude-haiku-4-5"),  # ENHANCED: choose the model in .env
    tools=[add_to_order, confirm_order],
    system_prompt=system_prompt,
    checkpointer=InMemorySaver(),
)


async def _stt_stream(
    audio_stream: AsyncIterator[bytes],
) -> AsyncIterator[VoiceAgentEvent]:
    """
    Transform stream: Audio (Bytes) → Voice Events (VoiceAgentEvent)

    This function takes a stream of audio chunks and sends them to AssemblyAI for STT.

    It uses a producer-consumer pattern where:
    - Producer: A background task reads audio chunks from audio_stream and sends
      them to AssemblyAI via WebSocket. This runs concurrently with the consumer,
      allowing transcription to begin before all audio has arrived.
    - Consumer: The main coroutine receives transcription events from AssemblyAI
      and yields them downstream. Events include both partial results (stt_chunk)
      and final transcripts (stt_output).

    Args:
        audio_stream: Async iterator of PCM audio bytes (16-bit, mono, 16kHz)

    Yields:
        STT events (stt_chunk for partials, stt_output for final transcripts)
    """
    stt = AssemblyAISTT(sample_rate=16000)

    async def send_audio():
        """
        Background task that pumps audio chunks to AssemblyAI.

        This runs concurrently with the main coroutine, continuously reading
        audio chunks from the input stream and forwarding them to AssemblyAI.
        When the input stream ends, it signals completion by closing the
        WebSocket connection.
        """
        try:
            # Stream each audio chunk to AssemblyAI as it arrives
            async for audio_chunk in audio_stream:
                await stt.send_audio(audio_chunk)
        finally:
            # Signal to AssemblyAI that audio streaming is complete
            await stt.close()

    # Launch the audio sending task in the background
    # This allows us to simultaneously receive transcripts in the main coroutine
    send_task = asyncio.create_task(send_audio())

    try:
        # Consumer loop: receive and yield transcription events as they arrive
        # from AssemblyAI. The receive_events() method listens on the WebSocket
        # for transcript events and yields them as they become available.
        async for event in stt.receive_events():
            yield event
    finally:
        # Cleanup: ensure the background task is cancelled and awaited
        with contextlib.suppress(asyncio.CancelledError):
            send_task.cancel()
            await send_task
        # Ensure the WebSocket connection is closed
        await stt.close()


async def _agent_stream(
    event_stream: AsyncIterator[VoiceAgentEvent],
) -> AsyncIterator[VoiceAgentEvent]:
    """
    Transform stream: Voice Events → Voice Events (with Agent Responses)

    This function takes a stream of upstream voice agent events and processes them.
    When an stt_output event arrives, it passes the transcript to the LangChain agent.
    The agent streams back its response tokens as agent_chunk events.
    Tool calls and results are also emitted as separate events.
    All other upstream events are passed through unchanged.

    The passthrough pattern ensures downstream stages (like TTS) can observe all
    events in the pipeline, not just the ones this stage produces. This enables
    features like displaying partial transcripts while the agent is thinking.

    Args:
        event_stream: An async iterator of upstream voice agent events

    Yields:
        All upstream events plus agent_chunk, tool_call, and tool_result events
    """
    # Generate a unique thread ID for this conversation session
    # This allows the agent to maintain conversation context across multiple turns
    # using the checkpointer (InMemorySaver) configured in the agent
    thread_id = str(uuid4())

    # Process each event as it arrives from the upstream STT stage
    async for event in event_stream:
        # Pass through all events to downstream consumers
        yield event

        # When we receive a final transcript, invoke the agent
        if event.type == "stt_output":
            # Stream the agent's response using LangChain's astream method.
            # stream_mode="messages" yields message chunks as they're generated.
            # ENHANCED: ask for TWO kinds of updates at once:
            #   "messages" -> the reply word by word (so we can start speaking early)
            #   "updates"  -> each finished step, with COMPLETE tool calls and results
            # (the original read tool calls from half-written word-by-word pieces,
            #  which could carry unfinished arguments)
            stream = agent.astream(
                {"messages": [HumanMessage(content=event.transcript)]},
                {"configurable": {"thread_id": thread_id}},
                stream_mode=["messages", "updates"],
            )

            async for mode, payload in stream:
                if mode == "messages":
                    message, metadata = payload
                    # Emit agent chunks (pieces of the AI's reply text)
                    if isinstance(message, AIMessage) and message.text:
                        yield AgentChunkEvent.create(message.text)
                    continue

                # mode == "updates": payload looks like {"model": {...}} or {"tools": {...}}
                for step in payload.values():
                    for message in (step or {}).get("messages", []):
                        # Emit tool calls (the AI decided to use a tool)
                        if isinstance(message, AIMessage):
                            for tool_call in message.tool_calls:
                                yield ToolCallEvent.create(
                                    id=tool_call.get("id") or str(uuid4()),
                                    name=tool_call["name"],
                                    args=tool_call["args"],
                                )
                        # Emit tool results (what the tool returned)
                        elif isinstance(message, ToolMessage):
                            yield ToolResultEvent.create(
                                tool_call_id=message.tool_call_id,
                                name=message.name or "",
                                result=str(message.content),
                            )

            # Signal that the agent has finished responding for this turn
            yield AgentEndEvent.create()


async def _tts_stream(
    event_stream: AsyncIterator[VoiceAgentEvent],
) -> AsyncIterator[VoiceAgentEvent]:
    """
    Transform stream: Voice Events → Voice Events (with Audio)

    This function takes a stream of upstream voice agent events and processes them.
    When agent_chunk events arrive, it sends the text to Cartesia for TTS synthesis.
    Audio is streamed back as tts_chunk events as it's generated.
    All upstream events are passed through unchanged.

    It uses merge_async_iters to combine two concurrent streams:
    - process_upstream(): Iterates through incoming events, yields them for
      passthrough, and sends agent text chunks to Cartesia for synthesis.
    - tts.receive_events(): Yields audio chunks from Cartesia as they are
      synthesized.

    The merge utility runs both iterators concurrently, yielding items from
    either stream as they become available. This allows audio generation to
    begin before the agent has finished generating all text, minimizing latency.

    Args:
        event_stream: An async iterator of upstream voice agent events

    Yields:
        All upstream events plus tts_chunk events for synthesized audio
    """
    tts = CartesiaTTS()

    async def process_upstream() -> AsyncIterator[VoiceAgentEvent]:
        """
        Process upstream events, yielding them while sending text to Cartesia.

        This async generator serves two purposes:
        1. Pass through all upstream events (stt_chunk, stt_output, agent_chunk)
           so downstream consumers can observe the full event stream.
        2. Send agent text to Cartesia one sentence at a time.
        """
        # ENHANCED: speak sentence by sentence. The original waited for the WHOLE
        # reply (agent_end) before sending anything, so the customer heard nothing
        # until the AI had finished writing.
        buffer = ""
        try:
            async for event in event_stream:
                # Pass through all events to downstream consumers
                yield event
                if event.type == "agent_chunk":
                    buffer += event.text
                    # Is there at least one finished sentence? Send it now.
                    *finished, buffer = re.split(r"(?<=[.!?])\s+", buffer)
                    for sentence in finished:
                        await tts.send_text(sentence)
                # The agent finished (or is about to use a tool): send what's left
                if event.type in ("tool_call", "agent_end"):
                    await tts.send_text(buffer)
                    buffer = ""
                if event.type == "agent_end":
                    await tts.end_turn()
        finally:
            # ENHANCED: when the input ends, close Cartesia so the audio side
            # finishes too (otherwise the pipeline waits forever at the end).
            await tts.close()

    try:
        # Merge the processed upstream events with TTS audio events
        # Both streams run concurrently, yielding events as they arrive
        async for event in merge_async_iters(process_upstream(), tts.receive_events()):
            yield event
    finally:
        # Cleanup: close the WebSocket connection to Cartesia
        await tts.close()


pipeline = (
    RunnableGenerator(_stt_stream)  # Audio -> STT events
    | RunnableGenerator(_agent_stream)  # STT events -> STT + Agent events
    | RunnableGenerator(_tts_stream)  # STT + Agent events -> All events
)


# ---------------------------------------------------------------------------------------
# THE SERVER: the phone line between the browser and the agent.
#
#   browser 🎤 ──voice pieces──► receive_bytes ─► yield ─► pipeline (LISTEN | THINK | SPEAK)
#   browser 🔊 ◄──JSON messages── send_json ◄─────────────────────┘
#
# The browser holds the microphone and the speaker; the server holds the agent (and the
# API keys). One open WebSocket carries voice UP and answers DOWN at the same time.
# ---------------------------------------------------------------------------------------

# 1. PICK UP THE PHONE
#    When a browser connects to ws://localhost:8000/ws, run the function below.
#    One run of this function = one phone call with one browser.
@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()                     # the line is open, and stays open

    # 2. THE BROWSER'S VOICE, AS A STREAM
    #    The browser sends a piece of voice every 0.1 s (3,200 bytes).
    #    This little function waits for each piece and hands it out with `yield`.
    #    Defining it runs nothing yet: it's "the microphone, as a stream of pieces".
    async def websocket_audio_stream() -> AsyncIterator[bytes]:
        """Async generator that yields audio bytes from the websocket."""
        while True:                              # for the whole call...
            data = await websocket.receive_bytes()   # ...wait for the next voice piece
            yield data                           # ...and hand it to the pipeline
        # NOTE: when the browser hangs up, receive_bytes() raises WebSocketDisconnect,
        # which is not caught here, so the server prints an error. Agent Studio's
        # server.py catches it (`except WebSocketDisconnect: return`) to end cleanly.

    # 3. PUSH THE VOICE THROUGH THE AGENT
    #    pipeline = LISTEN | THINK | SPEAK.  atransform = "stream in, stream out".
    #    In: voice pieces.  Out: every message the agent makes:
    #      stt_chunk / stt_output   what the customer said
    #      tool_call / agent_chunk  what the agent did and is replying
    #      tts_chunk                the agent's voice
    output_stream = pipeline.atransform(websocket_audio_stream())

    # 4. SEND EVERY MESSAGE BACK TO THE BROWSER
    #    Each message becomes JSON, e.g. {"type": "stt_output", "transcript": "Can I get..."}
    #    (voice goes as text-encoded audio), and is sent down the same open line.
    #    The page shows the text and plays the voice.
    # Process all events from the pipeline, sending events back to the client
    async for event in output_stream:
        await websocket.send_json(event_to_dict(event))


# 5. SERVE THE WEB PAGE (nothing to do with the call)
#    Opening http://localhost:8000 gives the browser the page with the microphone button.
app.mount("/", StaticFiles(directory=STATIC_DIR, html=True), name="static")


if __name__ == "__main__":
    uvicorn.run("main:app", port=8000, reload=True)
