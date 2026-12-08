import asyncio
from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client

async def main():
    async with streamablehttp_client("http://127.0.0.1:3333/mcp") as (read, write, _):
        async with ClientSession(read, write) as session:
            await session.initialize()

            tools = await session.list_tools()
            print("Outils découverts :", [t.name for t in tools.tools])

            result = await session.call_tool(
                "estimate_budget", {"destination": "Barcelona", "days": 5}
            )
            print("Résultat :", result.content[0].text)

asyncio.run(main())