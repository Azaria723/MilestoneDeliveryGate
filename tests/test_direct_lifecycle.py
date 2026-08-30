import hashlib
import json


REPO = "Azaria723/MilestoneDeliveryGate"
CHARTER_COMMIT = "a" * 40
DELIVERY_COMMIT = "b" * 40
CHARTER_PATH = "evidence/milestone-charter.txt"
DELIVERY_PATH = "evidence/delivery.txt"
CHARTER = (
    b"PROJECT_ID: MDG-DEMO\nMILESTONE_ID: M1-EXPORT\n"
    b"Acceptance requires a JSON export command, positive and invalid-path tests, and exact user documentation."
)
COMPLETE = (
    b"PROJECT_ID: MDG-DEMO\nMILESTONE_ID: M1-EXPORT\n"
    b"Implemented JSON export, positive and invalid-path tests, and exact user documentation."
)
PARTIAL = (
    b"PROJECT_ID: MDG-DEMO\nMILESTONE_ID: M1-EXPORT\n"
    b"Implemented JSON export. Invalid-path test and documentation are not delivered."
)


def sha(body):
    return hashlib.sha256(body).hexdigest()


def deploy(direct_vm, direct_deploy, sponsor):
    direct_vm.strict_mocks = True
    direct_vm.check_pickling = True
    with direct_vm.prank(sponsor):
        return direct_deploy("contracts/MilestoneDeliveryGate.py")


def register(direct_vm, contract, sponsor, grantee):
    with direct_vm.prank(sponsor):
        result = contract.register_charter(
            "MDG-DEMO", "M1-EXPORT", "0x" + grantee.hex(), REPO, CHARTER_COMMIT,
            CHARTER_PATH, sha(CHARTER), "Export, tests, and documentation must all be evidenced.",
        )
    assert result == 0


def submit(direct_vm, contract, grantee, body, delivery_id=0):
    with direct_vm.prank(grantee):
        result = contract.submit_delivery(
            0, DELIVERY_COMMIT, DELIVERY_PATH, sha(body),
            "The delivery record, rather than this claim, is authoritative.",
        )
    assert result == delivery_id


def mock_sources(direct_vm, delivery_body, charter_body=CHARTER, charter_status=200, delivery_status=200):
    direct_vm.mock_web(
        r"https://raw\.githubusercontent\.com/Azaria723/MilestoneDeliveryGate/a{40}/evidence/milestone-charter\.txt$",
        {"status": charter_status, "body": charter_body},
    )
    direct_vm.mock_web(
        r"https://raw\.githubusercontent\.com/Azaria723/MilestoneDeliveryGate/b{40}/evidence/delivery\.txt$",
        {"status": delivery_status, "body": delivery_body},
    )


def delivery(contract, delivery_id=0):
    return json.loads(contract.get_delivery(delivery_id))


def test_complete_delivery_can_only_be_accepted_by_sponsor(direct_vm, direct_deploy, direct_alice, direct_bob, direct_charlie):
    contract = deploy(direct_vm, direct_deploy, direct_alice)
    register(direct_vm, contract, direct_alice, direct_bob)
    submit(direct_vm, contract, direct_bob, COMPLETE)
    mock_sources(direct_vm, COMPLETE)
    direct_vm.mock_llm(r"Assess a milestone delivery.*", json.dumps({"verdict": "COMPLETE"}))
    assert contract.assess_delivery(0) == "COMPLETE"
    assessed = delivery(contract)
    assert assessed["accept_ready"] == 1
    assert json.loads(assessed["diagnostics"])["identity"] == "MATCH"

    with direct_vm.prank(direct_charlie):
        assert contract.accept_delivery(0) == "SPONSOR_ONLY"
    assert delivery(contract) == assessed

    with direct_vm.prank(direct_alice):
        assert contract.accept_delivery(0) == "DELIVERY_ACCEPTED_CHARTER_CLOSED"
    assert delivery(contract)["status"] == 2
    assert json.loads(contract.get_charter(0))["active"] == 0


