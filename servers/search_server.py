from mcp.server.fastmcp import FastMCP

mcp = FastMCP("travel-search-mcp", host="127.0.0.1", port=3334)

# Données simulées
ATTRACTIONS = {
    "barcelona": [
        {"name": "Sagrada Família", "type": "indoor", "category": "monument"},
        {"name": "Park Güell", "type": "outdoor", "category": "parc"},
        {"name": "Casa Batlló", "type": "indoor", "category": "architecture"},
        {"name": "La Rambla et marché de la Boqueria", "type": "outdoor", "category": "balade"},
        {"name": "Quartier gothique", "type": "outdoor", "category": "balade"},
        {"name": "Plage de la Barceloneta", "type": "outdoor", "category": "plage"},
        {"name": "Musée Picasso", "type": "indoor", "category": "musée"},
        {"name": "Camp Nou (visite)", "type": "indoor", "category": "sport"},
    ],
    "paris": [
        {"name": "Tour Eiffel", "type": "outdoor", "category": "monument"},
        {"name": "Musée du Louvre", "type": "indoor", "category": "musée"},
        {"name": "Montmartre", "type": "outdoor", "category": "balade"},
        {"name": "Musée d'Orsay", "type": "indoor", "category": "musée"},
    ],
    "rabat": [
        {"name": "Kasbah des Oudayas", "type": "outdoor", "category": "monument"},
        {"name": "Tour Hassan et mausolée Mohammed V", "type": "outdoor", "category": "monument"},
        {"name": "Médina de Rabat", "type": "outdoor", "category": "balade"},
        {"name": "Chellah", "type": "outdoor", "category": "site historique"},
        {"name": "Musée Mohammed VI d'art moderne", "type": "indoor", "category": "musée"},
    ],
}

@mcp.tool()
def search_destination(destination: str) -> dict:
    """Retourne les attractions et activités touristiques d'une destination.
    Chaque activité est marquée 'indoor' (à l'intérieur) ou 'outdoor' (en extérieur)."""
    items = ATTRACTIONS.get(destination.strip().lower())
    if items is None:
        return {"destination": destination, "attractions": [],
                "note": "Destination inconnue dans la base."}
    return {"destination": destination, "attractions": items}

if __name__ == "__main__":
    mcp.run(transport="streamable-http")