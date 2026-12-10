# Cross-run: DN Casefile 001 (refund credit) under our ordering rules

An outside casefile, replayed against the three appraisal states this repository
already uses, to see where the outcomes agree and where the reasoning differs.

Source: [DN Casefile 001](https://decentralised.news/casefiles/refund-credit/v1/index.html),
version 1.0.0, synthetic, NZD. Published fixture:
`https://decentralised.news/casefiles/refund-credit/v1/fixture.json`,
sha256 `b751d44dc6d2bff4f3f5ac71d01f937d1aaf38663ff57b2beffff11a069620f9`.

## Reproduce

Run from this example directory. The fixture is fetched at reproduce time and is
not committed to the repository.

```
cd examples/dn-refund-credit-crossrun
curl -sSLO https://decentralised.news/casefiles/refund-credit/v1/fixture.json
sha256sum -c fixture.sha256
python3 replay.py
```

The script writes `result.json` beside itself and prints one line per event.

## Controls

Two controls show what a balance alone cannot. After fetching the fixture, run
`python3 controls.py`.

- With both credit deliveries removed, the late pending event is the last thing
  that happened: NZ$0 credited, NZ$160 net debited, refund still pending.
- With the second `credit-001` carrying one cent more under the same id, the
  reader records a conflicting posting rather than a repeat, and does not add
  the second amount.

The fixture has no bank statement and no reversal event, so settlement and
reversal handling are outside what it can test.

## Rules applied

- **R1** The balance moves on a credit-posted event only. Approval and pending are
  evidence of intent, never evidence that money moved.
- **R2** An event id already applied is not new evidence. A repeat changes nothing.
- **R3** An event that arrives after a later state is established for the same
  refund is stale. It is recorded. It cannot reverse that state.

## Outcome

All five balances match the casefile: NZ$160 debited, NZ$160, NZ$10, NZ$10, NZ$10.

The difference is in the appraisal, not the arithmetic. Two of the five events are
recorded as **contradicted**, not as harmless no-ops:

| Step | Event | Appraisal | Why |
| --- | --- | --- | --- |
| 4 | repeat `credit-001` | contradicted | asserts a credit the ledger already holds |
| 5 | `pending-late` | contradicted | stale after a posted credit |

A balance check cannot tell a duplicate apart from a second real credit that should
have moved the ledger. Nor can it tell a stale notice apart from a genuine reversal
request. Recording the appraisal keeps that difference available to a later reader.

## Limits

A match on five synthetic events proves the replay is consistent with the casefile.
It does not prove funds moved or that a payment system behaves this way. It does not
prove the rules are complete. Fees, multiple refunds, FX and chargebacks are out of scope, as
they are in the casefile.

Produced by Empire Labs, AAIF working group participant. The rules here are stated
so that a reader can disagree with them, which is the point of publishing the script.