def test_partial_delivery_requires_new_immutable_round(direct_vm, direct_deploy, direct_alice, direct_bob):
    contract = deploy(direct_vm, direct_deploy, direct_alice)
    register(direct_vm, contract, direct_alice, direct_bob)
    submit(direct_vm, contract, direct_bob, PARTIAL)
    mock_sources(direct_vm, PARTIAL)
    direct_vm.mock_llm(r"Assess a milestone delivery.*", json.dumps({"verdict": "PARTIAL"}))
    assert contract.assess_delivery(0) == "PARTIAL"
    assert delivery(contract)["accept_ready"] == 0
    with direct_vm.prank(direct_alice):
        assert contract.accept_delivery(0) == "DELIVERY_NOT_ACCEPT_READY"
        assert contract.request_revision(0) == "REVISION_REQUESTED"

    with direct_vm.prank(direct_bob):
        second_id = contract.submit_delivery(
            0, "c" * 40, "evidence/delivery-round-2.txt", "d" * 64,
            "Second immutable delivery round after the sponsor requested revision.",
        )
    assert second_id == 1
    assert delivery(contract, 0)["status"] == 3
    assert delivery(contract, 1)["round"] == 2


def test_identity_mismatch_blocks_complete_model_claim(direct_vm, direct_deploy, direct_alice, direct_bob):
    contract = deploy(direct_vm, direct_deploy, direct_alice)
    register(direct_vm, contract, direct_alice, direct_bob)
    wrong = COMPLETE.replace(b"M1-EXPORT", b"M9-OTHER")
    submit(direct_vm, contract, direct_bob, wrong)
    mock_sources(direct_vm, wrong)
    assert contract.assess_delivery(0) == "UNRESOLVED"
    record = delivery(contract)
    assert record["accept_ready"] == 0
    assert record["reason_code"] == "PROJECT_OR_MILESTONE_IDENTITY_MISMATCH"


def test_digest_mismatch_fails_closed_without_llm(direct_vm, direct_deploy, direct_alice, direct_bob):
    contract = deploy(direct_vm, direct_deploy, direct_alice)
    register(direct_vm, contract, direct_alice, direct_bob)
    submit(direct_vm, contract, direct_bob, COMPLETE)
    mock_sources(direct_vm, COMPLETE + b" tampered")
    assert contract.assess_delivery(0) == "UNRESOLVED"
    record = delivery(contract)
    assert record["accept_ready"] == 0
    assert record["reason_code"] == "FETCHED_CONTENT_DIGEST_MISMATCH"


def test_source_outage_is_unresolved_not_partial(direct_vm, direct_deploy, direct_alice, direct_bob):
    contract = deploy(direct_vm, direct_deploy, direct_alice)
    register(direct_vm, contract, direct_alice, direct_bob)
    submit(direct_vm, contract, direct_bob, COMPLETE)
    mock_sources(direct_vm, COMPLETE, delivery_status=503)
    assert contract.assess_delivery(0) == "UNRESOLVED"
    assert delivery(contract)["reason_code"] == "SOURCE_UNAVAILABLE"


def test_role_and_invalid_path_fail_without_mutation(direct_vm, direct_deploy, direct_alice, direct_bob, direct_charlie):
    contract = deploy(direct_vm, direct_deploy, direct_alice)
    register(direct_vm, contract, direct_alice, direct_bob)
    before = json.loads(contract.get_counts())
    with direct_vm.prank(direct_charlie):
        assert contract.submit_delivery(0, DELIVERY_COMMIT, DELIVERY_PATH, sha(COMPLETE), "A sufficiently long delivery claim.") == "GRANTEE_ONLY"
    with direct_vm.prank(direct_bob):
        assert contract.submit_delivery(0, DELIVERY_COMMIT, "../secret.txt", sha(COMPLETE), "A sufficiently long delivery claim.") == "INVALID_DELIVERY_PATH"
    assert json.loads(contract.get_counts()) == before


def test_unknown_model_verdict_is_unresolved(direct_vm, direct_deploy, direct_alice, direct_bob):
    contract = deploy(direct_vm, direct_deploy, direct_alice)
    register(direct_vm, contract, direct_alice, direct_bob)
    submit(direct_vm, contract, direct_bob, COMPLETE)
    mock_sources(direct_vm, COMPLETE)
    direct_vm.mock_llm(r"Assess a milestone delivery.*", json.dumps({"verdict": "AUTO_PAY"}))
    assert contract.assess_delivery(0) == "UNRESOLVED"
    assert delivery(contract)["accept_ready"] == 0
