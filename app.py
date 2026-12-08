import asyncio
import streamlit as st
from agent import run_travel_agent, plan_with_budget, critique_plan

st.set_page_config(page_title="Agentic Travel Planner (MCP)", page_icon="✈️")
st.title("✈️ Agentic Travel Planner (MCP)")
st.caption("Agent LangChain + outils MCP (recherche, budget, météo, devises, calculatrice)")

query = st.text_area(
    "Décrivez votre voyage",
    value="Plan a 5-day trip to Barcelona in December with an estimated budget in euros and suggested activities.",
    height=100,
)
use_budget = st.checkbox("Imposer un budget maximum")
max_budget = st.number_input("Budget max (USD)", min_value=100.0, value=800.0, step=50.0,
                             disabled=not use_budget)
use_critic = st.checkbox("Valider avec l'agent critique", value=True)


def show_trace(trace):
    """Exercice 1 : chaque appel d'outil et son résultat."""
    if not trace:
        st.caption("Aucun appel d'outil.")
    for step in trace:
        icon = "🔧" if step["kind"] == "call" else "📥"
        with st.expander(f'{icon} {step["tool"]} ({step["kind"]})'):
            if step["kind"] == "call":
                st.json(step["data"])
            else:
                st.write(step["data"])


def show_critique(request, plan):
    """Exercice 2 : verdict du critique."""
    c = critique_plan(request, plan)
    if c.valid:
        st.success("Plan validé par le critique ✅")
    else:
        st.warning("Le critique a détecté des problèmes")
        for issue in c.issues:
            st.write(f"- ❌ {issue}")
    if c.suggestions:
        st.caption("Suggestions : " + " | ".join(c.suggestions))


if st.button("Plan My Trip"):
    if not query.strip():
        st.warning("Veuillez décrire votre voyage.")
    else:
        with st.spinner("L'agent réfléchit et appelle les outils... (1 à 5 minutes en local)"):
            try:
                if use_budget:
                    history, ok = asyncio.run(plan_with_budget(query, max_budget))
                else:
                    plan, trace = asyncio.run(run_travel_agent(query))
                    history = [{"iteration": 1, "plan": plan, "total": None, "ok": True, "trace": trace}]
                    ok = True
                st.session_state["result"] = {"history": history, "ok": ok,
                                              "use_budget": use_budget, "max_budget": max_budget,
                                              "query": query}
                st.session_state.pop("critique_done", None)
            except Exception as e:
                st.session_state["result"] = None
                st.error(f"Erreur : {e}")

res = st.session_state.get("result")
if res:
    history = res["history"]
    for h in history:
        label = f'Itération {h["iteration"]}'
        if res["use_budget"]:
            tot = "total introuvable" if h["total"] is None else f'{h["total"]:.0f} USD'
            label += f' — {tot} {"✅" if h["ok"] else "❌"}'
        with st.expander(label, expanded=(len(history) == 1)):
            st.markdown(h["plan"])
            st.markdown("**Appels d'outils**")
            show_trace(h["trace"])

    if res["use_budget"] and not res["ok"]:
        st.error(f'Budget de {res["max_budget"]:.0f} USD non atteint après {len(history)} itérations.')

    final_plan = history[-1]["plan"]
    st.subheader("Travel Plan")
    st.markdown(final_plan)

    if use_critic:
        with st.spinner("Validation par le critique..."):
            show_critique(res["query"], final_plan)