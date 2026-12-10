#!/usr/bin/env python3
"""Two controls on the DN cross-run: what a balance alone cannot show.

Run after fetching fixture.json into this directory (see README).

Control 1 removes both credit deliveries, so the late pending event is the last
thing that happened. The balance should show no credit at all.

Control 2 keeps the second credit-001 delivery but changes its amount by one
cent under the same id. A reader keyed on id alone would treat that as a repeat.
The correct behaviour is to record a conflicting posting and not add it.
"""
from __future__ import annotations

import copy
import json
import pathlib

from replay import replay

HERE = pathlib.Path(__file__).resolve().parent


def render(label: str, rows: list[dict]) -> None:
    last = rows[-1]
    print(f"{label}: credited={last['credited_minor']} net_debit={last['net_debit_minor']}")
    for row in rows:
        if row["appraisal"] == "contradicted":
            print(f"  step {row['step']} {row['event_id']}: {row['note']}")


def main() -> int:
    fixture = json.loads((HERE / "fixture.json").read_text(encoding="utf-8"))

    without_credits = copy.deepcopy(fixture)
    without_credits["events"] = [e for e in without_credits["events"] if e["type"] != "credit_posted"]
    render("no credits", replay(without_credits))

    conflicting = copy.deepcopy(fixture)
    seen = 0
    for event in conflicting["events"]:
        if event["id"] == "credit-001" and event["type"] == "credit_posted":
            seen += 1
            if seen == 2:
                event["amountMinor"] = event.get("amountMinor", 0) + 1
    render("conflicting credit", replay(conflicting))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
