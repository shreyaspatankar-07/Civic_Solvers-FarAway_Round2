"""
Civic Solvers — Multi-Agent AI Pipeline & Test Verification Suite
================================================================
Validates Autonomous Municipal Intelligence against specified test cases:
  - TC-001: High Priority Pothole - Main Road (Bellandur)
  - TC-002: Medium Priority Garbage - Residential (Indiranagar)
  - TC-003: Drone Verification Anti-Fraud Engine Test (Identical vs Distinct Proof)
"""

import os
import sys
import json
import asyncio
from pathlib import Path

# Fix Windows console encoding for UTF-8 output
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# Add project root to sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.agents import (
    VisionAgent,
    MemoryAgent,
    RiskAgent,
    PlanningAgent,
    DroneVerificationAgent,
    run_ai_pipeline,
    run_ai_pipeline_async,
)


def load_test_cases():
    test_file = PROJECT_ROOT / "tests" / "test_cases.json"
    with open(test_file, "r", encoding="utf-8") as f:
        return json.load(f)


def test_drone_anti_fraud():
    print("\n" + "=" * 75)
    print("RUNNING ANTI-FRAUD DRONE VERIFICATION TESTS")
    print("=" * 75)

    pothole_img_path = PROJECT_ROOT / "tests" / "mock_data" / "severe_pothole.jpg"
    garbage_img_path = PROJECT_ROOT / "tests" / "mock_data" / "garbage_overflow.jpg"

    with open(pothole_img_path, "rb") as f:
        pothole_bytes = f.read()
    with open(garbage_img_path, "rb") as f:
        garbage_bytes = f.read()

    # Test 1: Fraudulent submission (same image submitted as resolution proof)
    fraud_res = DroneVerificationAgent.verify(
        original_photo=pothole_bytes,
        completion_proof=pothole_bytes,
        complaint_id="TC-001-FRAUD-CHECK"
    )
    assert fraud_res["fraud_detected"] is True, "Expected fraud to be detected on duplicate image"
    assert fraud_res["status"] == "REQUIRES_REWORK", "Status should be REQUIRES_REWORK"
    print("[PASS] Subtest 1: Duplicate photo correctly flagged as FRAUD DETECTED (REQUIRES_REWORK).")

    # Test 2: Legitimate distinct submission
    valid_res = DroneVerificationAgent.verify(
        original_photo=pothole_bytes,
        completion_proof=garbage_bytes,
        complaint_id="TC-001-VALID-CHECK"
    )
    assert valid_res["fraud_detected"] is False, "Expected no fraud on distinct images"
    assert valid_res["status"] == "VERIFIED_COMPLETE", "Status should be VERIFIED_COMPLETE"
    print("[PASS] Subtest 2: Distinct photo verified cleanly as VERIFIED_COMPLETE.")


def check_department_match(expected: str, actual: str) -> bool:
    """Checks if expected department matches actual assigned department using aliases."""
    expected_lower = expected.lower().strip()
    actual_lower = actual.lower().strip()

    dept_synonyms = {
        "road maintenance": ["road", "pothole", "infrastructure", "maintenance", "carriageway"],
        "sanitation": ["sanitation", "solid waste", "waste", "garbage", "swm"],
        "water supply": ["water", "sewerage", "leak", "pipeline"],
        "electrical": ["electrical", "lighting", "streetlight"],
    }

    # Direct match or substring
    if expected_lower in actual_lower or actual_lower in expected_lower:
        return True

    for dept_key, keywords in dept_synonyms.items():
        if any(k in expected_lower for k in keywords):
            if any(k in actual_lower for k in keywords):
                return True

    return False


async def run_pipeline_test_case(tc: dict) -> dict:
    test_id = tc["test_id"]
    scenario = tc["scenario"]
    category = tc["issue_category"]
    ward = tc["ward"]
    coords = tc["coordinates"]
    description = tc["description"]
    img_rel_path = tc["mock_image_path"]
    expected_risk_min = tc["expected_risk_score_min"]
    expected_dept = tc["expected_department"]

    img_full_path = PROJECT_ROOT / img_rel_path
    image_bytes = None
    if img_full_path.exists():
        with open(img_full_path, "rb") as f:
            image_bytes = f.read()

    # Execute asynchronous pipeline
    result = await run_ai_pipeline_async(
        image_data=image_bytes,
        category=category,
        description=description,
        ward=ward,
        latitude=coords["lat"],
        longitude=coords["lng"],
    )

    dept_actual = result["department"]
    dept_matched = check_department_match(expected_dept, dept_actual)

    risk_actual = result["risk_score"]
    risk_passed = risk_actual >= expected_risk_min

    return {
        "test_id": test_id,
        "scenario": scenario,
        "ward": ward,
        "category": category,
        "expected_risk_score_min": expected_risk_min,
        "actual_risk_score": risk_actual,
        "risk_score_passed": risk_passed,
        "expected_department": expected_dept,
        "actual_department": dept_actual,
        "department_matched": dept_matched,
        "priority": result["priority"],
        "sla_tier": result["sla_tier"],
        "budget": result["budget_formatted"],
        "repair_steps_count": len(result["repair_steps"]),
        "required_materials": result["required_materials"],
        "pipeline_result": result,
    }


async def main():
    print("=" * 75)
    print("CIVIC SOLVERS — MULTI-AGENT PIPELINE TEST SUITE")
    print("=" * 75)

    test_cases = load_test_cases()
    results = []

    for tc in test_cases:
        print(f"\n> Running Test Case: {tc['test_id']} - {tc['scenario']}")
        res = await run_pipeline_test_case(tc)
        results.append(res)
        
        status_icon = "[PASS]" if (res["risk_score_passed"] and res["department_matched"]) else "[FAIL]"
        print(f"  Result: {status_icon}")
        print(f"  - Risk Score: {res['actual_risk_score']} (Expected Min: {res['expected_risk_score_min']}) -> {'PASS' if res['risk_score_passed'] else 'FAIL'}")
        print(f"  - Assigned Dept: {res['actual_department']} (Expected: {res['expected_department']}) -> {'PASS' if res['department_matched'] else 'FAIL'}")
        print(f"  - Priority Tier: {res['priority']} | SLA: {res['sla_tier']}")
        print(f"  - Estimated Budget: {res['budget']}")
        print(f"  - Workflow Steps: {res['repair_steps_count']} steps generated")
        print(f"  - Materials: {', '.join(res['required_materials'][:3])}...")

    test_drone_anti_fraud()

    print("\n" + "=" * 75)
    print("TEST SUMMARY & MATRIX")
    print("=" * 75)
    all_passed = True
    for r in results:
        passed = r["risk_score_passed"] and r["department_matched"]
        if not passed:
            all_passed = False
        print(f"[{r['test_id']}] {r['scenario'][:35]:<35} | Risk: {r['actual_risk_score']:>2} >= {r['expected_risk_score_min']:<2} | Dept: {r['actual_department'][:30]:<30} | {'PASS' if passed else 'FAIL'}")

    print("=" * 75)
    if all_passed:
        print("ALL TEST CASES PASSED SUCCESSFULLY!")
    else:
        print("SOME TEST CASES FAILED.")
    print("=" * 75)


if __name__ == "__main__":
    asyncio.run(main())
