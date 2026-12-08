from langchain_ollama import ChatOllama
from langchain_core.tools import tool

@tool
def add(a: int, b: int) -> int:
    """Additionne deux entiers."""
    return a + b

for name in ["qwen3.5:2b"]:
    print("=====", name)
    try:
        llm = ChatOllama(model=name)
        print("Chat :", llm.invoke("Dis bonjour en une phrase.").content)
        r = llm.bind_tools([add]).invoke("Combien font 17 + 25 ? Utilise l'outil add.")
        print("Tool calls :", r.tool_calls)
    except Exception as e:
        print("ERREUR :", e)