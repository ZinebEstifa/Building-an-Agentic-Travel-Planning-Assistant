import asyncio
from langchain_mcp_adapters.client import MultiServerMCPClient

MCP_SERVERS = {
    "finance-mcp": {"url": "http://127.0.0.1:3333/mcp", "transport": "streamable_http"},
    "travel-search-mcp": {"url": "http://127.0.0.1:3334/mcp", "transport": "streamable_http"},
    "weather-mcp": {"url": "http://127.0.0.1:3335/mcp", "transport": "streamable_http"},
    "currency-mcp": {"url": "http://127.0.0.1:3336/mcp", "transport": "streamable_http"},
    "calculator-mcp": {"url": "http://127.0.0.1:3337/mcp", "transport": "streamable_http"},
}

async def load_tools():
    client = MultiServerMCPClient(MCP_SERVERS)
    return await client.get_tools()

if __name__ == "__main__":
    tools = asyncio.run(load_tools())
    print(f"{len(tools)} outils chargés :\n")
    for t in tools:
        print(f"- {t.name} : {t.description}")