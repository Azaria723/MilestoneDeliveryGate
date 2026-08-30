# Contract design notes

## Problem boundary

`MilestoneDeliveryGate` answers one question: does an immutable delivery record evidence every material criterion in an immutable milestone charter?

It does not reuse the `ConsentPurposeBoundary` object model. There is no consent capsule, proposed processing purpose, authorization token, deactivation, or consumption. The distinct objects are a sponsor-owned charter and append-only grantee delivery rounds. The terminal action is sponsor acceptance or a revision request.

## Design decisions learned from the shared playbook

1. Source authority is registered as a repository slug, while URLs are derived inside the contract.
2. Full Git commits, bounded paths, SHA-256, and exact project/milestone markers bind the evidence to the assessed object.
3. Validators fetch both sources; claimant summaries are explicitly labeled non-authoritative in the prompt.
4. The verdict surface is closed: `COMPLETE`, `PARTIAL`, `OUT_OF_SCOPE`, `UNRESOLVED`.
5. Consequence is deterministic: only `COMPLETE + two digest matches + identity match` sets `accept_ready=1`.
6. Transport/model uncertainty is `UNRESOLVED`, never silently converted to `PARTIAL` or rejection.
7. Revision creates a new record and round number; it never overwrites the prior assessment.
8. Every rejected role/state/path call is tested for unchanged authoritative state.

## Direct security coverage

| Case | Proven behavior |
| --- | --- |
| Complete delivery | Accept-ready, sponsor acceptance closes charter |
| Unauthorized acceptance | `SPONSOR_ONLY`, state unchanged |
| Partial delivery | Not accept-ready; revision required |
| Revision | New delivery ID and incremented round; old record retained |
| Digest tampering | `UNRESOLVED`, no LLM consequence |
| Identity mismatch | `UNRESOLVED`, acceptance blocked |
| HTTP outage | `UNRESOLVED`, not misclassified as failure |
| Unknown model enum | Normalized to `UNRESOLVED` |
| Invalid role/path | Rejected before mutation |

## Submission gates

- Local lint/tests/validation: complete.
- Public repository and full fixture commit: complete.
- Studio deployment/source parity: exact SHA-256 match at `0x788cA21C916358e6A7cbBE8C1249db095909a1Af`.
- Studionet positive lifecycle: `COMPLETE -> sponsor acceptance -> closed` passed.
- Studionet negative/remediation lifecycle: `PARTIAL -> acceptance blocked -> revision round 2 -> COMPLETE -> closed` passed.
- Transaction/readback ledger: 13 finalized lifecycle transactions recorded; deployment hash remains explicitly unknown rather than fabricated.
