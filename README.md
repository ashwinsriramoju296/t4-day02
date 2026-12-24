# t4-day02: Track 4, Day 2 (2026-12-21) (FDAIPM)

Day 2 catch-up. Three simulated client deployments for three industries and three countries: Oil (Kuwait), Shipping / Ports (Bahrain), Fashion (Monaco). No archetype+industry+country combination repeats an earlier deployment. All three deployments are rule-based services and use no dataset; their test records are synthetic fixtures marked `"synthetic": true`.

| Piece | Deployment | Archetype client (simulated) | Industry | Country | Dataset | Prototype |
|---|---|---|---|---|---|---|
| 4 | WELLTRIAGE | Kuwait oil field operator | Oil | Kuwait | none (rules; synthetic fixture) | `t4d2/welltriage.py` |
| 5 | BERTHCLOCK | Bahrain port operator | Shipping / Ports | Bahrain | none (rules; synthetic fixture) | `t4d2/berthclock.py` |
| 6 | ATELIERFLOW | Monaco fashion atelier | Fashion | Monaco | none (rules; synthetic fixture) | `t4d2/atelierflow.py` |

Deployment plans (Archetype client, Industry, Country, Current stack, Pain, AI deployed, Dataset used, Integration approach, Before/after workflow, ROI formula with stated assumptions, Pricing, Next department, plan text, thinking skills, key insight, decision, risk killed, status): `day02/piece4_welltriage_deployment_plan.md`, `day02/piece5_berthclock_deployment_plan.md`, `day02/piece6_atelierflow_deployment_plan.md`.

## What is real and what is not
- No real client is named. Every deployment is labelled simulated and every archetype is sector-only.
- WELLTRIAGE, BERTHCLOCK and ATELIERFLOW use no dataset. They are deterministic rule services, not trained models.
- Their test inputs are synthetic fixtures in `tests/fixtures/`, each marked `"synthetic": true`. The modules reject any record that is not marked synthetic.
- ROI is a formula only. Assumptions are named inputs, not claimed client numbers. No client figure appears here.
- Prices are proposed list prices for these deployment plans, not observed market prices.

## Layout
```
t4d2/__init__.py
t4d2/store.py          JSON decision store (atomic append, event ids, UTC time)
t4d2/welltriage.py     WELLTRIAGE (Kuwait oil field operator, rules)
t4d2/berthclock.py     BERTHCLOCK (Bahrain port operator, rules)
t4d2/atelierflow.py    ATELIERFLOW (Monaco fashion atelier, rules)
t4d2/cli.py            CLI: welltriage, berthclock, atelierflow, roi
tests/                 unittest suite (24 tests) + synthetic fixtures
scripts/fetch_datasets.py  reference fetcher (this repo commits no dataset slice)
data/MANIFEST.md       no dataset slice committed
day02/                 one deployment plan per deployment
```

## Run
```
cd t4-day02
python3 -m unittest discover -s tests -t . -v
python3 -m t4d2.cli welltriage --record @tests/fixtures/welltriage_synthetic.json --store data/decisions.json
python3 -m t4d2.cli berthclock --record @tests/fixtures/berthclock_synthetic.json --store data/decisions.json
python3 -m t4d2.cli atelierflow --record @tests/fixtures/atelierflow_synthetic.json --store data/decisions.json
python3 -m t4d2.cli roi welltriage --assumptions '{"planning_hours_saved_per_week":4,"weeks_per_year":52,"loaded_hourly_cost_kwd":18}'
```
Python 3.12, standard library only. No install step.

## Test result (real output, run 2026-12-24)
```
$ python3 -m unittest discover -s tests -t . 
Ran 24 tests in 0.016s

OK
```

## Hosted live link
BLOCKED-TOOL: no hosting provider or deploy credential is available in this run, so no live hosted link exists. The repo is the working artifact: `https://github.com/ashwinsriramoju296/t4-day02`. Each deployment runs as a service module and CLI that takes one client record and writes the decision back to a JSON store.

## BLOCKED-TOOL
- Hosted live link: no hosting provider or deploy credential in this run.
