import importlib.util
import tempfile
import unittest
from datetime import datetime
from pathlib import Path
from zipfile import ZipFile

spec = importlib.util.spec_from_file_location("audit", Path(__file__).parents[1] / "tools/audit_line_status.py")
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)


class AuditTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / "feed.zip"
        with ZipFile(self.path, "w") as z:
            z.writestr("routes.txt", "route_id,route_short_name\nTA,T-A\nLK,K\n")
            z.writestr("calendar.txt", "service_id,start_date,end_date,sunday\ns,20260101,20261231,1\n")
            z.writestr("calendar_dates.txt", "service_id,date,exception_type\n")
            z.writestr("trips.txt", "trip_id,route_id,service_id\nt,TA,s\nk,LK,s\n")
            z.writestr("stop_times.txt", "trip_id,departure_time,arrival_time\nt,05:00:00,05:00:00\nt,22:00:00,22:00:00\nk,08:30:00,08:30:00\nk,22:00:00,22:00:00\n")
            z.writestr("stops.txt", "stop_id\na\n")
        self.payload = {"ok": True, "data": {"estados": [{"id":"53", "color":"Rojo"}, {"id":"2", "color":"Verde"}],
            "semaforos": [{"lineaId":"K","estado":"53"}, {"lineaId":"T","estado":"2"}]}}
        self.time = datetime.fromisoformat("2026-12-27T09:43:02+00:00")

    def tearDown(self):
        self.tmp.cleanup()

    def test_explicit_alias_and_out_of_hours(self):
        r = audit.audit(self.payload, self.path, self.time)
        self.assertEqual(r["matched"], 2)
        self.assertEqual(r["lines"][1]["route_id"], "TA")
        self.assertEqual(r["lines"][0]["decision"], "outside_or_unknown_window")

    def test_red_in_service_window_only_review(self):
        r = audit.audit(self.payload, self.path, datetime.fromisoformat("2026-12-27T15:00:00+00:00"))
        self.assertEqual(r["lines"][0]["decision"], "review_during_static_window")

    def test_unknown_status(self):
        self.payload["data"]["semaforos"][0]["estado"] = "missing"
        self.assertEqual(audit.audit(self.payload, self.path, self.time)["lines"][0]["decision"], "unresolved")

    def test_duplicate_line_rejected(self):
        self.payload["data"]["semaforos"].append(self.payload["data"]["semaforos"][0])
        with self.assertRaises(ValueError):
            audit.audit(self.payload, self.path, self.time)

    def test_invalid_observation_time(self):
        with self.assertRaises(ValueError):
            audit.audit(self.payload, self.path, self.time.replace(tzinfo=None))


if __name__ == "__main__":
    unittest.main()
