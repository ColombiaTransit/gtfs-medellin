import importlib.util
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location("muuf", Path(__file__).parents[1] / "tools/audit_muuf_xapk.py")
muuf = importlib.util.module_from_spec(spec)
spec.loader.exec_module(muuf)


class MuufAuditTest(unittest.TestCase):
    def test_exact_model_hit(self):
        value = "Subscription$VehiculosRuta$routeVehicles$vehicles$position"
        result = muuf.inspect_binary(b"\x00" + value.encode() + b"\x00")
        self.assertIn(value, result["live_models"])

    def test_no_partial_matches(self):
        self.assertNotIn("routeId", muuf.inspect_binary(b"prefixrouteId\x00")["standalone_candidate_fields"])

    def test_never_returns_unlisted_strings(self):
        sample = b"unrelated-test-value\x00etaSeconds\x00"
        result = muuf.inspect_binary(sample)
        self.assertEqual(result["standalone_candidate_fields"], ["etaSeconds"])
        self.assertNotIn("unrelated-test-value", str(result))
