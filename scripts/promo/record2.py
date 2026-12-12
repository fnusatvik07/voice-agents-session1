"""Record Agent Studio during a real demo call: screen frames + every message + all audio, with timestamps."""
import asyncio, base64, json, time, httpx, websockets
OUT = "/private/tmp/claude-502/-Users-datasense-Desktop-voice-agents/b6d7825f-cdcd-4390-952c-86d2982b37c6/scratchpad/promo/rec2"
HOOK = r"""
(() => {
  window.__rec = { t0: performance.now(), msgs: [], sent: [] };
  const Orig = window.WebSocket;
  window.WebSocket = function (...a) {
    const ws = new Orig(...a);
    ws.addEventListener('message', (m) => {
      const d = JSON.parse(m.data);
      const shown = Object.assign({}, d); if (shown.audio) shown.audio = '<' + Math.round(shown.audio.length * 3 / 4) + ' bytes of voice>';
      window.__rec.msgs.push({ t: performance.now(), type: d.type, audio: d.type === 'tts_chunk' ? d.audio : undefined,
        text: d.transcript || d.text || d.name || '', json: JSON.stringify(shown) });
    });
    const send = ws.send.bind(ws);
    ws.send = (x) => { if (x instanceof ArrayBuffer) window.__rec.sent.push({ t: performance.now(), b: btoa(String.fromCharCode(...new Uint8Array(x))) }); send(x); };
    return ws;
  };
  window.WebSocket.OPEN = 1;
})();
"""
async def go():
    url = [t for t in httpx.get("http://localhost:9333/json").json() if t["type"] == "page"][0]["webSocketDebuggerUrl"]
    async with websockets.connect(url, max_size=None) as cdp:
        n = 0; frames = []; pending = {}
        async def reader():
            async for raw in cdp:
                m = json.loads(raw)
                if m.get("method") == "Page.screencastFrame":
                    p = m["params"]; frames.append((time.time(), p["data"]))
                    await cdp.send(json.dumps({"id": 900000 + len(frames), "method": "Page.screencastFrameAck", "params": {"sessionId": p["sessionId"]}}))
                elif "id" in m and m["id"] in pending:
                    pending.pop(m["id"]).set_result(m.get("result"))
        rt = asyncio.create_task(reader())
        async def call(method, **params):
            nonlocal n; n += 1; f = asyncio.get_running_loop().create_future(); pending[n] = f
            await cdp.send(json.dumps({"id": n, "method": method, "params": params})); return await f
        await call("Page.enable")
        await call("Emulation.setDeviceMetricsOverride", width=1600, height=1000, deviceScaleFactor=1.2, mobile=False)
        await call("Page.addScriptToEvaluateOnNewDocument", source=HOOK)
        await call("Page.navigate", url="http://localhost:8010/"); await asyncio.sleep(3)
        boxes = (await call("Runtime.evaluate", returnByValue=True, expression="""
          Object.fromEntries(['now','node-browser','node-listen','node-think','node-speak','node-speaker','chat','tools','cost','timings']
            .map(id => { const r = document.getElementById(id).getBoundingClientRect(); return [id, [r.x, r.y, r.width, r.height]]; }))"""))["result"]["value"]
        await call("Page.startScreencast", format="jpeg", quality=88, everyNthFrame=1)
        await asyncio.sleep(2)
        t_click = time.time()
        page_click = (await call("Runtime.evaluate", returnByValue=True, expression="document.getElementById('demo').click(); performance.now() - window.__rec.t0"))["result"]["value"]
        await asyncio.sleep(34)
        await call("Page.stopScreencast")
        rec = (await call("Runtime.evaluate", returnByValue=True, expression="({t0: window.__rec.t0, msgs: window.__rec.msgs, sent: window.__rec.sent, now: performance.now()})"))["result"]["value"]
        t_end = time.time(); rt.cancel()
    # page clock -> wall clock: page time "now" happened at t_end (approximately)
    offset = t_end - rec["now"] / 1000
    for i, (t, data) in enumerate(frames):
        open(f"{OUT}/frames/f{i:05d}.jpg", "wb").write(base64.b64decode(data))
    json.dump({"frames": [t for t, _ in frames], "boxes": boxes, "dpr": 1.2, "t_click": t_click,
               "msgs": [{**m, "t": offset + m["t"] / 1000} for m in rec["msgs"]],
               "sent": [{**s, "t": offset + s["t"] / 1000} for s in rec["sent"]]}, open(f"{OUT}/rec.json", "w"))
    print("frames", len(frames), "msgs", len(rec["msgs"]), "sent", len(rec["sent"]))
asyncio.run(go())
