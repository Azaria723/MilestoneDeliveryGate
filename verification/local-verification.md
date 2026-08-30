# Local verification ledger

Date: 2026-08-30

| Check | Command | Observed result |
| --- | --- | --- |
| Python syntax | `python -m py_compile contracts\MilestoneDeliveryGate.py` | Passed |
| Direct Mode | `python -m pytest tests -q -p no:cacheprovider` | 11 passed |
| GenVM lint/schema | `genvm-lint check contracts\MilestoneDeliveryGate.py` | Lint and validation passed; 8 methods |
| ASCII source | Static test encodes source as ASCII | Passed |

Direct Mode uses strict mocks and pickling checks. The Windows-only `tests/conftest.py` works around an upstream temporary-file unlink limitation in the test loader; it does not alter contract behavior.

Covered: complete acceptance, sponsor-only finalization, partial/revision flow, append-only round history, exact identity mismatch, digest mismatch, HTTP outage, unknown model enum, invalid role/path, and state-unchanged assertions.

