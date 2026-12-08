import asyncio
from langchain_ollama import ChatOllama
from langgraph.prebuilt import create_react_agent
from langchain_mcp_adapters.client import MultiServerMCPClient
from mcp_tools import MCP_SERVERS

MODEL_NAME = "qwen3.5:2b"

SYSTEM_PROMPT = """Tu es un assistant de planification de voyage.
Tu disposes d'outils : recherche de destination, estimation de budget,
météo, conversion de devises et calculatrice.

Règles :
- Pour toute demande de voyage, commence par rechercher les attractions de la destination.
- Consulte la météo pour adapter les activités (extérieur vs intérieur).
- Estime le budget avec l'outil prévu, ne l'invente pas.
- Si l'utilisateur veut une autre devise, utilise l'outil de conversion.
- Pour tout calcul (totaux, moyennes, différences), utilise la calculatrice.
- Termine par un plan jour par jour clair, avec le budget total.
Réponds dans la langue de l'utilisateur."""


async def build_agent():
    client = MultiServerMCPClient(MCP_SERVERS)
    tools = await client.get_tools()
    llm = ChatOllama(model=MODEL_NAME, temperature=0)
    return create_react_agent(llm, tools, prompt=SYSTEM_PROMPT)


async def run_travel_agent(user_request: str) -> str:
    agent = await build_agent()
    result = await agent.ainvoke({"messages": [("user", user_request)]})
    return result["messages"][-1].content


if __name__ == "__main__":
    question = "Plan a 5-day trip to Barcelona in December with an estimated budget in euros and suggested activities."
    print(asyncio.run(run_travel_agent(question)))