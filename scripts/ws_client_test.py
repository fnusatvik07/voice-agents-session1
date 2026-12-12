"""Pretend to be the browser: stream a WAV to ws://localhost:PORT/ws and print events."""
import asyncio, json, sys, time, websockets
sys.path.insert(0, ".")
from voice_agent.utils import read_wav, chunk_bytes

async def main(port=8000, wav="assets/audio/turn1_greeting.wav"):
    pcm, rate = read_wav(wav)
    async with websockets.connect(f"ws://localhost:{port}/ws", max_size=None) as ws:
        async def send():
            for f in chunk_bytes(pcm, rate):
                await ws.send(f); await asyncio.sleep(0.1)
            while True:
                await ws.send(b"\x00" * 3200); await asyncio.sleep(0.1)
        t = asyncio.create_task(send()); audio = 0; t0 = time.time()
        try:
            while time.time() - t0 < 25:
                ev = json.loads(await asyncio.wait_for(ws.recv(), 10))
                if ev["type"] == "tts_chunk": audio += 1; continue
                if ev["type"] in ("stt_output", "tool_call", "agent_end"): print(" ", ev["type"], ev.get("transcript") or ev.get("name") or "")
                if ev["type"] == "agent_end": await asyncio.sleep(2)
        except asyncio.TimeoutError: pass
        t.cancel(); print(f"  tts_chunk frames received: {audio}")
asyncio.run(main(int(sys.argv[1])))
