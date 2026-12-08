from mcp.server.fastmcp import FastMCP

mcp = FastMCP("calculator-mcp", host="127.0.0.1", port=3337)

@mcp.tool()
def add(a: float, b: float) -> float:
    """Additionne deux nombres."""
    return a + b

@mcp.tool()
def subtract(a: float, b: float) -> float:
    """Soustrait b de a."""
    return a - b

@mcp.tool()
def multiply(a: float, b: float) -> float:
    """Multiplie deux nombres."""
    return a * b

@mcp.tool()
def divide(a: float, b: float) -> float:
    """Divise a par b."""
    if b == 0:
        raise ValueError("Division par zéro impossible.")
    return a / b

if __name__ == "__main__":
    mcp.run(transport="streamable-http")