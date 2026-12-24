import contextlib
import io
import json
import os
import tempfile
import unittest

from t4d2 import atelierflow, cli
from t4d2.store import DecisionStore

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIXTURE = os.path.join(ROOT, "tests", "fixtures", "atelierflow_synthetic.json")


def load_fixture(**over):
    with open(FIXTURE, encoding="utf-8") as handle:
        rec = json.load(handle)
    rec.update(over)
    return rec


class AtelierFlowTests(unittest.TestCase):
    def test_fixture_is_marked_synthetic(self):
        self.assertIs(load_fixture()["synthetic"], True)

    def test_near_event_unfinished_fitting_is_red(self):
        out = atelierflow.decide(load_fixture())
        self.assertEqual(out["exception_level"], "RED")
        self.assertEqual(out["action"], "ESCALATE_TO_SENIOR_ATELIER")
        self.assertEqual(out["archetype_client"], "Monaco fashion atelier")
        self.assertEqual(out["simulated"], True)

    def test_fabric_missing_close_to_event_is_red(self):
        out = atelierflow.decide(load_fixture(days_to_event=14, fitting_stage="final", fabric_in_stock=False, alteration_complexity="low"))
        self.assertEqual(out["exception_level"], "RED")
        self.assertEqual(out["action"], "EXPEDITE_FABRIC_OR_OFFER_ALTERNATIVE")

    def test_standard_order_is_green(self):
        out = atelierflow.decide(load_fixture(days_to_event=60, fitting_stage="final", fabric_in_stock=True, alteration_complexity="low"))
        self.assertEqual(out["exception_level"], "GREEN")
        self.assertEqual(out["action"], "KEEP_STANDARD_SCHEDULE")

    def test_synthetic_flag_is_required(self):
        rec = load_fixture()
        rec["synthetic"] = False
        with self.assertRaises(ValueError):
            atelierflow.decide(rec)

    def test_invalid_input_is_rejected(self):
        with self.assertRaises(ValueError):
            atelierflow.decide(load_fixture(fitting_stage="runway"))
        with self.assertRaises(ValueError):
            atelierflow.decide(load_fixture(days_to_event=-2))
        with self.assertRaises(ValueError):
            atelierflow.decide(load_fixture(fabric_in_stock="yes"))
        with self.assertRaises(ValueError):
            atelierflow.decide(load_fixture(record_ref=""))

    def test_roi_is_a_formula_on_assumptions(self):
        out = atelierflow.compute_roi({"rework_hours_saved_per_week": 3, "weeks_per_year": 46, "loaded_hourly_cost_eur": 35})
        self.assertEqual(out["annual_value_eur"], 4830.0)
        self.assertEqual(out["currency"], "EUR")
        with self.assertRaises(ValueError):
            atelierflow.compute_roi({"rework_hours_saved_per_week": "many"})

    def test_cli_writes_to_json_store(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = os.path.join(tmp, "decisions.json")
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                code = cli.main(["atelierflow", "--record", FIXTURE, "--store", store])
            self.assertEqual(code, 0)
            rows = DecisionStore(store).load()
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]["record"]["deployment"], "ATELIERFLOW")


if __name__ == "__main__":
    unittest.main()
