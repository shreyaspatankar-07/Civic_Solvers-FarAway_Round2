"""
Automated Verification Script for Civic Solvers End-to-End Pipeline.
Simulates Stages 1 through 9 and asserts cryptographic ledger integrity.
"""

import os
import json
from src.engine import CivicSolversEngine
from src.models import ComplaintStatus


def run_pipeline_test():
    print("--- Starting Civic Solvers End-to-End Pipeline Test ---")

    # Temporary test ledger and complaints database
    test_storage = "data/test_complaints.json"
    test_ledger = "data/test_blockchain_ledger.json"

    # Clean previous test files
    with open(test_storage, "w", encoding="utf-8") as f:
        json.dump([], f)
    with open(test_ledger, "w", encoding="utf-8") as f:
        json.dump([], f)

    engine = CivicSolversEngine(
        storage_path=test_storage,
        ledger_path=test_ledger
    )

    img_initial = b"TEST_INITIAL_POTHOLE_IMAGE_BYTES_123"
    img_completion = b"TEST_REPAIRED_COMPLETION_IMAGE_BYTES_456"

    # Stage 1: Submit
    c1 = engine.stage_1_submit(
        citizen_name="Aarav Mehta",
        city="Pune",
        ward="Ward 12 - Kothrud, Pune",
        issue_type="Pothole",
        description="Deep crater on Paud Road causing heavy traffic slowdown.",
        location_text="Paud Road near Kothrud Depot",
        lat=18.5074,
        lon=73.8077,
        image_bytes=img_initial
    )
    assert c1.status == ComplaintStatus.PENDING, "Stage 1 failed: Status should be PENDING"
    assert len(engine.ledger.chain) == 1, "Stage 1 failed: Expected 1 block in chain"

    # Stage 2: Run AI Analysis
    c2 = engine.stage_2_run_ai(c1.complaint_id, img_initial)
    assert c2.status == ComplaintStatus.AI_ANALYZED, "Stage 2 failed: Status should be AI_ANALYZED"
    assert c2.risk_score > 0, "Stage 2 failed: Risk score must be calculated"
    assert c2.resolution_eta is not None, "Stage 2 failed: Resolution ETA missing"
    assert len(engine.ledger.chain) == 2, "Stage 2 failed: Expected 2 blocks in chain"

    # Stage 3: Dispatch & Assign
    c3 = engine.stage_3_assign(c1.complaint_id, worker_id="WRK-PUNE-01", authority_id="AUTHORITY-PMC-01")
    assert c3.status == ComplaintStatus.ASSIGNED, "Stage 3 failed: Status should be ASSIGNED"
    assert c3.assigned_worker_id == "WRK-PUNE-01", "Stage 3 failed: Worker ID mismatch"
    assert len(engine.ledger.chain) == 3, "Stage 3 failed: Expected 3 blocks in chain"

    # Stage 4: Accept Job
    c4 = engine.stage_4_accept(c1.complaint_id, worker_id="WRK-PUNE-01")
    assert c4.status == ComplaintStatus.ACCEPTED, "Stage 4 failed: Status should be ACCEPTED"
    assert len(engine.ledger.chain) == 4, "Stage 4 failed: Expected 4 blocks in chain"

    # Stage 5: Start Work
    c5 = engine.stage_5_start_work(c1.complaint_id, worker_id="WRK-PUNE-01")
    assert c5.status == ComplaintStatus.IN_PROGRESS, "Stage 5 failed: Status should be IN_PROGRESS"
    assert len(engine.ledger.chain) == 5, "Stage 5 failed: Expected 5 blocks in chain"

    # Stage 6 & 7: Upload Proof & Drone Verification
    c6_7 = engine.stage_6_and_7_verify(c1.complaint_id, worker_id="WRK-PUNE-01", completion_image_bytes=img_completion)
    assert c6_7.status == ComplaintStatus.VERIFIED_COMPLETE, "Stage 6 & 7 failed: Status should be VERIFIED_COMPLETE"
    assert c6_7.drone_verdict is not None, "Stage 7 failed: Drone verdict missing"
    assert len(engine.ledger.chain) == 7, "Stage 6 & 7 failed: Expected 7 blocks in chain (Upload + Verify)"

    # Stage 8: Citizen Feedback & Rating
    c8 = engine.stage_8_citizen_rate(c1.complaint_id, rating=5, comment="Excellent repair execution!")
    assert c8.status == ComplaintStatus.CITIZEN_RATED, "Stage 8 failed: Status should be CITIZEN_RATED"
    assert len(engine.ledger.chain) == 8, "Stage 8 failed: Expected 8 blocks in chain"

    # Stage 9: Audit & Ticket Closure
    c9 = engine.stage_9_close(c1.complaint_id)
    assert c9.status == ComplaintStatus.CLOSED, "Stage 9 failed: Status should be CLOSED"
    assert len(engine.ledger.chain) == 9, "Stage 9 failed: Expected 9 blocks in chain"

    # Assert Cryptographic Blockchain Integrity
    integrity_ok = engine.ledger.verify_integrity()
    assert integrity_ok is True, "Blockchain integrity assertion failed!"

    # Clean up test files
    if os.path.exists(test_storage):
        os.remove(test_storage)
    if os.path.exists(test_ledger):
        os.remove(test_ledger)

    print("All 9 stages and 9 blockchain blocks verified successfully.")


if __name__ == "__main__":
    run_pipeline_test()
