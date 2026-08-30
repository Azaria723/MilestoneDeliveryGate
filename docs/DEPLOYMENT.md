# Deployment and Studionet plan

## Before deployment

Do not deploy until the repository is public and the evidence files are committed. The contract requires a full 40-character commit that contains the exact fixture bytes.

1. Public repository: `Azaria723/MilestoneDeliveryGate`.
2. Pinned evidence commit: `0fb20d1019b6a1a96113849b93a19810090716a3`.
3. Verified evidence digests are listed below.
4. Deploy `contracts/MilestoneDeliveryGate.py` in GenLayer Studio.
5. Send the new address; deployed schema, source parity and initial state must be checked before writes.

| File | SHA-256 |
| --- | --- |
| `evidence/milestone-charter.txt` | `aef3c923cab2d0e5f815da680da1080653ab4f95ca9e524480c129b0959299a3` |
| `evidence/delivery-complete.txt` | `d53ed49b28332e147aa9c7d194c510437486ce1139bd66f384e039b5f670ba9f` |
| `evidence/delivery-partial.txt` | `4956d51bde2a3ee93e27253e196a61f62e7e638c19ef62605031c94a953f51fd` |

Reviewed contract source SHA-256: `26a0e53f4f04e24a792d178439a245cc478221e0e220df07f475ea3129e6b5ba`.

## Positive charter

Sponsor calls `register_charter`:

```text
project_id             MDG-DEMO
milestone_id           M1-EXPORT
grantee                <funded grantee wallet address>
repository_slug        Azaria723/MilestoneDeliveryGate
charter_commit         0fb20d1019b6a1a96113849b93a19810090716a3
charter_path           evidence/milestone-charter.txt
charter_sha256         aef3c923cab2d0e5f815da680da1080653ab4f95ca9e524480c129b0959299a3
acceptance_summary     Export, tests, and documentation must all be evidenced.
```

Grantee submits `evidence/delivery-complete.txt`, then any actor may call `assess_delivery`. Expected authoritative assessment: `COMPLETE`, digest and identity matches, `accept_ready=1`. Only sponsor may call `accept_delivery`.

## Negative/revision charter

Create a second charter so the positive terminal state does not contaminate the negative proof. Submit `evidence/delivery-partial.txt`. Expected assessment: `PARTIAL`, `accept_ready=0`; `accept_delivery` must leave state unchanged. Sponsor calls `request_revision`, after which the grantee can submit round 2 as a new record.

Every transaction must be FINALIZED and then checked for GenVM result, consensus result, return value, and authoritative readback.
