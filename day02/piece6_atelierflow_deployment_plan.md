# Piece 6 Deployment Plan: ATELIERFLOW

- **Name:** ATELIERFLOW
- **Track / Piece:** Track 4 (FDAIPM), Day 2 (2026-12-21), Piece 6
- **Archetype client:** Monaco fashion house (atelier production desk)
- **Industry:** Fashion
- **Country:** Monaco
- **Dataset used:** none (rule-based sample and production triage; no public dataset applies). Test fixtures are clearly marked synthetic.

## Current stack
Atelier order book on paper cards and a spreadsheet; sample approvals by email and in-person fittings; no shared status record across pattern room and workshop.

## Pain
Sample requests and production holds are tracked by memory and email. A late fabric delivery or a failed fitting is found when the garment is already cut, and the workshop loses hours on pieces that must wait. The atelier needs one triage record per order with a clear next action and reason.

## AI deployed
A deterministic rule-based atelier order triage module (`t4d2/atelierflow.py`). It takes one order record with fit approval status, fabric arrival days late, production hours remaining, and event deadline days; applies threshold rules; returns a priority band (URGENT, WATCH, ON_TRACK), reasons, and one action (escalate fitting, hold cutting, release to atelier). Writes the decision to the JSON store. Synthetic fixtures carry `synthetic: true`.

## Integration approach
Embedded Python module and CLI. The atelier coordinator sends a JSON order record, the module writes the decision to the file-backed JSON store (`store.py`) keyed by order id, and the coordinator can read the stored queue. No external system is required.

## Before / after workflow
Before: coordinator reads email and cards, calls the workshop, writes a note. After: coordinator submits the order snapshot, the module stores band, reasons, and action, and the daily atelier list shows URGENT orders first with a reason trail.

## ROI formula (formula only; assumptions labelled)
Annual saving = (orders reviewed per week x minutes saved per order / 60) x loaded hourly cost of an atelier coordinator x 52.
- Assumption: orders reviewed per week = A (house to supply).
- Assumption: minutes saved per order = B (measured during pilot).
- Assumption: loaded hourly cost = C EUR (house HR data).
- Assumption: 52 working weeks.
No client savings figure is claimed.

## Pricing (EUR)
Proposed list price: **EUR 2,600** one-time setup and atelier data mapping; **EUR 500 per month** per atelier desk; **EUR 1.2 per triaged order** above 1,200 orders per month.

## Next department to expand
Retail flagship (same order and delivery status record).

## Deployment plan text
ATELIERFLOW is deployed as an embedded triage service at the Monaco fashion house's atelier production desk. Week 1 confirms order fields and runs shadow mode beside the cards and spreadsheet. Week 2 enables decision write-back to the JSON store so every URGENT band has reasons. Week 3 adds the URGENT-first daily list and a sample agreement check with the coordinator. Go-live requires the atelier manager to confirm that no cutting is held or released automatically and that every stored reason is readable.

## Thinking skills (5)
Empathy, Constraint, Sequential, Decision, Economic.

## Key insight
A small atelier will not adopt production software it cannot read, so the deployment must give the coordinator one plain band, one reason list, and one next action per order.

## Decision
Deploy a rule-based order triage service with a stored decision per order and keep every hold and escalation decision with the coordinator.

## Risk killed
The risk of a late fitting or fabric delay being missed until cutting is killed by storing an URGENT band with reasons and a deadline field on every order record.

## Status
PASS. Module and tests run on clearly marked synthetic fixtures; JSON store write verified by unit test.
