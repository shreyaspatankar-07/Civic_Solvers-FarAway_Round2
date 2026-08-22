"""
Seed Data Generator for Civic Solvers.
Generates 8 realistic civic complaint records across Pune and Nagpur wards:
- 1 Closed
- 2 Verified Complete
- 2 In Progress
- 2 Assigned
- 1 Pending
Pre-populates valid SHA-256 linked blocks in data/blockchain_ledger.json with intact integrity.
"""

import os
import json
from src.engine import CivicSolversEngine

def get_demo_bytes(label: str) -> bytes:
    return f"DEMO_IMAGE_BYTES_{label}_2026".encode("utf-8")

def seed():
    # Ensure data directory exists
    os.makedirs("data", exist_ok=True)
    
    # Clear existing ledger and complaints storage
    with open("data/complaints.json", "w", encoding="utf-8") as f:
        json.dump([], f)
    with open("data/blockchain_ledger.json", "w", encoding="utf-8") as f:
        json.dump([], f)

    engine = CivicSolversEngine(
        storage_path="data/complaints.json",
        ledger_path="data/blockchain_ledger.json"
    )

    complaint_configs = [
        # 1. Closed Ticket (Pune)
        {
            "name": "Rajesh Deshmukh", "city": "Pune", "ward": "Ward 12 - Kothrud, Pune",
            "type": "Pothole", "desc": "Large asphalt crater near Paud Road junction causing vehicle damage.",
            "loc": "Paud Road, near Kothrud Depot, Pune", "lat": 18.5074, "lon": 73.8077,
            "target_stage": 9, "worker": "WRK-PUNE-01"
        },
        # 2. Verified Complete Ticket (Pune)
        {
            "name": "Sunita Patil", "city": "Pune", "ward": "Ward 15 - Viman Nagar, Pune",
            "type": "Garbage Overflow", "desc": "Overflowing waste bins near Phoenix Marketcity creating unhygienic conditions.",
            "loc": "Datta Mandir Chowk, Viman Nagar, Pune", "lat": 18.5679, "lon": 73.9143,
            "target_stage": 7, "worker": "WRK-PUNE-02"
        },
        # 3. Verified Complete Ticket (Pune)
        {
            "name": "Amit Joshi", "city": "Pune", "ward": "Ward 8 - Shivajinagar, Pune",
            "type": "Open Drainage", "desc": "Uncovered sewer chamber on FC Road posing pedestrian falling hazard.",
            "loc": "Fergusson College Road, Shivajinagar, Pune", "lat": 18.5308, "lon": 73.8475,
            "target_stage": 7, "worker": "WRK-PUNE-01"
        },
        # 4. In Progress Ticket (Nagpur)
        {
            "name": "Pooja Kulkarni", "city": "Nagpur", "ward": "Ward 22 - Dharampeth, Nagpur",
            "type": "Dark Streetlights", "desc": "Multiple streetlights non-functional along West High Court Road.",
            "loc": "WHC Road, Dharampeth, Nagpur", "lat": 21.1458, "lon": 79.0882,
            "target_stage": 5, "worker": "WRK-NAG-01"
        },
        # 5. In Progress Ticket (Nagpur)
        {
            "name": "Vikas Raut", "city": "Nagpur", "ward": "Ward 14 - Sitabuldi, Nagpur",
            "type": "Pothole", "desc": "Deep pothole outside Sitabuldi Metro Station.",
            "loc": "Tekdi Road, Sitabuldi, Nagpur", "lat": 21.1466, "lon": 79.0888,
            "target_stage": 5, "worker": "WRK-NAG-02"
        },
        # 6. Assigned Ticket (Nagpur)
        {
            "name": "Sneha Gawande", "city": "Nagpur", "ward": "Ward 5 - Sadar, Nagpur",
            "type": "Garbage Overflow", "desc": "Uncollected commercial waste dump near Residency Road market.",
            "loc": "Residency Road, Sadar, Nagpur", "lat": 21.1610, "lon": 79.0800,
            "target_stage": 3, "worker": "WRK-NAG-01"
        },
        # 7. Assigned Ticket (Pune)
        {
            "name": "Mahesh Shinde", "city": "Pune", "ward": "Ward 20 - Hadapsar, Pune",
            "type": "Open Drainage", "desc": "Broken drainage canal concrete slab near Magarpatta entrance.",
            "loc": "Solapur Road, Hadapsar, Pune", "lat": 18.5089, "lon": 73.9259,
            "target_stage": 3, "worker": "WRK-PUNE-02"
        },
        # 8. Pending Ticket (Nagpur)
        {
            "name": "Anil Wankhede", "city": "Nagpur", "ward": "Ward 18 - Mankapur, Nagpur",
            "type": "Dark Streetlights", "desc": "Broken lamp fixture on Ring Road near Mankapur stadium.",
            "loc": "Ring Road, Mankapur, Nagpur", "lat": 21.1850, "lon": 79.0730,
            "target_stage": 1, "worker": None
        }
    ]

    for cfg in complaint_configs:
        img_init = get_demo_bytes(f"INIT_{cfg['type']}_{cfg['city']}")
        img_comp = get_demo_bytes(f"COMP_{cfg['type']}_{cfg['city']}")

        # Stage 1: Submit
        c = engine.stage_1_submit(
            citizen_name=cfg["name"],
            city=cfg["city"],
            ward=cfg["ward"],
            issue_type=cfg["type"],
            description=cfg["desc"],
            location_text=cfg["loc"],
            lat=cfg["lat"],
            lon=cfg["lon"],
            image_bytes=img_init
        )

        if cfg["target_stage"] >= 2:
            # Stage 2: AI Triage
            c = engine.stage_2_run_ai(c.complaint_id, img_init)

        if cfg["target_stage"] >= 3 and cfg["worker"]:
            # Stage 3: Assign
            c = engine.stage_3_assign(c.complaint_id, worker_id=cfg["worker"], authority_id="AUTHORITY-PMC-01")

        if cfg["target_stage"] >= 4 and cfg["worker"]:
            # Stage 4: Accept
            c = engine.stage_4_accept(c.complaint_id, worker_id=cfg["worker"])

        if cfg["target_stage"] >= 5 and cfg["worker"]:
            # Stage 5: Start Work
            c = engine.stage_5_start_work(c.complaint_id, worker_id=cfg["worker"])

        if cfg["target_stage"] >= 6 and cfg["worker"]:
            # Stage 6 & 7: Verification
            c = engine.stage_6_and_7_verify(c.complaint_id, worker_id=cfg["worker"], completion_image_bytes=img_comp)

        if cfg["target_stage"] >= 8:
            # Stage 8: Citizen Rating
            c = engine.stage_8_citizen_rate(c.complaint_id, rating=5, comment="Quick response and excellent repair!")

        if cfg["target_stage"] >= 9:
            # Stage 9: Close Ticket
            c = engine.stage_9_close(c.complaint_id)

    complaints = engine.load_all_complaints()
    ledger_ok = engine.ledger.verify_integrity()

    print(f"Successfully seeded {len(complaints)} realistic civic complaints across Pune & Nagpur wards.")
    print(f"Blockchain ledger recorded {len(engine.ledger.chain)} immutable blocks.")
    print(f"Cryptographic Ledger Integrity Status: {'[VALID]' if ledger_ok else '[INVALID]'}")

if __name__ == "__main__":
    seed()
