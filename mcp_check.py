"""Start a local MCP subprocess, discover its tool, and verify its outputs."""
import asyncio
from pathlib import Path
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from lab import render


async def check():
    params = StdioServerParameters(
        command=sys.executable, args=["-B", str(Path(__file__).with_name("mcp_stock.py").resolve())]
    )
    async with stdio_client(params) as (reader, writer):
        async with ClientSession(reader, writer) as session:
            await session.initialize()
            tools = (await session.list_tools()).tools
            if [tool.name for tool in tools] != ["lookup_stock"]:
                raise RuntimeError("unexpected tool list")
            print("Discovered lookup_stock")
            for sku, expected in (("A-01", 18), ("B-02", 0), ("C-03", None)):
                result = await session.call_tool("lookup_stock", {"sku": sku})
                evidence = result.structuredContent
                status = "found" if expected is not None else "not_found"
                if result.isError or evidence != dict(sku=sku, status=status, quantity=expected, source="synthetic-v1"):
                    raise RuntimeError(f"unexpected evidence for {sku}: {evidence!r}")
                print(render(evidence))
            bad = await session.call_tool("lookup_stock", {"sku":"BAD"})
            if not bad.isError:
                raise RuntimeError("accepted invalid SKU")
            print("Rejected invalid SKU")


if __name__ == "__main__":
    asyncio.run(asyncio.wait_for(check(), timeout=30))
