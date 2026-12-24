# Piece 5 Deployment Plan: BERTHCLOCK

- **Name:** BERTHCLOCK
- **Track / Piece:** Track 4 (FDAIPM), Day 2 (2026-12-21), Piece 5
- **Archetype client:** Bahrain port operator (berth planning desk)
- **Industry:** Shipping / Ports
- **Country:** Bahrain
- **Dataset used:** none (rule-based vessel rotation triage; no public dataset applies). Test fixtures are clearly marked synthetic.

## Current stack
Berth planning on a spreadsheet plus VHF radio and phone calls to agents. Vessel arrival notices arrive as PDFs and emails. No shared exception log.

## Pain
Berth allocation changes are made verbally on the quay and not written to a single record. A delayed vessel or changed draft can collide with the next slot, and the next shift learns about it only when the vessel arrives. Planners need one recorded decision per vessel call with reasons.

## AI deployed
A deterministic rule-based berth triage module (`t4d2/berthclock.py`). It takes one vessel call record with arrival delay hours, draft change, cargo readiness, and berth window hours; applies threshold rules; returns a priority band (HOLD, REASSIGN, NORMAL), reasons, one action (hold slot and alert agent, reassign berth, confirm slot), and writes the decision to the JSON store. Synthetic fixtures carry `synthetic: true`.

## Integration approach
Embedded Python module and CLI. The planner sends a JSON vessel record; the module returns the decision and appends it to the file-backed JSON store (`store.py`) keyed by vessel call id. The port's planning sheet can import the module or call the CLI.

## Before / after workflow
Before: planner hears about a delay by phone and edits a sheet with no reason trail. After: the planner submits the vessel snapshot, the module writes band, reasons, and action to the store, and the shift list is sorted with HOLD items first and a full audit trail.

## ROI formula (formula only; assumptions labelled)
Annual saving = (vessel calls per week x minutes saved per call / 60) x loaded hourly cost of a berth planner x 52.
- Assumption: vessel calls per week = A (operator to supply).
- Assumption: minutes saved per call = B (measured during pilot).
- Assumption: loaded hourly cost = C BHD (operator HR data).
- Assumption: 52 working weeks.
No client savings figure is claimed.

## Pricing (BHD)
Proposed list price: **BHD 1,800** one-time setup and berth data mapping; **BHD 360 per month** per berth planning desk; **BHD 0.9 per vessel call record** above 1,500 records per month.

## Next department to expand
Marine services (tug and pilot scheduling, same vessel call record).

## Deployment plan text
BERTHCLOCK is deployed as an embedded triage service at the Bahrain port operator's berth planning desk. Week 1 maps the vessel call fields and runs shadow mode beside the planning sheet. Week 2 enables decision write-back to the JSON store so every HOLD and REASSIGN carries reasons. Week 3 adds the shift list sorted by band and a sample agreement check with planners. Go-live requires the planning supervisor to confirm that no berth reassignment occurs without a stored record and that the planner keeps the final call.

## Thinking skills (5)
Sequential, Constraint, Systems, Decision, Economic.

## Key insight
A port planning desk needs a single written decision per vessel call with reasons, not a faster spreadsheet, so the value is in the stored record and its audit trail.

## Decision
Deploy a rule-based vessel call triage service that stores band, reasons, and one action per call and leaves the reassignment decision with the planner.

## Risk killed
The risk of a verbal berth change being lost at shift change is killed by forcing every triage decision into the JSON store with a timestamp.

## Status
PASS. Module and tests run on clearly marked synthetic fixtures; JSON store write verified by unit test.
