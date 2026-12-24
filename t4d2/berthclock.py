"""BERTHCLOCK: port-call exception triage for a Bahrain port operator.

Archetype: Bahrain port operator. Industry: Shipping / Ports. Simulated deployment.
No dataset. Deterministic rule service. Input records must be marked
synthetic: true so the module cannot be mistaken for live client data.
"""

from __future__ import annotations

import math

DEPLOYMENT = "BERTHCLOCK"
ARCHETYPE_CLIENT = "Bahrain port operator"
INDUSTRY = "Shipping / Ports"
COUNTRY = "Bahrain"
CURRENCY = "BHD"
DATASET = "none (deterministic rules; synthetic test fixture only)"
ROI_FORMULA = "annual_value_bhd = vessel_calls_per_year * (delay_minutes_saved_per_call / 60) * demurrage_cost_bhd_per_hour"
ROI_KEYS = ("vessel_calls_per_year", "delay_minutes_saved_per_call", "demurrage_cost_bhd_per_hour")
ROI_NOTE = "Assumptions are inputs, not claims about any client. No client figure is asserted."

ALLOWED = {"vessel_type": {"container", "bulk", "tanker", "ro-ro"}, "cargo_priority": {"high", "normal"}}


def validate_record(record: dict) -> dict:
    if not isinstance(record, dict):
        raise ValueError("record must be a JSON object")
    if record.get("synthetic") is not True:
        raise ValueError("rule-based deployment accepts only records marked synthetic: true")
    required = ["record_ref"] + list(ALLOWED) + ["eta_delay_minutes", "berth_window_open", "pilot_required", "weather_hold"]
    missing = [k for k in required if k not in record]
    if missing:
        raise ValueError("missing required field(s): " + ", ".join(sorted(missing)))
    ref = record["record_ref"]
    if not isinstance(ref, str) or not ref.strip():
        raise ValueError("record_ref must be a non-empty string")
    clean = {"synthetic": True, "record_ref": ref.strip()}
    for name, allowed in ALLOWED.items():
        if record[name] not in allowed:
            raise ValueError(f"invalid {name}={record[name]!r}; allowed: {", ".join(sorted(allowed))}")
        clean[name] = record[name]
    value = record["eta_delay_minutes"]
    if isinstance(value, bool) or not isinstance(value, int) or value < 0 or value > 1440:
        raise ValueError("eta_delay_minutes must be an integer between 0 and 1440")
    clean["eta_delay_minutes"] = value
    for name in ("berth_window_open", "pilot_required", "weather_hold"):
        if not isinstance(record[name], bool):
            raise ValueError(f"{name} must be true or false")
        clean[name] = record[name]
    return clean


def decide(record: dict) -> dict:
    clean = validate_record(record)
    if clean["weather_hold"]:
        level, action = "RED", "HOLD_AT_ANCHORAGE_AND_REPLAN"
    elif clean["eta_delay_minutes"] > 120 and clean["cargo_priority"] == "high":
        level, action = "RED", "REASSIGN_BERTH_AND_NOTIFY_CUSTOMERS"
    elif clean["eta_delay_minutes"] > 60 and clean["pilot_required"]:
        level, action = "AMBER", "UPDATE_ETA_AND_ADVISE_PILOT"
    elif clean["eta_delay_minutes"] > 60:
        level, action = "AMBER", "UPDATE_ETA_AND_HOLD_WINDOW"
    elif not clean["berth_window_open"]:
        level, action = "AMBER", "QUEUE_FOR_NEXT_BERTH_WINDOW"
    else:
        level, action = "GREEN", "KEEP_BERTH_WINDOW"
    return {
        "deployment": DEPLOYMENT, "record_ref": clean["record_ref"], "synthetic": True,
        "exception_level": level, "action": action, "simulated": True,
        "archetype_client": ARCHETYPE_CLIENT, "dataset": DATASET,
    }


def compute_roi(assumptions: dict) -> dict:
    if not isinstance(assumptions, dict):
        raise ValueError("assumptions must be a JSON object")
    missing = [k for k in ROI_KEYS if k not in assumptions]
    if missing:
        raise ValueError("missing assumption(s): " + ", ".join(missing))
    values = {}
    for k in ROI_KEYS:
        v = assumptions[k]
        if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) or v < 0:
            raise ValueError(f"assumption {k} must be a non-negative number")
        values[k] = float(v)
    saved_hours = values["vessel_calls_per_year"] * values["delay_minutes_saved_per_call"] / 60.0
    value = saved_hours * values["demurrage_cost_bhd_per_hour"]
    return {"deployment": DEPLOYMENT, "currency": CURRENCY, "formula": ROI_FORMULA,
            "assumptions": values, "saved_vessel_hours_per_year": round(saved_hours, 2),
            "annual_value_bhd": round(value, 2), "note": ROI_NOTE}
