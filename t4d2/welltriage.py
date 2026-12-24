"""WELLTRIAGE: maintenance work-order triage for a Kuwait oil field operator.

Archetype: Kuwait oil field operator. Industry: Oil. Simulated deployment.
No dataset. Deterministic rule service. Input records must be marked
synthetic: true so the module cannot be mistaken for live client data.
"""

from __future__ import annotations

import math

DEPLOYMENT = "WELLTRIAGE"
ARCHETYPE_CLIENT = "Kuwait oil field operator"
INDUSTRY = "Oil"
COUNTRY = "Kuwait"
CURRENCY = "KWD"
DATASET = "none (deterministic rules; synthetic test fixture only)"
ROI_FORMULA = "annual_value_kwd = planning_hours_saved_per_week * weeks_per_year * loaded_hourly_cost_kwd"
ROI_KEYS = ("planning_hours_saved_per_week", "weeks_per_year", "loaded_hourly_cost_kwd")
ROI_NOTE = "Assumptions are inputs, not claims about any client. No client figure is asserted."

ALLOWED = {
    "asset_type": {"wellhead", "flowline", "pump", "compressor"},
    "job_type": {"preventive", "corrective", "inspection"},
    "criticality": {"low", "medium", "high"},
}


def validate_record(record: dict) -> dict:
    if not isinstance(record, dict):
        raise ValueError("record must be a JSON object")
    if record.get("synthetic") is not True:
        raise ValueError("rule-based deployment accepts only records marked synthetic: true")
    required = ["record_ref"] + list(ALLOWED) + ["days_overdue", "h2s_risk", "parts_on_hand"]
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
    value = record["days_overdue"]
    if isinstance(value, bool) or not isinstance(value, int) or value < 0 or value > 365:
        raise ValueError("days_overdue must be an integer between 0 and 365")
    clean["days_overdue"] = value
    for name in ("h2s_risk", "parts_on_hand"):
        if not isinstance(record[name], bool):
            raise ValueError(f"{name} must be true or false")
        clean[name] = record[name]
    return clean


def decide(record: dict) -> dict:
    clean = validate_record(record)
    if clean["h2s_risk"] and clean["days_overdue"] >= 7:
        priority, action = "P1", "DISPATCH_IMMEDIATELY_WITH_H2S_PROTOCOL"
    elif clean["job_type"] == "corrective" and clean["criticality"] == "high":
        priority, action = "P1", "DISPATCH_CREW_TODAY"
    elif clean["job_type"] == "corrective" and not clean["parts_on_hand"]:
        priority, action = "P2", "ORDER_PARTS_AND_SCHEDULE"
    elif clean["days_overdue"] >= 30:
        priority, action = "P2", "SCHEDULE_THIS_WEEK"
    elif clean["job_type"] == "preventive" and clean["days_overdue"] == 0:
        priority, action = "P3", "KEEP_IN_PLAN"
    else:
        priority, action = "P3", "SCHEDULE_NEXT_PLANNED_WINDOW"
    return {
        "deployment": DEPLOYMENT, "record_ref": clean["record_ref"], "synthetic": True,
        "priority": priority, "action": action, "simulated": True,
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
    value = values["planning_hours_saved_per_week"] * values["weeks_per_year"] * values["loaded_hourly_cost_kwd"]
    return {"deployment": DEPLOYMENT, "currency": CURRENCY, "formula": ROI_FORMULA,
            "assumptions": values, "annual_value_kwd": round(value, 2), "note": ROI_NOTE}
