import asyncio
from agent import build_agent

async def main():
    agent = await build_agent()
    q = "Plan a 5-day trip to Barcelona in December with an estimated budget in euros and suggested activities."
    result = await agent.ainvoke({"messages": [("user", q)]})
    for m in result["messages"]:
        kind = type(m).__name__
        if kind == "AIMessage" and m.tool_calls:
            for tc in m.tool_calls:
                print(f"[APPEL OUTIL] {tc['name']} {tc['args']}")
        elif kind == "ToolMessage":
            print(f"[OBSERVATION] {m.name} -> {str(m.content)[:150]}")
        elif kind == "AIMessage":
            print(f"\n[RÉPONSE FINALE]\n{m.content}")

asyncio.run(main())