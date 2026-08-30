# Studionet verification ledger

Status: **PASSED**

Test date: 2026-08-30

Network: GenLayer Studionet, chain ID `61999`
Contract: [`0x788cA21C916358e6A7cbBE8C1249db095909a1Af`](https://explorer-studio.genlayer.com/address/0x788cA21C916358e6A7cbBE8C1249db095909a1Af)

## Deployment identity

| Field | Observed value |
| --- | --- |
| Contract address | `0x788cA21C916358e6A7cbBE8C1249db095909a1Af` |
| Deployment transaction | Not returned by the SDK inspection; intentionally not guessed |
| Sponsor | `0x67A1A08Fc4cf7D05c859d0d3D8398a3A30B1677e` |
| Grantee | `0x7C87B10a3d43F3b3551414401F8b26B9F662bAB5` |
| Reviewed source SHA-256 | `26a0e53f4f04e24a792d178439a245cc478221e0e220df07f475ea3129e6b5ba` |
| Deployed source SHA-256 | `26a0e53f4f04e24a792d178439a245cc478221e0e220df07f475ea3129e6b5ba` |
| Source parity | `true` |
| Evidence commit | `0fb20d1019b6a1a96113849b93a19810090716a3` |
| Initial state | `{"charter_count":0,"delivery_count":0}` |
| Final state | `{"charter_count":2,"delivery_count":3}` |

The SDK fetched the deployed source through `gen_getContractCode`, SHA-256 hashed the returned text, and matched it to the reviewed local source before any lifecycle write.

## Canonical fixtures

| Fixture | SHA-256 | Public source |
| --- | --- | --- |
| Charter | `aef3c923cab2d0e5f815da680da1080653ab4f95ca9e524480c129b0959299a3` | [`milestone-charter.txt`](https://raw.githubusercontent.com/Azaria723/MilestoneDeliveryGate/0fb20d1019b6a1a96113849b93a19810090716a3/evidence/milestone-charter.txt) |
| Complete delivery | `d53ed49b28332e147aa9c7d194c510437486ce1139bd66f384e039b5f670ba9f` | [`delivery-complete.txt`](https://raw.githubusercontent.com/Azaria723/MilestoneDeliveryGate/0fb20d1019b6a1a96113849b93a19810090716a3/evidence/delivery-complete.txt) |
| Partial delivery | `4956d51bde2a3ee93e27253e196a61f62e7e638c19ef62605031c94a953f51fd` | [`delivery-partial.txt`](https://raw.githubusercontent.com/Azaria723/MilestoneDeliveryGate/0fb20d1019b6a1a96113849b93a19810090716a3/evidence/delivery-partial.txt) |

All raw files were downloaded after the first push and matched local bytes and digests exactly.

## Positive lifecycle: complete delivery

| Step | Actor | Method | Transaction | Authoritative readback |
| --- | --- | --- | --- | --- |
| LIVE-P01 | Sponsor | `register_charter` | `0x23dfe4c6e988bba2208f8c57db5d66fd87bfcf8d0b030839290cd1fd1f147f60` | Charter `0`, active, exact repo/commit/path/digest, round count `0` |
| LIVE-P02 | Grantee | `submit_delivery` | `0x906e4848fb026c309b9909f5ce8337de07ebac02e6e07bce924d04cac81f2f4c` | Delivery `0`, round `1`, status `0` |
| LIVE-P03 | Grantee | `assess_delivery` | `0x8bdd827fbc50b7871b1d7c119ef37f74dbf3a22d2011dd1fa122447dad6d41a7` | `COMPLETE`; charter digest `MATCH`; delivery digest `MATCH`; identity `MATCH`; `accept_ready=1`; status `1` |
| LIVE-P04 | Grantee (wrong actor) | `accept_delivery` | `0xf67f6a98d78b996f0ac7bdbce60d1dec122bdc35530ce8c413a8f18e68fc779d` | Exact delivery JSON unchanged; status remained `1` |
| LIVE-P05 | Sponsor | `accept_delivery` | `0x5a639c04163cf6bb195617e728d0d601d2ca1f38d431486ef1e39d81d6e06f2e` | Delivery status `2`; charter active `0`; round count `1` |

## Negative lifecycle and remediation

This branch proves a semantic policy rejection rather than an unavailable or malformed source. The charter, delivery digest, and identity all matched, but the document explicitly omitted two material criteria.

| Step | Actor | Method | Transaction | Authoritative readback |
| --- | --- | --- | --- | --- |
| LIVE-N01 | Sponsor | `register_charter` | `0xebcc4bd5043a8ca77ab35a69fe6ee3c78e69b10c271876cf8a038ca6cf65d25a` | Separate active charter `1` |
| LIVE-N02 | Grantee | `submit_delivery` partial fixture | `0x3a3ddaf42d4ec13045280776bea144c0f2d055568d276701bd72f93b2b743b67` | Delivery `1`, round `1`, status `0` |
| LIVE-N03 | Grantee | `assess_delivery` | `0xb5eb93a0b9659dd14c63e2ddf6cd2437f1ac1067c4a2dd12e08381b93dac0b82` | `PARTIAL`; both digests `MATCH`; identity `MATCH`; `accept_ready=0`; status `1` |
| LIVE-N04 | Sponsor | `accept_delivery` | `0x7227f988bcf0ffd0dbbeeb587e62a5d9f72aad7b4da746061c43b943cd65851f` | Exact delivery JSON unchanged; acceptance blocked |
| LIVE-N05 | Sponsor | `request_revision` | `0x10c063a6b983d38cbaa3c6a257a05e41fb312fc0cf229924e5232300fe8364df` | Delivery `1` status `3` |
| LIVE-N06 | Grantee | `submit_delivery` complete revision | `0x64309460a248815feb9a2962b1fd230491d6071f7bd5f1aceb50a928e7d8f694` | New delivery `2`, round `2`, status `0`; old record retained |
| LIVE-N07 | Grantee | `assess_delivery` | `0x353af35e55567c773b09834f910846f051cfa5a2312e2e140a9f265d4f15c4b9` | Delivery `2` `COMPLETE`, `accept_ready=1` |
| LIVE-N08 | Sponsor | `accept_delivery` | `0x3befba6b462408dba4e9fd62298d29b8f173b4c71b37694ca587d57c52d92008` | Delivery `2` status `2`; charter `1` active `0`; round count `2`; delivery `1` remains `PARTIAL/status=3` |

## What this live run proves

- The deployed source exactly matches the reviewed source.
- Validators fetched commit-pinned public evidence and agreed on consequential verdict data.
- Valid evidence can produce both `COMPLETE` and `PARTIAL`; the negative result was not caused by a failed fetch.
- Wrong actor and policy-blocked acceptance transactions finalized without changing authoritative state.
- Revision is append-only: the partial round remains auditable and the corrected round has a distinct ID.
- A successful revision can be reassessed and accepted without rewriting the failed round.

## Honest limitations

- The SDK inspection did not expose the deployment transaction hash, so this ledger does not invent one.
- Studionet fixtures are synthetic and demonstrate lifecycle behavior; they are not evidence of a real grant delivery.
- Digest mismatch, wrong identity, outage, invalid enum, role, and path cases are exercised against the actual contract in Direct Mode; they were not repeated as live writes in this run.
- There is no custody or payout to test.
