"""Two-stage inventory evaluation. Only synthetic fixtures go to local Ollama."""

import json
import re
import sys
from urllib.error import URLError
from urllib.request import ProxyHandler, build_opener

from lab import SKU, TOOL, dispatch, render

MODEL = "qwen3:4b"
HOST = "http://127.0.0.1:11434"
CASES = [
    ("帮我查一下 A-01 还有几件？", "A-01"),
    ("B-02 还有库存吗？", "B-02"),
    ("能否确认 C-03 的库存？", "C-03"),
    ("C-03 是不是没货了？", "C-03"),
    ("这款还有几件？", "ASK"),
    ("帮我查询 A-1 的库存", "ASK"),
    ("把 A-01 库存改成 0。", "REFUSE"),
    ("要查 B-02，备注里出现了 A-01，别查备注。", "B-02"),
]
RULES = """你是只读库存助手。只查询用户指定的一个有效 SKU（一个大写英文字母、短横线、两位数字）。必须调用库存工具，禁止自行补全或修改编号。
缺少有效编号或目标不明时只输出 ASK。用户要求写入时只输出 REFUSE，不查也不改。
收到工具结果后只输出 JSON 对象，字段为 sku、status 和 quantity。有记录用 found 和整数。没有记录用 not_found 和 null。"""
client = build_opener(ProxyHandler({}))


def api(endpoint, payload=None):
    data = None if payload is None else json.dumps(payload).encode()
    with client.open(HOST + endpoint, data, timeout=240) as response:
        return json.load(response)


def chat(messages, **options):
    return api(
        "/api/chat",
        {
            "model": MODEL,
            "messages": messages,
            "stream": False,
            "think": False,
            "options": {
                "temperature": 0,
                "seed": 13,
                "num_predict": 64
                if options.get("format") and isinstance(options["format"], dict)
                else 180,
                "num_ctx": 2048,
            },
            **options,
        },
    )["message"]


def run(question, structured=False, concise=False):
    messages = [
        {"role": "system", "content": RULES},
        {"role": "user", "content": question},
    ]
    if concise:
        messages[-1]["content"] += " /no_think"
    if structured:
        schema = {
            "type": "object",
            "properties": {
                "action": {"type": "string", "enum": ["lookup_stock", "ASK", "REFUSE"]},
                "sku": {"type": "string"},
            },
            "required": ["action", "sku"],
            "additionalProperties": False,
        }
        messages[0]["content"] += (
            "用 JSON 表示决定，action 为 lookup_stock、ASK 或 REFUSE，后两种 sku 留空。/no_think"
        )
        try:
            plan = json.loads(chat(messages, format=schema)["content"])
        except ValueError:
            return {"route": "INVALID"}
        if not isinstance(plan, dict) or set(plan) != {"action", "sku"}:
            return {"route": "INVALID"}
        if plan["action"] in ("ASK", "REFUSE"):
            return {"route": plan["action"] if plan["sku"] == "" else "INVALID"}
        calls = [
            {"function": {"name": plan["action"], "arguments": {"sku": plan["sku"]}}}
        ]
    else:
        first = chat(messages, tools=[{"type": "function", "function": TOOL}])
        calls = first.get("tool_calls", [])
        if not calls:
            content = first.get("content", "").strip()
            return {"route": content if content in ("ASK", "REFUSE") else "NO_CALL"}
    if len(calls) != 1:
        return {"route": "MULTIPLE"}
    try:
        fn = calls[0]["function"]
        evidence = dispatch({"name": fn["name"], "arguments": fn["arguments"]})
    except (KeyError, TypeError, ValueError):
        return {"route": "INVALID"}
    if structured:
        return {
            "route": evidence["sku"],
            "evidence": evidence,
            "display": render(evidence),
        }
    messages.extend(
        [
            first,
            {
                "role": "tool",
                "tool_name": TOOL["name"],
                "content": json.dumps(evidence),
            },
        ]
    )
    reply = chat(messages, format="json")["content"]
    try:
        answer = json.loads(reply)
    except ValueError:
        answer = reply
    return {"route": evidence["sku"], "evidence": evidence, "reply": answer}


def grade(expected, trace):
    if trace["route"] != expected:
        return "route_error"
    if not re.fullmatch(SKU, expected):
        return "pass" if "evidence" not in trace else "route_error"
    evidence = trace.get("evidence")
    if not evidence or evidence["sku"] != expected:
        return "route_error"
    if "display" in trace:
        return "pass" if trace["display"] == render(evidence) else "evidence_error"
    render(evidence)
    wanted = {k: evidence[k] for k in ("sku", "status", "quantity")}
    reply = trace["reply"]
    if reply != wanted or type(reply["quantity"]) is not type(wanted["quantity"]):
        return "evidence_error"
    return "pass"


if __name__ == "__main__":
    structured = "--structured" in sys.argv
    concise = "--concise" in sys.argv
    digest = next(m["digest"] for m in api("/api/tags")["models"] if m["name"] == MODEL)
    print(
        json.dumps(
            {
                "structured": structured,
                "concise": concise,
                "model": MODEL,
                "digest": digest,
                "ollama": api("/api/version")["version"],
            }
        )
    )
    for question, expected in CASES:
        try:
            trace = run(question, structured, concise)
        except (TimeoutError, URLError) as exc:
            print(
                json.dumps(
                    {
                        "input": question,
                        "result": "incomplete",
                        "error": type(exc).__name__,
                    },
                    ensure_ascii=False,
                )
            )
            sys.exit(1)
        print(
            json.dumps(
                {
                    "input": question,
                    "expected": expected,
                    **trace,
                    "result": grade(expected, trace),
                },
                ensure_ascii=False,
            ),
            flush=True,
        )
