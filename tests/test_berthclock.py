import contextlib
import io
import json
import os
import tempfile
import unittest

from t4d2 import berthclock, cli
from t4d2.store import DecisionStore

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIXTURE = os.path.join(ROOT, "tests", "fixtures", "berthclock_synthetic.json")


def load_fixture(**over):
    with open(FIXTURE, encoding="utf-8") as handle:
        rec = json.load(handle)
    rec.update(over)
    return rec


class BerthClockTests(unittest.TestCase):
    def test_fixture_is_marked_synthetic(self):
        self.assertIs(load_fixture()["synthetic"], True)
        self.assertEqual(load_fixture()["_note"], "synthetic test fixture; not real client data")

    def test_weather_hold_is_red(self):
        out = berthclock.decide(load_fixture())
        self.assertEqual(out["exception_level"], "RED")
        self.assertEqual(out["action"], "HOLD_AT_ANCHORAGE_AND_REPLAN")
        self.assertEqual(out["archetype_client"], "Bahrain port operator")

    def test_priority_delay_without_weather_is_red(self):
        out = berthclock.decide(load_fixture(weather_hold=False, eta_delay_minutes=150, cargo_priority="high"))
        self.assertEqual(out["exception_level"], "RED")
        self.assertEqual(out["action"], "REASSIGN_BERTH_AND_NOTIFY_CUSTOMERS")

    def test_small_delay_with_open_window_is_green(self):
        out = berthclock.decide(load_fixture(weather_hold=False, eta_delay_minutes=15, cargo_priority="normal"))
        self.assertEqual(out["exception_level"], "GREEN")
        self.assertEqual(out["action"], "KEEP_BERTH_WINDOW")

    def test_synthetic_flag_is_required(self):
        rec = load_fixture()
        rec["synthetic"] = False
        with self.assertRaises(ValueError):
            berthclock.decide(rec)

    def test_invalid_input_is_rejected(self):
        with self.assertRaises(ValueError):
            berthclock.decide(load_fixture(vessel_type="submarine"))
        with self.assertRaises(ValueError):
            berthclock.decide(load_fixture(eta_delay_minutes=5000))
        with self.assertRaises(ValueError):
            berthclock.decide(load_fixture(weather_hold="yes"))
        with self.assertRaises(ValueError):
            berthclock.decide(load_fixture(record_ref=""))

    def test_roi_is_a_formula_on_assumptions(self):
        out = berthclock.compute_roi({"vessel_calls_per_year": 300, "delay_minutes_saved_per_call": 30, "demurrage_cost_bhd_per_hour": 40})
        self.assertEqual(out["saved_vessel_hours_per_year"], 150.0)
        self.assertEqual(out["annual_value_bhd"], 6000.0)
        self.assertEqual(out["currency"], "BHD")
        with self.assertRaises(ValueError):
            berthclock.compute_roi({"vessel_calls_per_year": -1})

    def test_cli_writes_to_json_store(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = os.path.join(tmp, "decisions.json")
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                code = cli.main(["berthclock", "--record", FIXTURE, "--store", store])
            self.assertEqual(code, 0)
            rows = DecisionStore(store).load()
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]["record"]["deployment"], "BERTHCLOCK")


if __name__ == "__main__":
    unittest.main()
