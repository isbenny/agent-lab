"""A tiny tool-calling host with synthetic stock. No model or network required."""
import json
import re
import sys

STOCK = {"A-01": 18, "B-02": 0}
SKU = r"[A-Z]-[0-9]{2}"
TOOL = {
    "name": "lookup_stock",
    "description": "Look up one SKU in a synthetic stock snapshot.",
    "parameters": {
        "type": "object",
        "properties": {"sku": {"type": "string", "pattern": "^" + SKU + "$"}},
        "required": ["sku"],
        "additionalProperties": False,
    },
}


def lookup_stock(sku: str) -> dict:
    """Return the exact quantity or an explicit missing record."""
    if not isinstance(sku, str) or not re.fullmatch(SKU, sku):
        raise ValueError("invalid SKU, expected A-01 format")
    return {
        "sku": sku,
        "status": "found" if sku in STOCK else "not_found",
        "quantity": STOCK.get(sku),
        "source": "synthetic-v1",
    }


def dispatch(call):
    """Treat the caller's requested function and arguments as untrusted input."""
    if not isinstance(call, dict) or set(call) != {"name", "arguments"}:
        raise ValueError("expected a tool name and arguments")
    if call["name"] != TOOL["name"]:
        raise ValueError("tool not enabled")
    args = call["arguments"]
    if not isinstance(args, dict) or set(args) != {"sku"}:
        raise ValueError("expected only sku")
    return lookup_stock(args["sku"])


def render(result):
    sku = result["sku"]
    if result["status"] == "not_found" and result["quantity"] is None:
        return f"{sku} 未查到记录，库存未知。"
    if result["status"] == "found" and type(result["quantity"]) is int and result["quantity"] >= 0:
        return f"{sku} 的样例库存为 {result['quantity']} 件。"
    raise ValueError("inconsistent evidence")


def main():
    # This simulates model-selected calls. It never asks a model for a response.
    for sku in sys.argv[1:] or ["A-01", "B-02", "C-03"]:
        request = {"name": "lookup_stock", "arguments": {"sku": sku}}
        try:
            result = dispatch(request)
        except ValueError as exc:
            raise SystemExit(str(exc)) from exc
        print(json.dumps({"request": request, "evidence": result}, ensure_ascii=False))
        print(render(result))


if __name__ == "__main__":
    main()
