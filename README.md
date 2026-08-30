# MilestoneDeliveryGate

`MilestoneDeliveryGate` is a standalone GenLayer Intelligent Contract for assessing an immutable delivery record against an immutable milestone acceptance charter.

It solves a narrow trust problem: a sponsor and grantee can agree on the identity and criteria of a milestone, but a normal deterministic contract cannot read prose evidence and decide whether all material criteria are actually evidenced. GenLayer validators independently fetch both pinned documents, verify their bytes and identity markers, and reach semantic consensus over a closed verdict surface.

## Scope and non-claims

The contract determines whether the submitted delivery record is `COMPLETE`, `PARTIAL`, `OUT_OF_SCOPE`, or `UNRESOLVED` relative to the registered charter.

It does **not** prove that undocumented work exists, audit source code, guarantee product quality, enforce a legal contract, hold GEN, or pay a grantee. The included evidence is an explicitly synthetic Studionet fixture, not a real grant delivery.

## Why GenLayer

SHA-256 and identity checks are deterministic. The consequential missing primitive is interpreting whether prose evidence covers every material acceptance criterion. Validators fetch the documents themselves and compare the semantic verdict through GenLayer consensus; the claimant's summary is never authoritative.

## Lifecycle

```text
sponsor registers immutable charter
              |
              v
grantee submits immutable delivery round (PENDING)
              |
              v
validators assess COMPLETE / PARTIAL / OUT_OF_SCOPE / UNRESOLVED
              |
      +-------+---------+
      |                 |
 COMPLETE          other verdict
      |                 |
sponsor accepts    sponsor requests revision
charter closes     new append-only round may be submitted
```

Status codes are `0=PENDING`, `1=ASSESSED`, `2=ACCEPTED`, and `3=REVISION_REQUESTED`.

## Evidence policy

- Repository is registered once as an exact `owner/repository` slug.
- Both URLs are derived by the contract as raw GitHub URLs; callers cannot submit arbitrary hosts.
- Every revision is a full 40-character Git commit.
- Paths reject traversal, fragments, query strings, credentials, ports, and encoded separator tricks.
- Each fetched body is bounded to 24,000 bytes and SHA-256 checked.
- Both bodies must contain exact `PROJECT_ID: ...` and `MILESTONE_ID: ...` markers.
- Missing, changed, malformed, or unavailable sources produce `UNRESOLVED` and never become accept-ready.

## Consensus binding matrix

| Field | Source | Validator check | Consequence |
| --- | --- | --- | --- |
| Repository/revision/path | Registered calldata | URL derived by contract | Selects canonical bytes |
| Charter and delivery SHA-256 | Fetched bytes | Exact recomputation | Any mismatch blocks acceptance |
| Project and milestone identity | Both fetched documents | Exact marker match | Any mismatch blocks assessment |
| Verdict | Independent semantic assessment | Strict equality consensus, closed enum | Only `COMPLETE` can be accept-ready |
| `accept_ready` | Deterministically derived | Verdict + both digests + identity | Gates sponsor acceptance |

## Contract API

Write methods:

- `register_charter(...)`
- `submit_delivery(...)`
- `assess_delivery(delivery_id)`
- `accept_delivery(delivery_id)`
- `request_revision(delivery_id)`

Views:

- `get_counts()`
- `get_charter(charter_id)`
- `get_delivery(delivery_id)`

## Local verification

```powershell
$env:PYTHONUTF8='1'
python -m py_compile contracts\MilestoneDeliveryGate.py
python -m pytest tests -q -p no:cacheprovider
genvm-lint check contracts\MilestoneDeliveryGate.py
```

Observed on 2026-08-30:

- Direct Mode: `11 passed`.
- GenVM lint: passed.
- GenVM validation: passed, 8 methods (`3 view`, `5 write`).
- Python compile and ASCII scan: passed.

See [local verification](verification/local-verification.md) and the [Studionet transaction/readback ledger](verification/studionet-verification.md).

Pinned public fixture commit: `0fb20d1019b6a1a96113849b93a19810090716a3`. All three raw files at this commit were downloaded after push and matched the local bytes and recorded SHA-256 values exactly.

Live Studionet contract: [`0x788cA21C916358e6A7cbBE8C1249db095909a1Af`](https://explorer-studio.genlayer.com/address/0x788cA21C916358e6A7cbBE8C1249db095909a1Af). Deployed-source SHA-256 parity is exact. The live run completed a `COMPLETE` acceptance branch and a `PARTIAL -> blocked acceptance -> revision -> COMPLETE` recovery branch, including wrong-actor and no-mutation readbacks.

## Judge walkthrough after deployment

1. Read `get_counts()` and confirm zero initial records.
2. Register the charter with the sponsor wallet and submit `delivery-complete.txt` with the grantee wallet.
3. Assess and read back `COMPLETE`, both digests `MATCH`, identity `MATCH`, and `accept_ready=1`.
4. Show a non-sponsor cannot accept without state mutation; then accept with the sponsor and verify the charter closes.
5. On a separate charter, submit `delivery-partial.txt`; assess `PARTIAL`, prove acceptance is blocked, request revision, and submit a second immutable round.

## Known limitations

- GitHub availability and model consensus can make a round `UNRESOLVED`; the contract deliberately fails closed.
- This primitive evaluates the submitted records, not an entire repository or deployed application.
- There is no custody or automatic payout.
- The deployment transaction hash was not returned by the SDK inspection and is therefore not claimed; the exact address, source hash parity, lifecycle transaction hashes, and authoritative readbacks are recorded.
