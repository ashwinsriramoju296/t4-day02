import contextlib
import io
import json
import os
import tempfile
import unittest

from t4d2 import welltriage, cli
from t4d2.store import DecisionStore

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIXTURE = os.path.join(ROOT, "tests", "fixtures", "welltriage_synthetic.json")


def load_fixture(**over):
    with open(FIXTURE, encoding="utf-8") as handle:
        rec = json.load(handle)
    rec.update(over)
    return rec


class WellTriageTests(unittest.TestCase):
    def test_fixture_is_marked_synthetic(self):
        self.assertIs(load_fixture()["synthetic"], True)

    def test_h2s_overdue_is_p1(self):
        out = welltriage.decide(load_fixture())
        self.assertEqual(out["priority"], "P1")
        self.assertEqual(out["action"], "DISPATCH_IMMEDIATELY_WITH_H2S_PROTOCOL")
        self.assertIs(out["simulated"], True)
        self.assertEqual(out["archetype_client"], "Kuwait oil field operator")

    def test_corrective_without_parts_is_p2(self):
        out = welltriage.decide(load_fixture(h2s_risk=False, job_type="corrective", criticality="high", parts_on_hand=False))
        self.assertEqual(out["priority"], "P1")
        out = welltriage.decide(load_fixture(h2s_risk=False, job_type="corrective", criticality="low", parts_on_hand=False, days_overdue=2))
        self.assertEqual(out["priority"], "P2")
        self.assertEqual(out["action"], "ORDER_PARTS_AND_SCHEDULE")

    def test_synthetic_flag_is_required(self):
        rec = load_fixture()
        rec["synthetic"] = False
        with self.assertRaises(ValueError):
            welltriage.decide(rec)
        rec.pop("synthetic")
        with self.assertRaises(ValueError):
            welltriage.decide(rec)

    def test_invalid_input_is_rejected(self):
        with self.assertRaises(ValueError):
            welltriage.decide(load_fixture(asset_type="rocket"))
        with self.assertRaises(ValueError):
            welltriage.decide(load_fixture(days_overdue=-1))
        with self.assertRaises(ValueError):
            welltriage.decide(load_fixture(h2s_risk="yes"))
        with self.assertRaises(ValueError):
            welltriage.decide(load_fixture(record_ref=""))

    def test_roi_is_a_formula_on_assumptions(self):
        out = welltriage.compute_roi({"planning_hours_saved_per_week": 4, "weeks_per_year": 52, "loaded_hourly_cost_kwd": 18})
        self.assertEqual(out["annual_value_kwd"], 3744.0)
        self.assertEqual(out["currency"], "KWD")
        with self.assertRaises(ValueError):
            welltriage.compute_roi({"weeks_per_year": 52})

    def test_cli_writes_to_json_store(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = os.path.join(tmp, "decisions.json")
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                code = cli.main(["welltriage", "--record", FIXTURE, "--store", store])
            self.assertEqual(code, 0)
            self.assertEqual(json.loads(buf.getvalue())["deployment"], "WELLTRIAGE")
            rows = DecisionStore(store).load()
            self.assertEqual(len(rows), 1)
            self.assertIn("event_id", rows[0])
            self.assertIn("recorded_at_utc", rows[0])

    def test_cli_rejects_bad_input(self):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = cli.main(["welltriage", "--record", "{bad", "--store", "unused.json"])
        self.assertEqual(code, 2)
        self.assertIn("error", json.loads(buf.getvalue()))


if __name__ == "__main__":
    unittest.main()
