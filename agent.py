import asyncio
import re
from pydantic import BaseModel, Field
from langchain_ollama import ChatOllama
from langgraph.prebuilt import create_react_agent
from langchain_mcp_adapters.client import MultiServerMCPClient
from mcp_tools import MCP_SERVERS

# Modèle local (nom exact de `ollama list`). Alternative : "gemma4:e4b"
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
- Ajoute à la toute fin une ligne exacte : TOTAL: <montant> USD
Réponds dans la langue de l'utilisateur."""


def get_llm():
    return ChatOllama(model=MODEL_NAME, temperature=0)


async def build_agent():
    client = MultiServerMCPClient(MCP_SERVERS)
    tools = await client.get_tools()
    return create_react_agent(get_llm(), tools, prompt=SYSTEM_PROMPT)


# ---------- Exercice 1 : trace des appels d'outils ----------
def extract_trace(messages):
    trace = []
    for m in messages:
        if m.type == "ai" and getattr(m, "tool_calls", None):
            for tc in m.tool_calls:
                trace.append({"kind": "call", "tool": tc["name"], "data": tc["args"]})
        elif m.type == "tool":
            trace.append({"kind": "result", "tool": m.name, "data": m.content})
    return trace


async def run_travel_agent(user_request: str):
    """Retourne (plan, trace des appels d'outils)."""
    agent = await build_agent()
    result = await agent.ainvoke({"messages": [("user", user_request)]})
    return result["messages"][-1].content, extract_trace(result["messages"])


# ---------- Exercice 2 : agent critique ----------
class Critique(BaseModel):
    valid: bool = Field(description="True si le plan est cohérent et réaliste")
    issues: list[str] = Field(default_factory=list, description="Problèmes concrets détectés")
    suggestions: list[str] = Field(default_factory=list)


CRITIC_PROMPT = """Tu es un critique de plans de voyage. Vérifie :
1. Cohérence : le nombre de jours correspond à la demande.
2. Réalisme : pas de trajets ou d'horaires impossibles.
3. Météo : activités adaptées aux conditions annoncées.
4. Budget : montants cohérents et totaux justes.
Réponds valid=false si tu trouves au moins un problème sérieux.

Demande : {request}

Plan :
{plan}"""


def critique_plan(request: str, plan: str) -> Critique:
    try:
        critic = get_llm().with_structured_output(Critique)
        return critic.invoke(CRITIC_PROMPT.format(request=request, plan=plan))
    except Exception as e:  # petit modèle local : la sortie structurée peut échouer
        return Critique(
            valid=False,
            issues=[f"Le critique n'a pas pu produire de verdict structuré ({type(e).__name__})."],
            suggestions=["Réessayez ou utilisez un modèle plus grand (ex. gemma4:e4b)."],
        )


# ---------- Exercice 3 : contrainte de budget + re-planification ----------
def _to_float(text: str):
    s = text.replace("\u202f", "").replace("\xa0", "").replace(" ", "")
    if "," in s and "." not in s:
        s = s.replace(",", ".")
    else:
        s = s.replace(",", "")
    try:
        return float(s)
    except ValueError:
        return None


def extract_total_usd(plan: str):
    """Cherche la ligne 'TOTAL: 1234 USD'. Sinon, demande au LLM."""
    matches = re.findall(r"TOTAL\s*[:=]\s*\**\s*([\d][\d\s.,\u202f\xa0]*)", plan, flags=re.I)
    for raw in reversed(matches):
        val = _to_float(raw.strip().rstrip(".,"))
        if val is not None:
            return val

    class PlanCost(BaseModel):
        total_usd: float

    try:
        extractor = get_llm().with_structured_output(PlanCost)
        return extractor.invoke(f"Extrais le coût total en USD de ce plan :\n{plan}").total_usd
    except Exception:
        return None


async def plan_with_budget(request: str, max_budget: float, max_iter: int = 3):
    agent = await build_agent()
    messages = [("user", f"{request}\nBudget maximum : {max_budget:.0f} USD. "
                         "Termine par la ligne 'TOTAL: <montant> USD'.")]
    history = []

    for i in range(max_iter):
        result = await agent.ainvoke({"messages": messages})
        plan = result["messages"][-1].content
        total = extract_total_usd(plan)
        ok = total is not None and total <= max_budget

        history.append({
            "iteration": i + 1,
            "plan": plan,
            "total": total,
            "ok": ok,
            "trace": extract_trace(result["messages"]),
        })
        if ok:
            return history, True

        if total is None:
            feedback = ("Je n'ai pas trouvé le total. Termine par la ligne exacte "
                        "'TOTAL: <montant> USD'.")
        else:
            feedback = (f"Ce plan coûte {total:.0f} USD, au-dessus du budget de "
                        f"{max_budget:.0f} USD. Propose un plan moins cher (hébergement, "
                        "repas, activités), recalcule avec la calculatrice et termine par "
                        "'TOTAL: <montant> USD'.")
        messages = result["messages"] + [("user", feedback)]

    return history, False