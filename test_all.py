import asyncio
from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client

SERVERS = {
    "finance-mcp": 3333,
    "travel-search-mcp": 3334,
    "weather-mcp": 3335,
    "currency-mcp": 3336,
    "calculator-mcp": 3337,
}

async def check(name, port):
    async with streamablehttp_client(f"http://127.0.0.1:{port}/mcp") as (r, w, _):
        async with ClientSession(r, w) as session:
            await session.initialize()
            tools = await session.list_tools()
            print(f"{name:20} port {port} -> {[t.name for t in tools.tools]}")

async def main():
    for name, port in SERVERS.items():
        try:
            await check(name, port)
        except Exception as e:
            print(f"{name:20} port {port} -> ERREUR : {e}")

asyncio.run(main())