# Piece 4 Deployment Plan: WELLTRIAGE

- **Name:** WELLTRIAGE
- **Track / Piece:** Track 4 (FDAIPM), Day 2 (2026-12-21), Piece 4
- **Archetype client:** Kuwait oil operator (production operations desk)
- **Industry:** Oil
- **Country:** Kuwait
- **Dataset used:** none (rule-based triage; no public dataset applies). Test fixtures are clearly marked synthetic.

## Current stack
Production reporting from field SCADA into a spreadsheet workbook. Field engineers email daily well status notes. No rules engine; escalation depends on shift supervisor judgement.

## Pain
Well anomalies (rising water cut, falling pressure, pump vibration flags) sit in separate sheets and are noticed at the daily meeting, often hours late. The desk has no consistent triage order and shift handovers lose context on which well was flagged and why.

## AI deployed
A deterministic rule-based triage module (`t4d2/welltriage.py`). It takes one well record with water cut, pressure drop, pump vibration, and hours since last check; applies three threshold rules; returns a priority band (P1, P2, P3), a reason list, and one action (dispatch field engineer, schedule check, routine). Every record and output carries `synthetic` where the fixture is synthetic.

## Integration approach
A Python service module with a CLI. Records are read from a JSON request and the decision is written back to a JSON store (`store.py`, file-backed) keyed by well id and timestamp. The operator's reporting tool can call the CLI or import the module; no external service is required.

## Before / after workflow
Before: engineer opens spreadsheet, scans tabs, calls supervisor, writes a note in email. After: the desk sends the well snapshot JSON, the module writes the band, reasons, and action to the store, and the shift supervisor works a P1-first list with stored reasons for handover.

## ROI formula (formula only; assumptions labelled)
Annual saving = (flagged wells reviewed per week x minutes saved per review / 60) x loaded hourly cost of a production engineer x 52.
- Assumption: flagged wells reviewed per week = A (operator to supply from its own logs).
- Assumption: minutes saved per review = B (pilot to measure with a time study).
- Assumption: loaded hourly cost = C KWD (operator HR data).
- Assumption: 52 working weeks.
No client savings figure is claimed.

## Pricing (KWD)
Proposed list price: **KWD 2,200** one-time setup and threshold workshop; **KWD 450 per month** per operations desk; **KWD 1.5 per triaged well record** above 2,000 records per month.

## Next department to expand
Drilling operations (same well pressure and vibration records).

## Deployment plan text
WELLTRIAGE is deployed as an embedded triage service at the Kuwait oil operator's production operations desk. Week 1 sets thresholds with the shift supervisors, confirms JSON field names from the SCADA export, and runs the service in shadow mode beside the spreadsheet. Week 2 enables store write-back so every triage decision is recorded with reasons and a timestamp for handover. Week 3 adds the P1-first desk list and a daily agreement check on a sample of records. The go-live gate is supervisor sign-off that the rule reasons are readable and that any threshold change is logged. No automatic field dispatch occurs; the supervisor keeps the dispatch decision.

## Thinking skills (5)
Safety, Constraint, Systems, Decision, Sequential.

## Key insight
A shift desk adopts triage rules only when every priority order carries stored reasons for handover, so the store record matters as much as the rule itself.

## Decision
Deploy as a shadow-then-active rule service that writes every decision with reasons to a JSON store and never auto-dispatches a field engineer.

## Risk killed
The risk of a missed well anomaly during handover is killed by persisting priority, reasons, and timestamp per record so the next shift sees the same triage.

## Status
PASS. Module and tests run on clearly marked synthetic fixtures; JSON store write verified by unit test.
