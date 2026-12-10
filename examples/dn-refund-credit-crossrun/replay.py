#!/usr/bin/env python3
"""Cross-run of DN Casefile 001 (refund credit) under the Evidence Record ordering rules.

Input: the published fixture at
  https://decentralised.news/casefiles/refund-credit/v1/fixture.json
Pinned copy: fixture.json in this directory, sha256 recorded in RESULT.md.

Three rules, stated here so a reader can disagree with them:

R1 Ledger movement happens on a credit-posted event only. An approval or a pending
   notice is evidence of intent, never evidence that money moved.
R2 An event id that has already been applied is not new evidence. A repeat credits
   nothing and changes no state.
R3 An event that arrives after a later state has been established for the same
   refund is stale. It is recorded, and it cannot reverse the established state.

Each event is appraised against the claim "this event changes the refunded balance":
supported, contradicted, or unresolvable in our three-state vocabulary. A supported
appraisal that moves no money is labelled intent-only, which is the distinction the
casefile is making.
"""
from __future__ import annotations

import hashlib
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent


def sha256(path: pathlib.Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def replay(fixture: dict) -> list[dict]:
    charged = fixture["chargedMinor"]
    credited = 0
    applied: set[str] = set()
    amounts: dict[str, int] = {}
    posted = False
    rows = []
    for index, event in enumerate(fixture["events"], start=1):
        kind = event["type"]
        amount = event.get("amountMinor", 0)
        if event["id"] in applied and kind == "credit_posted":
            prior = amounts.get(event["id"])
            if prior is not None and prior != amount:
                appraisal, note = "contradicted", "same id with a different amount; conflicting posting, not a repeat"
            else:
                appraisal, note = "contradicted", "repeat of an applied id; the ledger already holds this credit"
        elif kind == "credit_posted":
            applied.add(event["id"])
            amounts[event["id"]] = amount
            credited += amount
            posted = True
            appraisal, note = "supported", "credit posted; ledger moves"
        elif kind == "approved":
            applied.add(event["id"])
            appraisal, note = "supported", "intent recorded; no ledger movement"
        elif kind == "pending":
            applied.add(event["id"])
            if posted:
                appraisal, note = "contradicted", "stale after a posted credit; cannot reverse established state"
            else:
                appraisal, note = "supported", "pending status recorded; no ledger movement"
        else:
            applied.add(event["id"])
            appraisal, note = "unresolvable", "event type not covered by these rules"
        rows.append({
            "step": index,
            "event_id": event["id"],
            "type": kind,
            "appraisal": appraisal,
            "credited_minor": credited,
            "net_debit_minor": charged - credited,
            "note": note,
        })
    return rows


def main() -> int:
    path = HERE / "fixture.json"
    fixture = json.loads(path.read_text(encoding="utf-8"))
    rows = replay(fixture)
    expected = fixture["expected"]
    matches = []
    for row, want in zip(rows, expected):
        matches.append({
            "step": row["step"],
            "credited_match": row["credited_minor"] == want["creditedMinor"],
            "net_debit_match": row["net_debit_minor"] == want["netDebitMinor"],
        })
    out = {
        "casefile": fixture["id"],
        "version": fixture["version"],
        "fixture_sha256": sha256(path),
        "currency": fixture["currency"],
        "rules": ["R1 credit-only movement", "R2 idempotent by event id", "R3 stale ordering"],
        "rows": rows,
        "comparison": matches,
        "all_states_match": all(m["credited_match"] and m["net_debit_match"] for m in matches),
    }
    (HERE / "result.json").write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    for row in rows:
        print(f"{row['step']} {row['event_id']:<12} {row['type']:<14} {row['appraisal']:<12} "
              f"credited={row['credited_minor']:>6} net_debit={row['net_debit_minor']:>6}  {row['note']}")
    print("states match casefile:", out["all_states_match"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
