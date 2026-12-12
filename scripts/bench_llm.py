"""Time-to-first-token for candidate LLMs on the same agent (text only)."""
import asyncio, time, sys
from langchain.messages import AIMessage, HumanMessage
from voice_agent.agent import build_agent

async def ttft(model: str, text: str) -> tuple[float, float, str]:
    agent = build_agent(model)
    t0 = time.time(); first = None; out = ""
    async for msg, _ in agent.astream({"messages": [HumanMessage(text)]}, {"configurable": {"thread_id": "x"}}, stream_mode="messages"):
        if isinstance(msg, AIMessage) and msg.text:
            first = first or time.time(); out += msg.text
    return round((first - t0) * 1000), round((time.time() - t0) * 1000), out

async def main():
    for m in sys.argv[1:]:
        for q in ["What cheeses do you have?", "I'd like a ham sandwich with cheddar."]:
            try:
                a, b, out = await ttft(m, q)
                print(f"{m:28s} first_token={a:5d}ms total={b:5d}ms  | {q[:28]:28s} -> {out[:60]}")
            except Exception as e:
                print(m, "ERR", str(e)[:120])
asyncio.run(main())
