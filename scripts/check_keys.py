"""Ping every provider the course can use and report which keys work.

    uv run python scripts/check_keys.py
"""

import asyncio
import base64
import json
import os

import httpx
import websockets
from dotenv import load_dotenv

load_dotenv()
OK, BAD, SKIP = "\033[32m✔\033[0m", "\033[31m✘\033[0m", "\033[33m–\033[0m"


async def openai():
    k = os.getenv("OPENAI_API_KEY")
    if not k:
        return SKIP, "OPENAI_API_KEY not set"
    r = httpx.get("https://api.openai.com/v1/models/gpt-realtime", headers={"Authorization": f"Bearer {k}"})
    return (OK, "LLM + STT + TTS + Realtime S2S") if r.status_code == 200 else (BAD, r.text[:120])


async def anthropic():
    k = os.getenv("ANTHROPIC_API_KEY")
    if not k:
        return SKIP, "ANTHROPIC_API_KEY not set (official demo's LLM: claude-haiku-4-5)"
    r = httpx.post("https://api.anthropic.com/v1/messages", headers={"x-api-key": k, "anthropic-version": "2023-06-01"},
                   json={"model": "claude-haiku-4-5", "max_tokens": 5, "messages": [{"role": "user", "content": "hi"}]})
    return (OK, "claude-haiku-4-5 reachable") if r.status_code == 200 else (BAD, r.text[:120])


async def assemblyai():
    k = os.getenv("ASSEMBLYAI_API_KEY")
    if not k:
        return SKIP, "ASSEMBLYAI_API_KEY not set (official demo's STT)"
    try:
        async with websockets.connect("wss://streaming.assemblyai.com/v3/ws?sample_rate=16000&format_turns=true",
                                      additional_headers={"Authorization": k}) as ws:
            msg = json.loads(await asyncio.wait_for(ws.recv(), 10))
            await ws.send(json.dumps({"type": "Terminate"}))
            return (OK, f"streaming v3 session {msg.get('id','')[:8]}") if msg.get("type") == "Begin" else (BAD, str(msg)[:120])
    except Exception as e:
        return BAD, str(e)[:120]


async def cartesia():
    k = os.getenv("CARTESIA_API_KEY")
    if not k:
        return SKIP, "CARTESIA_API_KEY not set (official demo's TTS)"
    try:
        async with websockets.connect("wss://api.cartesia.ai/tts/websocket?cartesia_version=2025-04-16",
                                      additional_headers={"X-API-Key": k}) as ws:
            await ws.send(json.dumps({"model_id": "sonic-3", "transcript": "Hello!", "context_id": "check",
                                      "voice": {"mode": "id", "id": "db6b0ed5-d5d3-463d-ae85-518a07d3c2b4"},
                                      "output_format": {"container": "raw", "encoding": "pcm_s16le", "sample_rate": 24000}}))
            n = 0
            while True:
                m = json.loads(await asyncio.wait_for(ws.recv(), 10))
                if m.get("type") == "chunk":
                    n += len(base64.b64decode(m["data"]))
                if m.get("done") or m.get("type") in ("done", "error"):
                    break
            return (OK, f"sonic-3 returned {n/48000:.2f}s of audio") if n else (BAD, str(m)[:120])
    except Exception as e:
        return BAD, str(e)[:120]


async def elevenlabs():
    k = os.getenv("ELEVENLABS_API_KEY")
    if not k:
        return SKIP, "ELEVENLABS_API_KEY not set"
    r = httpx.post("https://api.elevenlabs.io/v1/text-to-speech/21m00Tcm4TlvDq8ikWAM?output_format=pcm_16000",
                   headers={"xi-api-key": k}, json={"text": "Hi.", "model_id": "eleven_flash_v2_5"})
    return (OK, "TTS works") if r.status_code == 200 else (BAD, r.json().get("detail", {}).get("message", r.text)[:120])


async def main():
    for name, fn in [("OpenAI", openai), ("Anthropic", anthropic), ("AssemblyAI", assemblyai),
                     ("Cartesia", cartesia), ("ElevenLabs", elevenlabs)]:
        mark, msg = await fn()
        print(f"{mark} {name:11s} {msg}")


asyncio.run(main())
