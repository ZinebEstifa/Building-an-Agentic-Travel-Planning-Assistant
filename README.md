# ✈️ Agentic Travel Planning Assistant

Assistant de planification de voyage **agentique**, construit avec **LangChain / LangGraph**, des outils exposés via le **Model Context Protocol (MCP)**, un **LLM local (Ollama)** et une interface **Streamlit**.

Ce dépôt est la réalisation du lab *« Building an Agentic Travel Planning Assistant using LangChain and External Tools via MCP »*.

> **Exemple de requête :** « Plan a 5-day trip to Barcelona in December with an estimated budget in euros and suggested activities. »
> L'agent comprend la demande, choisit seul les outils utiles (recherche, météo, budget, devise, calculatrice), puis rédige un plan jour par jour.

---

## Sommaire

1. [Concepts clés](#1-concepts-clés)
2. [Architecture](#2-architecture)
3. [Structure du projet](#3-structure-du-projet)
4. [Prérequis et installation](#4-prérequis-et-installation)
5. [Étape 1 : Environnement](#5-étape-1--environnement)
6. [Étape 2 : Serveurs MCP](#6-étape-2--serveurs-mcp)
7. [Étape 3 : Connecter LangChain à MCP](#7-étape-3--connecter-langchain-à-mcp)
8. [Étape 4 : Créer l'agent](#8-étape-4--créer-lagent)
9. [Étape 5 : Exécuter l'agent](#9-étape-5--exécuter-lagent)
10. [Étape 6 : Interface Streamlit](#10-étape-6--interface-streamlit)
11. [Exercices](#11-exercices)
12. [Questions de discussion](#12-questions-de-discussion)
13. [Lancer le projet](#13-lancer-le-projet)
14. [Dépannage](#14-dépannage)
15. [Différences avec l'énoncé du lab](#15-différences-avec-lénoncé-du-lab)
16. [Extensions possibles](#16-extensions-possibles)

---

## 1. Concepts clés

| Concept | Explication |
|---|---|
| **Agent IA** | Un LLM qui ne se contente pas de répondre : il raisonne, choisit des outils, observe leurs résultats et recommence jusqu'à avoir une réponse complète (boucle **ReAct** : *Reason → Act → Observe*). |
| **Outil (tool)** | Une fonction que l'agent peut appeler (ex. : `get_weather`, `estimate_budget`). |
| **MCP** (*Model Context Protocol*) | Un protocole standard qui permet à un agent de **découvrir** des outils à l'exécution et de les **appeler** de façon uniforme, sans dépendre de leur implémentation. |
| **Serveur MCP** | Un petit service indépendant qui expose un ou plusieurs outils. Ici : 5 serveurs, un par outil du lab. |
| **Agent coordinateur** | L'agent LangChain qui comprend la demande, sélectionne les outils et assemble le plan final. |

---

## 2. Architecture

```mermaid
flowchart TD
    GUI["Streamlit GUI"] --> AGENT["LangChain Coordinator Agent"]
    AGENT -- "Reasoning" --> LLM["LLM (Ollama)"]
    LLM -- "Décide quels outils appeler" --> AGENT
    AGENT -- "Invoke Tools" --> MCP["Serveurs MCP"]
    MCP -- "Observations" --> AGENT
    MCP --- S1["travel-search-mcp :3334"]
    MCP --- S2["finance-mcp :3333"]
    MCP --- S3["weather-mcp :3335"]
    MCP --- S4["currency-mcp :3336"]
    MCP --- S5["calculator-mcp :3337"]
```

Flux d'une requête :

1. L'utilisateur décrit son voyage dans l'interface Streamlit.
2. L'agent envoie la demande au LLM, qui décide quel outil appeler.
3. L'agent appelle l'outil MCP correspondant et renvoie le résultat (l'*observation*) au LLM.
4. Le LLM répète le cycle jusqu'à avoir assez d'informations, puis rédige le plan final.

---

## 3. Structure du projet

```
travel-agent/
├── servers/                    # Un serveur MCP par outil
│   ├── budget_server.py        #   finance-mcp        (port 3333)
│   ├── search_server.py        #   travel-search-mcp  (port 3334)
│   ├── weather_server.py       #   weather-mcp        (port 3335)
│   ├── currency_server.py      #   currency-mcp       (port 3336)
│   └── calculator_server.py    #   calculator-mcp     (port 3337)
├── run_servers.py              # Lance les 5 serveurs d'un coup
├── mcp_tools.py                # Configuration des serveurs + chargement des outils
├── agent.py                    # Agent LangChain, critique, boucle de budget
├── app.py                      # Interface Streamlit
├── agent_debug.py              # Affiche pas à pas le raisonnement de l'agent
├── test_budget.py              # Teste un serveur MCP seul
├── test_all.py                 # Vérifie que les 5 serveurs répondent
├── test_llm.py                 # Vérifie que le LLM supporte les outils
└── README.md
```

---

## 4. Prérequis et installation

- **Python 3.10+**
- **[Ollama](https://ollama.com)** installé, avec un modèle qui supporte les outils (*tool calling*)
- Notions de Python, de LLM et de LangChain

Téléchargez un modèle et vérifiez ses capacités :

```bash
ollama pull qwen3.5:2b        # ou un autre modèle compatible (ex. gemma4:e4b)
ollama list                   # noter le nom exact du modèle
ollama show <nom-du-modele>   # la section Capabilities doit contenir "tools"
```

> ⚠️ Un modèle d'**embeddings** (ex. `qwen3-embedding`) ne convient pas : il ne génère pas de texte.

---

## 5. Étape 1 : Environnement

```bash
git clone <url-du-depot>
cd travel-agent

python -m venv venv
# Windows (PowerShell)
venv\Scripts\Activate.ps1
# Linux / macOS
source venv/bin/activate

pip install langchain langchain-ollama langgraph langchain-mcp-adapters "mcp[cli]" streamlit
```

Aucune clé API n'est nécessaire : le LLM tourne en local avec Ollama.

---

## 6. Étape 2 : Serveurs MCP

Chaque outil du lab est un **serveur MCP indépendant**, écrit avec `FastMCP` (SDK officiel `mcp`). Les données sont **simulées** (pas d'API externe), ce qui rend le lab reproductible hors ligne.

| Outil | Serveur MCP | Port | Fonction exposée | Rôle |
|---|---|---|---|---|
| Destination Search | `travel-search-mcp` | 3334 | `search_destination(destination)` | Attractions et activités, marquées *indoor* / *outdoor* |
| Budget Calculator | `finance-mcp` | 3333 | `estimate_budget(destination, days)` | Coût total estimé en USD |
| Weather Tool | `weather-mcp` | 3335 | `get_weather(destination, month)` | Météo typique pour adapter les activités |
| Currency Converter | `currency-mcp` | 3336 | `convert_currency(amount, from_currency, to_currency)` | Conversion de devises (USD, EUR, MAD, GBP, JPY) |
| Calculator Tool | `calculator-mcp` | 3337 | `add`, `subtract`, `multiply`, `divide` | Calculs explicites pendant le raisonnement |

Exemple, le serveur de budget (`servers/budget_server.py`) :

```python
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("finance-mcp", host="127.0.0.1", port=3333)

@mcp.tool()
def estimate_budget(destination: str, days: int) -> dict:
    """Estime le budget total d'un voyage en USD pour une destination et un nombre de jours."""
    daily = DAILY_COST_USD.get(destination.strip().lower(), DEFAULT_DAILY_COST)
    return {"destination": destination, "days": days,
            "daily_cost_usd": daily, "total_usd": daily * days}

if __name__ == "__main__":
    mcp.run(transport="streamable-http")
```

> 💡 La **docstring** de chaque fonction est essentielle : c'est elle que le LLM lit pour savoir *quand* et *comment* utiliser l'outil.

**Lancer tous les serveurs :**

```bash
python run_servers.py
```

**Vérifier qu'ils répondent** (dans un second terminal) :

```bash
python test_all.py        # teste les 5 serveurs
python test_budget.py     # teste uniquement le serveur de budget
```

---

## 7. Étape 3 : Connecter LangChain à MCP

Le fichier `mcp_tools.py` déclare où se trouvent les serveurs et charge leurs outils **dynamiquement** :

```python
from langchain_mcp_adapters.client import MultiServerMCPClient

MCP_SERVERS = {
    "finance-mcp":       {"url": "http://127.0.0.1:3333/mcp", "transport": "streamable_http"},
    "travel-search-mcp": {"url": "http://127.0.0.1:3334/mcp", "transport": "streamable_http"},
    "weather-mcp":       {"url": "http://127.0.0.1:3335/mcp", "transport": "streamable_http"},
    "currency-mcp":      {"url": "http://127.0.0.1:3336/mcp", "transport": "streamable_http"},
    "calculator-mcp":    {"url": "http://127.0.0.1:3337/mcp", "transport": "streamable_http"},
}

async def load_tools():
    client = MultiServerMCPClient(MCP_SERVERS)
    return await client.get_tools()
```

Tester la découverte des outils (serveurs lancés) :

```bash
python mcp_tools.py
```

Le script affiche la liste des outils découverts avec leur description : l'agent n'a **aucun outil codé en dur**.

---

## 8. Étape 4 : Créer l'agent

Dans `agent.py`, l'agent est un agent **ReAct** de LangGraph, branché sur un LLM Ollama et sur les outils MCP :

```python
from langchain_ollama import ChatOllama
from langgraph.prebuilt import create_react_agent

MODEL_NAME = "qwen3.5:2b"   # nom exact affiché par `ollama list`

async def build_agent():
    client = MultiServerMCPClient(MCP_SERVERS)
    tools = await client.get_tools()
    llm = ChatOllama(model=MODEL_NAME, temperature=0)
    return create_react_agent(llm, tools, prompt=SYSTEM_PROMPT)
```

Le **prompt système** fixe le comportement attendu : rechercher les attractions, consulter la météo pour adapter les activités, estimer le budget avec l'outil (sans l'inventer), convertir les devises si besoin, utiliser la calculatrice pour tout calcul, et terminer par un plan jour par jour avec le budget total.

Avant de lancer l'agent, vérifiez que votre modèle gère bien les outils :

```bash
python test_llm.py
```

---

## 9. Étape 5 : Exécuter l'agent

En ligne de commande :

```bash
python agent.py
```

Pour **voir le raisonnement** de l'agent (appels d'outils et observations) :

```bash
python agent_debug.py
```

Exemple de sortie :

```
[APPEL OUTIL] search_destination {'destination': 'Barcelona'}
[OBSERVATION] search_destination -> {...}
[APPEL OUTIL] get_weather {'destination': 'Barcelona', 'month': 'december'}
[APPEL OUTIL] estimate_budget {'destination': 'Barcelona', 'days': 5}
[APPEL OUTIL] convert_currency {'amount': 750, 'from_currency': 'USD', 'to_currency': 'EUR'}

[RÉPONSE FINALE]
Jour 1 : ...
```

C'est ici que l'**autonomie** apparaît : aucune ligne de code ne dit « appelle la météo ». Le LLM décide seul quels outils utiliser, dans quel ordre, et quand s'arrêter.

---

## 10. Étape 6 : Interface Streamlit

`app.py` fournit une interface web : champ de description du voyage, bouton **Plan My Trip**, affichage du plan.

```bash
streamlit run app.py
```

L'application s'ouvre sur `http://localhost:8501`.

> ⏱️ Avec un modèle local, comptez de 1 à 5 minutes par plan selon votre machine.

---

## 11. Exercices

### Exercice 1 : Afficher chaque appel d'outil dans l'interface

**Idée :** l'agent renvoie la liste complète des messages. Les appels d'outils se trouvent dans les `AIMessage.tool_calls` et leurs résultats dans les `ToolMessage`.

- `extract_trace(messages)` (dans `agent.py`) transforme ces messages en une liste d'étapes (appel / résultat).
- `show_trace(trace)` (dans `app.py`) affiche chaque étape dans un `st.expander` (🔧 appel, 📥 résultat).

### Exercice 2 : Ajouter un agent critique

**Idée :** un second appel LLM, **sans outils** et avec un autre prompt, relit le plan et renvoie un verdict structuré (`Critique` : `valid`, `issues`, `suggestions`).

Il vérifie : la cohérence du nombre de jours, le réalisme du programme, l'adéquation à la météo et la justesse du budget. Le verdict s'affiche en ✅ (`st.success`) ou en ⚠️ (`st.warning`) avec la liste des problèmes.

> Avec un petit modèle, la sortie structurée peut échouer : le code l'intercepte et affiche un message au lieu de planter.

### Exercice 3 : Contrainte de budget et re-planification automatique

**Idée :** une boucle **planifier → mesurer → comparer → corriger**.

```
Plan → extraction du TOTAL → ≤ budget ?  ── oui ──▶ terminé ✅
                                │
                               non
                                ▼
         feedback « trop cher, propose moins cher » ──▶ nouveau plan (max 3 itérations)
```

- Le coût est lu depuis la ligne `TOTAL: <montant> USD` imposée au LLM (expression régulière), avec le LLM en secours.
- `max_iter=3` évite toute boucle infinie.
- Dans l'interface : cochez « Imposer un budget maximum », choisissez le montant et observez chaque itération (coût, plan, ✅/❌).

**Pour tester :** à Barcelone, le serveur estime 150 USD/jour, soit 750 USD pour 5 jours. Avec un budget de 400 USD, le premier plan doit être refusé puis corrigé.

---

## 12. Questions de discussion

**Pourquoi MCP est-il préférable aux appels d'outils codés en dur ?**
Découverte dynamique des outils, découplage entre l'agent et les services (un serveur peut changer sans toucher à l'agent), interface uniforme, réutilisation par plusieurs agents, ajout d'un outil par simple configuration. Contrepartie : une couche réseau à superviser et à sécuriser.

**Où l'autonomie émerge-t-elle dans ce système ?**
Dans le LLM qui pilote la boucle ReAct : il choisit *quels* outils appeler, dans *quel ordre*, s'adapte aux observations (ex. pluie → activités en intérieur) et décide *quand s'arrêter*. Le code ne fournit que le cadre : outils disponibles, prompt, limite d'itérations.

**Quelles sont les implications de sécurité des agents utilisant des outils ?**

| Risque | Parade |
|---|---|
| Injection de prompt via les résultats d'outils | Traiter les sorties comme des données non fiables |
| Outils trop puissants ou actions irréversibles | Moindre privilège, validation humaine |
| Fuite de données ou de clés API | Variables d'environnement, minimisation des données |
| Serveurs MCP non fiables | Serveurs de confiance, authentification, liste blanche |
| Arguments invalides (`days=-5`) | Validation côté serveur (types, bornes) |
| Boucles et coûts excessifs | Limite d'itérations, timeouts, quotas |

---

## 13. Lancer le projet

Dans **deux terminaux**, avec le `venv` activé :

```bash
# Terminal 1 : serveurs MCP
python run_servers.py

# Terminal 2 : interface
streamlit run app.py
```

Assurez-vous qu'Ollama tourne en arrière-plan.

---

## 14. Dépannage

| Problème | Cause probable | Solution |
|---|---|---|
| `Missing credentials ... OPENAI_API_KEY` | Le code utilise `ChatOpenAI` au lieu de `ChatOllama` | Utiliser `ChatOllama` (voir `agent.py`) |
| `model not found` | Nom de modèle incorrect | Copier le nom exact depuis `ollama list` |
| `does not support tools` | Modèle sans *tool calling* | Choisir un modèle avec la capability `tools` |
| `Connection refused` (ports 3333-3337) | Serveurs MCP non lancés | `python run_servers.py` |
| `Connection refused` (port 11434) | Ollama non démarré | Lancer l'application Ollama ou `ollama serve` |
| L'agent n'appelle pas la météo / la devise | Modèle trop petit ou prompt trop vague | Renforcer le prompt, ou utiliser un modèle plus grand |
| Total introuvable (exercice 3) | Le LLM n'a pas écrit la ligne `TOTAL:` | La boucle redemande le format ; essayer un modèle plus grand |
| Réponse très lente | Modèle local sur CPU | Modèle plus léger, ou réduire `max_iter` |

---

## 15. Différences avec l'énoncé du lab

L'énoncé utilise des imports qui ne correspondent plus aux bibliothèques actuelles. Voici les équivalents utilisés ici :

| Énoncé | Ce dépôt |
|---|---|
| `from mcp.server.fastapi import MCPServer` | `from mcp.server.fastmcp import FastMCP` |
| `langchain_community.tools.mcp.MCPToolkit` | `langchain_mcp_adapters.client.MultiServerMCPClient` |
| `langchain.agents.create_react_agent` | `langgraph.prebuilt.create_react_agent` |
| `ChatOpenAI(model="gpt-4o-mini")` | `ChatOllama(model="qwen3.5:2b")` (LLM local) |
| Un seul serveur d'exemple | Les 5 serveurs MCP obligatoires du tableau 1 |

---

## 16. Extensions possibles

- **Mémoire** : conserver l'historique et les préférences de l'utilisateur entre deux requêtes.
- **Docker** : conteneuriser chaque serveur MCP (`docker compose`).
- **Architecture planificateur → exécuteur → critique** : séparer les rôles en agents distincts.
- **Vraies APIs** : remplacer les données simulées par des services réels (météo, taux de change).

---

## Technologies

Python · LangChain · LangGraph · MCP Python SDK (`FastMCP`) · `langchain-mcp-adapters` · Ollama · Streamlit
