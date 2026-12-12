"""Lab 02. Expose the same synthetic lookup over stdio."""
from typing import Annotated, Literal
from mcp.server.fastmcp import FastMCP
from pydantic import Field, BaseModel
from lab import lookup_stock, SKU

server = FastMCP("Benny Stock Lab")


class Evidence(BaseModel):
    sku: str
    status: Literal["found", "not_found"]
    quantity: int | None
    source: str


@server.tool(name="lookup_stock", structured_output=True)
def stock(sku: Annotated[str, Field(pattern="^" + SKU + "$")]) -> Evidence:
    """Look up one synthetic SKU such as A-01. Missing is not zero."""
    return Evidence(**lookup_stock(sku))


if __name__ == "__main__":
    server.run(transport="stdio")
