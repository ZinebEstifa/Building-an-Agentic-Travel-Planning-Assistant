from mcp.server.fastmcp import FastMCP

mcp = FastMCP("weather-mcp", host="127.0.0.1", port=3335)

# Données simulées : météo typique par ville et par mois
WEATHER = {
    "barcelona": {
        "default": {"temp_c": 20, "condition": "ensoleillé", "rain_chance_pct": 20},
        "december": {"temp_c": 12, "condition": "frais et nuageux", "rain_chance_pct": 35},
        "july": {"temp_c": 28, "condition": "chaud et ensoleillé", "rain_chance_pct": 10},
        "october": {"temp_c": 19, "condition": "variable, averses possibles", "rain_chance_pct": 55},
    },
    "paris": {
        "default": {"temp_c": 14, "condition": "nuageux", "rain_chance_pct": 45},
        "december": {"temp_c": 5, "condition": "froid et pluvieux", "rain_chance_pct": 60},
    },
    "rabat": {
        "default": {"temp_c": 22, "condition": "doux et ensoleillé", "rain_chance_pct": 15},
    },
}

@mcp.tool()
def get_weather(destination: str, month: str = "default") -> dict:
    """Donne la météo typique d'une destination pour un mois donné (en anglais, ex: 'july').
    Utile pour décider entre activités en extérieur et en intérieur."""
    city = WEATHER.get(destination.strip().lower())
    if city is None:
        return {"destination": destination, "note": "Météo indisponible pour cette destination."}
    data = city.get(month.strip().lower(), city["default"])
    return {"destination": destination, "month": month, **data}

if __name__ == "__main__":
    mcp.run(transport="streamable-http")