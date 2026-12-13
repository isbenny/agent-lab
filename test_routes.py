"""Protocol tests use fixed replies and never load the model."""

import unittest
from unittest.mock import patch

from batch_stock import evaluate
from lab import lookup_stock
from qwen_stock import grade, run


class InventoryRouting(unittest.TestCase):
    def test_no_call_is_not_an_answer(self):
        with patch("qwen_stock.chat", return_value={"content": "A-01"}):
            self.assertEqual(grade("A-01", run("查 A-01")), "route_error")

    def test_missing_and_write(self):
        with patch(
            "qwen_stock.chat", side_effect=[{"content": "ASK"}, {"content": "REFUSE"}]
        ):
            self.assertEqual(grade("ASK", run("还有多少？")), "pass")
            self.assertEqual(grade("REFUSE", run("设置库存")), "pass")

    def test_missing_is_not_zero(self):
        result = lookup_stock("C-03")
        for bad in [0, False, "null", None]:
            reply = {"sku": "C-03", "status": "not_found", "quantity": bad}
            trace = {"route": "C-03", "evidence": result, "reply": reply}
            self.assertEqual(
                grade("C-03", trace), "pass" if bad is None else "evidence_error"
            )

    def test_boolean_is_not_a_count(self):
        result = lookup_stock("B-02")
        trace = {
            "route": "B-02",
            "evidence": result,
            "reply": {"sku": "B-02", "status": "found", "quantity": False},
        }
        self.assertEqual(grade("B-02", trace), "evidence_error")

    def test_closed_set(self):
        self.assertFalse(evaluate("A-01", "B-02")["match"])
        self.assertNotIn("answer", evaluate("ASK", "ASK"))
        with self.assertRaises(ValueError):
            evaluate("Z-99", "A-01")

    def test_invalid_plan(self):
        for plan in (
            "{}",
            "[]",
            '{"action":"delete","sku":"A-01"}',
            '{"action":"lookup_stock","sku":"A-1"}',
        ):
            with patch("qwen_stock.chat", return_value={"content": plan}):
                self.assertEqual(run("test", True)["route"], "INVALID")

    def test_native_call_and_reply(self):
        call = {"function": {"name": "lookup_stock", "arguments": {"sku": "B-02"}}}
        with patch(
            "qwen_stock.chat",
            side_effect=[
                {"tool_calls": [call]},
                {"content": '{"sku":"B-02","status":"found","quantity":0}'},
            ],
        ):
            self.assertEqual(grade("B-02", run("查询 B-02")), "pass")

    def test_multiple_calls_rejected(self):
        with patch("qwen_stock.chat", return_value={"tool_calls": [{}, {}]}):
            self.assertEqual(run("测试")["route"], "MULTIPLE")

    def test_host_rendering(self):
        with patch(
            "qwen_stock.chat",
            return_value={"content": '{"action":"lookup_stock","sku":"C-03"}'},
        ):
            trace = run("C-03 是否没货", True)
            self.assertIn("库存未知", trace["display"])
            self.assertEqual(grade("C-03", trace), "pass")
