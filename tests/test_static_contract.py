from pathlib import Path


SOURCE = Path("contracts/MilestoneDeliveryGate.py").read_text(encoding="utf-8")


def test_runner_header_is_pinned_and_source_is_ascii():
    lines = SOURCE.splitlines()
    assert lines[0] == "# v0.2.16"
    assert lines[1] == '# { "Depends": "py-genlayer:1jb45aa8ynh2a9c9xn3b7qqh8sm5q93hwfp7jqmwsfhh8jpz09h6" }'
    SOURCE.encode("ascii")


def test_canonical_urls_are_derived_not_submitted():
    assert "https://raw.githubusercontent.com/" in SOURCE
    assert "gl.nondet.web.get(charter_url)" in SOURCE
    assert "gl.nondet.web.get(delivery_url)" in SOURCE


def test_acceptance_binds_digest_identity_and_semantics():
    assert 'verdict == "COMPLETE"' in SOURCE
    assert 'str(result.get("charter_digest", "NOT_CHECKED")) == "MATCH"' in SOURCE
    assert 'str(result.get("delivery_digest", "NOT_CHECKED")) == "MATCH"' in SOURCE
    assert 'str(result.get("identity", "NOT_CHECKED")) == "MATCH"' in SOURCE


def test_revision_is_append_only_and_no_custody_claim_exists():
    assert "round_number = self.charter_rounds" in SOURCE
    assert "self.delivery_count = delivery_id + u256(1)" in SOURCE
    assert "payable" not in SOURCE
    assert "emit_transfer" not in SOURCE

