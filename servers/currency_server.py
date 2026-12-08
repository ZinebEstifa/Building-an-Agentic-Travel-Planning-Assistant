from mcp.server.fastmcp import FastMCP

mcp = FastMCP("currency-mcp", host="127.0.0.1", port=3336)

# Taux simulés, exprimés pour 1 USD
RATES_PER_USD = {"USD": 1.0, "EUR": 0.92, "MAD": 10.0, "GBP": 0.79, "JPY": 150.0}

@mcp.tool()
def convert_currency(amount: float, from_currency: str, to_currency: str) -> dict:
    """Convertit un montant d'une devise vers une autre (codes ISO : USD, EUR, MAD, GBP, JPY)."""
    src, dst = from_currency.upper(), to_currency.upper()
    if src not in RATES_PER_USD or dst not in RATES_PER_USD:
        return {"error": f"Devise non supportée. Disponibles : {list(RATES_PER_USD)}"}
    converted = amount / RATES_PER_USD[src] * RATES_PER_USD[dst]
    return {"amount": amount, "from": src, "to": dst, "converted": round(converted, 2)}

if __name__ == "__main__":
    mcp.run(transport="streamable-http")