"""Recalculate decisions on the saved fixtures. No model or network required."""

import json
from pathlib import Path

from batch_stock import evaluate
from lab import lookup_stock
from qwen_stock import CASES, MODEL, grade


def check(condition):
    if not condition:
        raise ValueError("inconsistent or incomplete snapshot")


def replay():
    data = json.loads(
        Path(__file__).with_name("results-2026-12-13.json").read_text(encoding="utf-8")
    )
    check(data["model"] == MODEL)
    batch = data["batch"]
    count = 0
    for row, (question, expected) in zip(batch, CASES, strict=True):
        check(row == {"question": question, **evaluate(row["choice"], expected)})
        count += row["match"]
    print(f"batch labels: {count}/{len(CASES)}")
    for name in ("structured", "native", "concise"):
        count = 0
        for trace, (question, expected) in zip(data[name], CASES, strict=True):
            check(trace["input"] == question and trace["expected"] == expected)
            if "evidence" in trace:
                check(trace["evidence"] == lookup_stock(trace["route"]))
                check(("display" in trace) == (name == "structured"))
            decision = grade(expected, trace)
            check(trace["result"] == decision)
            count += decision == "pass"
        print(f"{name}: {count}/{len(CASES)}")


if __name__ == "__main__":
    replay()
