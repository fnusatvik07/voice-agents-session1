"""Agent Studio: the server.

    make studio        then open http://localhost:8010

The browser sends voice pieces over a WebSocket. We push them through the pipeline
(LISTEN | THINK | SPEAK: LangChain's stages from sandwich_agent/main.py, with the
shop agent from shop.py as the brain) and send every message back to the browser.
"""
import os
import re
import time
from pathlib import Path

from fastapi import FastAPI, Request, WebSocket, WebSocketDisconnect
from fastapi.staticfiles import StaticFiles

import shop                            # the database, the tools, and the pipeline
import terminal_log as log             # the colourful live log in this terminal
from events import event_to_dict       # a message -> JSON (from LangChain's project)

ROOT = Path(__file__).resolve().parent.parent
MODEL = os.getenv("LLM_MODEL", "openai:gpt-4.1-mini")
app = FastAPI()
log.banner(8010, MODEL)

# What each service costs (US dollars, December 2026 list prices: check the providers' pricing pages).
PRICES = {
    "listen_per_hour": 0.30,          # AssemblyAI streaming speech-to-text, per hour of audio
    "think_per_m_in": 0.75,           # the LLM (gpt-5.4-mini), per million input tokens
    "think_per_m_out": 4.50,          #                         per million output tokens
    "speak_per_k_chars": 0.05,        # Cartesia text-to-speech, per 1,000 characters (Pro plan)
}


@app.middleware("http")
async def show_requests(request: Request, call_next):   # print the page's normal web requests too
    what = {"/": "the page", "/shop": "menu, tools and the open order (from the database)",
            "/reset": "a fresh shop: order #1"}.get(request.url.path)
    if what:
        log.http(request.method, request.url.path, what)
    return await call_next(request)


@app.get("/shop")
def shop_now():                                      # the page asks for this to draw the menu, tools and order
    return {"menu": shop.menu_rows(), "tools": shop.tool_list(), "order": shop.current_order()}


@app.post("/reset")
def reset():                                         # the page's "Reset" button: a fresh shop, order #1
    shop.setup()
    return shop_now()


@app.websocket("/ws")
async def phone_call(ws: WebSocket):
    await ws.accept()                                  # the browser connected: the line is open
    start = time.time()
    used = {"voice_bytes": 0, "reply_chars": 0, "tokens_at_start": tokens_so_far()}
    call = log.CallLog(f"{ws.client.host}:{ws.client.port}")   # the terminal log for this call
    last_cost = {}

    async def voice_pieces():                          # the browser's voice, one piece at a time
        try:
            while True:
                piece = await ws.receive_bytes()       # 3,200 bytes = 0.1 s of voice
                used["voice_bytes"] += len(piece)
                call.voice_in(piece)
                yield piece
        except WebSocketDisconnect:                    # the browser hung up
            return

    try:
        async for event in shop.pipeline.atransform(voice_pieces()):
            message = event_to_dict(event)             # e.g. {"type": "stt_output", "transcript": "..."}
            message["ms"] = round((time.time() - start) * 1000)   # when it happened, for the page's timeline
            await ws.send_json(message)                # send it to the browser
            call.event(event, MODEL)                   # ...and show it in the terminal

            if event.type == "tool_result":            # a tool may have changed the database:
                order = shop.current_order()
                await ws.send_json({"type": "order", "order": order})
                call.database(order)
            if event.type == "agent_chunk":            # count what SPEAK has to say (voice tags removed)
                used["reply_chars"] += len(re.sub(r"<[^>]*>", "", event.text))
            if event.type == "agent_end":              # after every reply: what this call has cost so far
                c = cost(used)
                await ws.send_json({"type": "cost", **c})
                call.turn_cost(c, last_cost); last_cost = c
    except Exception as e:                             # usually: the browser closed the line mid-message
        print(f"   (call stopped: {type(e).__name__})")
    finally:
        call.ended(last_cost)


def tokens_so_far():
    """All LLM tokens used since the server started (counted by shop.usage)."""
    totals = shop.usage.usage_metadata.values()
    return sum(t.get("input_tokens", 0) for t in totals), sum(t.get("output_tokens", 0) for t in totals)


def cost(used):
    """Turn what this call used into dollars."""
    seconds = used["voice_bytes"] / 32000                        # 16,000 measurements x 2 bytes = 1 s
    tokens_in, tokens_out = (a - b for a, b in zip(tokens_so_far(), used["tokens_at_start"]))
    listen = seconds / 3600 * PRICES["listen_per_hour"]
    think = tokens_in / 1e6 * PRICES["think_per_m_in"] + tokens_out / 1e6 * PRICES["think_per_m_out"]
    speak = used["reply_chars"] / 1000 * PRICES["speak_per_k_chars"]
    return {"seconds": round(seconds, 1), "tokens_in": tokens_in, "tokens_out": tokens_out, "chars": used["reply_chars"],
            "listen": listen, "think": think, "speak": speak, "total": listen + think + speak}


app.mount("/audio", StaticFiles(directory=ROOT / "assets" / "audio"))           # the demo customer's recordings
app.mount("/", StaticFiles(directory=Path(__file__).parent / "web", html=True))  # the page
