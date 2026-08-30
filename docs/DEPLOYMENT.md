# Deployment and Studionet plan

## Before deployment

Do not deploy until the repository is public and the evidence files are committed. The contract requires a full 40-character commit that contains the exact fixture bytes.

1. Push the project to `Azaria723/MilestoneDeliveryGate`.
2. Record the full commit SHA containing `evidence/`.
3. Recompute SHA-256 for the three evidence files from the checked-out commit.
4. Deploy `contracts/MilestoneDeliveryGate.py` in GenLayer Studio.
5. Send the new address; deployed schema, source parity and initial state must be checked before writes.

## Positive charter

Sponsor calls `register_charter`:

```text
project_id             MDG-DEMO
milestone_id           M1-EXPORT
grantee                <funded grantee wallet address>
repository_slug        Azaria723/MilestoneDeliveryGate
charter_commit         <full evidence commit>
charter_path           evidence/milestone-charter.txt
charter_sha256         <exact SHA-256>
acceptance_summary     Export, tests, and documentation must all be evidenced.
```

Grantee submits `evidence/delivery-complete.txt`, then any actor may call `assess_delivery`. Expected authoritative assessment: `COMPLETE`, digest and identity matches, `accept_ready=1`. Only sponsor may call `accept_delivery`.

## Negative/revision charter

Create a second charter so the positive terminal state does not contaminate the negative proof. Submit `evidence/delivery-partial.txt`. Expected assessment: `PARTIAL`, `accept_ready=0`; `accept_delivery` must leave state unchanged. Sponsor calls `request_revision`, after which the grantee can submit round 2 as a new record.

Every transaction must be FINALIZED and then checked for GenVM result, consensus result, return value, and authoritative readback.

