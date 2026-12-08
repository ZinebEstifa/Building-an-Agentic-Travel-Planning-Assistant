from mcp.server.fastmcp import FastMCP

# Le nom du serveur (finance-mcp, comme dans le tableau du lab)
mcp = FastMCP("finance-mcp", host="127.0.0.1", port=3333)

# Coût journalier approximatif (USD) par destination : données simulées
DAILY_COST_USD = {
    "barcelona": 150,
    "paris": 180,
    "rabat": 80,
    "marrakech": 85,
    "istanbul": 90,
    "tokyo": 170,
    "new york": 250,
}
DEFAULT_DAILY_COST = 120

@mcp.tool()
def estimate_budget(destination: str, days: int) -> dict:
    """Estime le budget total d'un voyage en USD pour une destination et un nombre de jours."""
    daily = DAILY_COST_USD.get(destination.strip().lower(), DEFAULT_DAILY_COST)
    return {
        "destination": destination,
        "days": days,
        "daily_cost_usd": daily,
        "total_usd": daily * days,
    }

if __name__ == "__main__":
    mcp.run(transport="streamable-http")