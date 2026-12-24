"""CLI for the Day 2 Track 4 simulated deployments."""
from __future__ import annotations

import argparse
import json
import os

from . import atelierflow, berthclock, welltriage
from .store import DecisionStore

MODULES = {"welltriage": welltriage, "berthclock": berthclock, "atelierflow": atelierflow}


def _load(value: str):
    if value.startswith("@"):
        with open(value[1:], encoding="utf-8") as handle:
            return json.load(handle)
    if os.path.exists(value):
        with open(value, encoding="utf-8") as handle:
            return json.load(handle)
    return json.loads(value)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="t4d2.cli")
    sub = parser.add_subparsers(dest="command", required=True)
    for name in MODULES:
        node = sub.add_parser(name)
        node.add_argument("--record", required=True)
        node.add_argument("--store", default="data/decisions.json")
    roi = sub.add_parser("roi")
    roi.add_argument("product", choices=tuple(MODULES))
    roi.add_argument("--assumptions", required=True)
    args = parser.parse_args(argv)
    try:
        if args.command == "roi":
            result = MODULES[args.product].compute_roi(_load(args.assumptions))
        else:
            result = MODULES[args.command].decide(_load(args.record))
            DecisionStore(args.store).append(result)
    except (ValueError, OSError, json.JSONDecodeError) as exc:
        print(json.dumps({"error": str(exc)}))
        return 2
    print(json.dumps(result, indent=2))
    return 0
