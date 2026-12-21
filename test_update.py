import unittest

from check import conflicts
from update import compare


class UpdateTests(unittest.TestCase):
    def test_scope(self):
        old = {"binance": ["data-api.binance.vision"], "v2fly/binance": ["binance.com"]}
        new = {"binance": {"data-api.binance.vision", "data-api2.binance.vision",
                           "data-api.binance.vision.example", "example.net"},
               "v2fly/binance": {"binance.com", "data-other.binance.vision"}}
        state = compare(old, new, {})
        self.assertEqual(state["auto"], {"binance": ["data-api2.binance.vision"]})
        self.assertEqual(state["review"]["binance"]["added"],
                         ["data-api.binance.vision.example", "example.net"])
        self.assertIn("v2fly/binance", state["review"])
        self.assertEqual(compare(old, new, state["auto"]), state)

    def test_preserve_missing(self):
        old = {"paypal": ["api.braintreegateway.com", "payments.braintree-api.com"]}
        saved = {"paypal": ["api2.braintreegateway.com"]}
        state = compare(old, {"paypal": {"api.braintreegateway.com"}}, saved)
        self.assertEqual(state["auto"], saved)
        self.assertEqual(state["review"]["paypal"]["missing"],
                         ["api2.braintreegateway.com", "payments.braintree-api.com"])

    def test_reject_bad_inputs(self):
        for hosts in [set(), {"other.example"}, {"bank.example", "*.example"},
                      {"bank.example"} | {f"new{i}.example" for i in range(6)}]:
            with self.assertRaises(ValueError):
                compare({"HKbank": ["bank.example"]}, {"HKbank": hosts}, {})

    def test_cross_service(self):
        with self.assertRaises(ValueError):
            conflicts({"one": {"domain_suffix": ["bank.example"]},
                       "two": {"domain_suffix": [], "domain": ["api.bank.example"]}})
