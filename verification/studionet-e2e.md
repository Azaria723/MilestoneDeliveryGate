# Studionet E2E ledger

Status: **NOT RUN — awaiting deployment**

No transaction hash, address, return value, or live verdict is claimed in this file yet.

## Deployment identity

| Field | Value |
| --- | --- |
| Network | GenLayer Studionet |
| Contract address | PENDING |
| Deployment transaction | PENDING |
| Deployer/sponsor | PENDING |
| Reviewed source SHA-256 | `26a0e53f4f04e24a792d178439a245cc478221e0e220df07f475ea3129e6b5ba` |
| Deployed source parity | NOT CHECKED |
| Evidence commit | `0fb20d1019b6a1a96113849b93a19810090716a3` |

Public raw retrieval was verified byte-for-byte for the charter, complete delivery, and partial delivery fixtures before deployment. This is source availability proof, not on-chain execution proof.

## Planned cases

| Case | Actor | Method | Expected readback | Live result |
| --- | --- | --- | --- | --- |
| E2E-01 | Sponsor | `register_charter` | Active charter, round 0 | NOT RUN |
| E2E-02 | Grantee | `submit_delivery` complete fixture | Pending round 1 | NOT RUN |
| E2E-03 | Any funded actor | `assess_delivery` | `COMPLETE`, matches, accept-ready | NOT RUN |
| E2E-04 | Wrong actor | `accept_delivery` | State unchanged | NOT RUN |
| E2E-05 | Sponsor | `accept_delivery` | Accepted, charter closed | NOT RUN |
| E2E-06 | Sponsor/grantee | New charter + partial fixture | Pending round 1 | NOT RUN |
| E2E-07 | Any funded actor | `assess_delivery` | `PARTIAL`, not accept-ready | NOT RUN |
| E2E-08 | Sponsor | `accept_delivery` then `request_revision` | Accept blocked; revision requested | NOT RUN |
| E2E-09 | Grantee | submit second round | Old round retained, round count 2 | NOT RUN |
