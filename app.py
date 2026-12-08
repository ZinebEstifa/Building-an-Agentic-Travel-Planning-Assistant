import asyncio
import streamlit as st
from agent import run_travel_agent

st.set_page_config(page_title="Agentic Travel Planner (MCP)", page_icon="✈️")
st.title("✈️ Agentic Travel Planner (MCP)")
st.caption("Agent LangChain + outils MCP (recherche, budget, météo, devises, calculatrice)")

query = st.text_area(
    "Décrivez votre voyage",
    value="Plan a 5-day trip to Barcelona in December with an estimated budget in euros and suggested activities.",
    height=100,
)

if st.button("Plan My Trip"):
    if not query.strip():
        st.warning("Veuillez décrire votre voyage.")
    else:
        with st.spinner("L'agent réfléchit et appelle les outils... (1 à 5 minutes en local)"):
            try:
                st.session_state["output"] = asyncio.run(run_travel_agent(query))
            except Exception as e:
                st.session_state["output"] = None
                st.error(f"Erreur : {e}")

if st.session_state.get("output"):
    st.subheader("Travel Plan")
    st.markdown(st.session_state["output"])