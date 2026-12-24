"""ATELIERFLOW: bespoke order triage for a Monaco fashion atelier.

Archetype: Monaco fashion atelier. Industry: Fashion. Simulated deployment.
No dataset. Deterministic rule service. Input records must be marked
synthetic: true so the module cannot be mistaken for live client data.
"""

from __future__ import annotations

import math

DEPLOYMENT = "ATELIERFLOW"
ARCHETYPE_CLIENT = "Monaco fashion atelier"
INDUSTRY = "Fashion"
COUNTRY = "Monaco"
CURRENCY = "EUR"
DATASET = "none (deterministic rules; synthetic test fixture only)"
ROI_FORMULA = "annual_value_eur = rework_hours_saved_per_week * weeks_per_year * loaded_hourly_cost_eur"
ROI_KEYS = ("rework_hours_saved_per_week", "weeks_per_year", "loaded_hourly_cost_eur")
ROI_NOTE = "Assumptions are inputs, not claims about any client. No client figure is asserted."

ALLOWED = {"fitting_stage": {"measure", "pattern", "first_fit", "final"}, "alteration_complexity": {"low", "medium", "high"}}


def validate_record(record: dict) -> dict:
    if not isinstance(record, dict):
        raise ValueError("record must be a JSON object")
    if record.get("synthetic") is not True:
        raise ValueError("rule-based deployment accepts only records marked synthetic: true")
    required = ["record_ref"] + list(ALLOWED) + ["days_to_event", "fabric_in_stock"]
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
    value = record["days_to_event"]
    if isinstance(value, bool) or not isinstance(value, int) or value < 0 or value > 365:
        raise ValueError("days_to_event must be an integer between 0 and 365")
    clean["days_to_event"] = value
    if not isinstance(record["fabric_in_stock"], bool):
        raise ValueError("fabric_in_stock must be true or false")
    clean["fabric_in_stock"] = record["fabric_in_stock"]
    return clean


def decide(record: dict) -> dict:
    clean = validate_record(record)
    if clean["days_to_event"] <= 7 and clean["fitting_stage"] != "final":
        level, action = "RED", "ESCALATE_TO_SENIOR_ATELIER"
    elif clean["days_to_event"] <= 21 and not clean["fabric_in_stock"]:
        level, action = "RED", "EXPEDITE_FABRIC_OR_OFFER_ALTERNATIVE"
    elif clean["fitting_stage"] in ("measure", "pattern") and clean["days_to_event"] <= 30:
        level, action = "AMBER", "BOOK_PRIORITY_FITTING"
    elif clean["alteration_complexity"] == "high":
        level, action = "AMBER", "ASSIGN_MASTER_TAILOR_AND_REVIEW"
    else:
        level, action = "GREEN", "KEEP_STANDARD_SCHEDULE"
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
    value = values["rework_hours_saved_per_week"] * values["weeks_per_year"] * values["loaded_hourly_cost_eur"]
    return {"deployment": DEPLOYMENT, "currency": CURRENCY, "formula": ROI_FORMULA,
            "assumptions": values, "annual_value_eur": round(value, 2), "note": ROI_NOTE}
