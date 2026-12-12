import unittest
from lab import dispatch, lookup_stock, render


class ToolTests(unittest.TestCase):
    def test_found(self):
        result = dispatch({"name":"lookup_stock","arguments":{"sku":"A-01"}})
        self.assertEqual(result, {"sku":"A-01","status":"found","quantity":18,"source":"synthetic-v1"})

    def test_zero_is_known(self):
        result = lookup_stock("B-02")
        self.assertEqual(result["status"], "found")
        self.assertIn("0 件", render(result))

    def test_missing_has_no_quantity(self):
        result = lookup_stock("C-03")
        self.assertIsNone(result["quantity"])
        self.assertIn("库存未知", render(result))

    def test_rejects_invalid_sku(self):
        for sku in (None, False, "a-01", "A-010", " A-01", "A-01\n", "A-０１", 123):
            with self.subTest(sku=sku), self.assertRaises(ValueError):
                lookup_stock(sku)

    def test_unknown_function(self):
        with self.assertRaisesRegex(ValueError, "not enabled"):
            dispatch({"name":"change_stock","arguments":{"sku":"A-01"}})

    def test_unknown_fields(self):
        for args in (None, ["A-01"], {}, {"sku":"A-01","quantity":1}):
            with self.subTest(args=args), self.assertRaises(ValueError):
                dispatch({"name":"lookup_stock","arguments":args})

    def test_rejects_inconsistent_evidence(self):
        for status, qty in (("not_found",0),("found",None),("found",False),("found",-1)):
            with self.subTest(status=status,qty=qty), self.assertRaises(ValueError):
                render({"sku":"A-01","status":status,"quantity":qty})


if __name__ == "__main__":
    unittest.main()
