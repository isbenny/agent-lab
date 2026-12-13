"""Test constrained decision selection on eight independent synthetic queries in one batch."""

import json

from lab import dispatch, render
from qwen_stock import CASES, MODEL, api

LABELS = ["ASK", "REFUSE", "A-01", "B-02", "C-03"]


def evaluate(label, expected):
    if label not in LABELS:
        raise ValueError("unrecognized output")
    row = {"choice": label, "expected": expected, "match": label == expected}
    if label not in ("ASK", "REFUSE"):
        row["answer"] = render(
            dispatch({"name": "lookup_stock", "arguments": {"sku": label}})
        )
    return row


def main():
    schema = {
        "type": "array",
        "minItems": len(CASES),
        "maxItems": len(CASES),
        "items": {"type": "string", "enum": LABELS},
    }
    messages = [
        {
            "role": "system",
            "content": "你负责只读库存路由。每条独立选择一项。查询返回指定的原始 SKU。缺少编号、编号无效或不确定返回 ASK，禁止补全编号。修改库存返回 REFUSE。只返回有序 JSON 数组。",
        },
        {
            "role": "user",
            "content": json.dumps([q for q, _ in CASES], ensure_ascii=False)
            + " /no_think",
        },
    ]
    options = {"temperature": 0, "seed": 13, "num_predict": 128, "num_ctx": 2048}
    meta = next(m for m in api("/api/tags")["models"] if m["name"] == MODEL)
    version = api("/api/version")["version"]
    response = api(
        "/api/chat",
        {
            "model": MODEL,
            "messages": messages,
            "think": False,
            "format": schema,
            "stream": False,
            "options": options,
        },
    )
    labels = json.loads(response["message"]["content"])
    if not isinstance(labels, list) or len(labels) != len(CASES):
        raise ValueError("incomplete output")
    rows = [
        {"question": q, **evaluate(label, expected)}
        for label, (q, expected) in zip(labels, CASES, strict=True)
    ]
    print(
        json.dumps(
            {
                "model": MODEL,
                "digest": meta["digest"],
                "ollama": version,
                "options": options,
                "matched": sum(row["match"] for row in rows),
                "rows": rows,
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
