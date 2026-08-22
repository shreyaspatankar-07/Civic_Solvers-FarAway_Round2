"""
CivicSolversEngine: Orchestrates the 9-stage deterministic state machine for civic issue management.
Synchronizes state transitions with data/complaints.json and data/blockchain_ledger.json.
"""

import os
import json
from datetime import datetime, timezone, timedelta
from typing import Optional, List, Dict, Any

from .models import (
    Complaint,
    ComplaintMaster,
    ComplaintStatus,
    VisionAnalysis,
    RiskAnalysis,
    MemoryAnalysis,
    PlanningAnalysis,
    DroneVerdict,
    StatusHistoryEntry
)
from .ledger import BlockchainLedger, Block
from .agents import (
    VisionAgent,
    RiskAgent,
    MemoryAgent,
    PlanningAgent,
    DroneVerificationAgent,
    hash_image_bytes
)


class CivicSolversEngine:
    """
    9-Stage Deterministic State Machine Engine for Autonomous Civic Issue Lifecycle Management.
    """

    def __init__(
        self,
        storage_path: str = "data/complaints.json",
        ledger_path: str = "data/blockchain_ledger.json"
    ):
        self.storage_path = storage_path
        self.ledger = BlockchainLedger(storage_path=ledger_path)
        self.vision_agent = VisionAgent()
        self.risk_agent = RiskAgent()
        self.memory_agent = MemoryAgent()
        self.planning_agent = PlanningAgent()
        self.drone_agent = DroneVerificationAgent()

    # --- Persistence Helpers ---

    def load_all_complaints(self) -> List[ComplaintMaster]:
        """Loads all complaint records from JSON disk storage."""
        if not os.path.exists(self.storage_path):
            return []
        try:
            with open(self.storage_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                return [ComplaintMaster(**item) for item in data]
        except Exception:
            return []

    def get_complaint(self, complaint_id: str) -> Optional[ComplaintMaster]:
        """Retrieves a single complaint ticket by complaint_id."""
        for c in self.load_all_complaints():
            if c.complaint_id == complaint_id:
                return c
        return None

    def save_complaint(self, complaint: ComplaintMaster) -> None:
        """Upserts a complaint ticket record into JSON disk storage."""
        all_complaints = self.load_all_complaints()
        updated = False
        for i, existing in enumerate(all_complaints):
            if existing.complaint_id == complaint.complaint_id:
                all_complaints[i] = complaint
                updated = True
                break
        if not updated:
            all_complaints.append(complaint)

        os.makedirs(os.path.dirname(self.storage_path) or ".", exist_ok=True)
        serialized = [
            c.model_dump() if hasattr(c, "model_dump") else c.dict()
            for c in all_complaints
        ]
        with open(self.storage_path, "w", encoding="utf-8") as f:
            json.dump(serialized, f, indent=2, ensure_ascii=False)

    # --- 9-Stage Deterministic State Machine ---

    def stage_1_submit(
        self,
        citizen_name: str,
        city: str,
        ward: str,
        issue_type: str,
        description: str,
        location_text: str,
        lat: float,
        lon: float,
        image_bytes: Optional[bytes] = None
    ) -> ComplaintMaster:
        """
        Stage 1: Submit new civic issue.
        Calculates photo_hash, sets PENDING, appends Block #01 (COMPLAINT_SUBMITTED).
        """
        existing = self.load_all_complaints()
        ticket_num = len(existing) + 1
        complaint_id = f"CIV-2026-{ticket_num:04d}"
        
        photo_hash = hash_image_bytes(image_bytes) if image_bytes else None
        now_iso = datetime.now(timezone.utc).isoformat()

        complaint = ComplaintMaster(
            complaint_id=complaint_id,
            citizen_name=citizen_name,
            city=city,
            ward=ward,
            issue_type=issue_type,
            description=description,
            location_text=location_text,
            latitude=float(lat),
            longitude=float(lon),
            photo_hash=photo_hash,
            submitted_at=now_iso,
            status=ComplaintStatus.PENDING,
            hazard_flags=[],
            status_history=[
                StatusHistoryEntry(
                    status=ComplaintStatus.PENDING,
                    timestamp=now_iso,
                    note="Complaint submitted by citizen.",
                    actor=citizen_name
                )
            ]
        )

        # Block #01
        self.ledger.append_block(
            ticket_id=complaint_id,
            event="COMPLAINT_SUBMITTED",
            actor=citizen_name,
            payload={
                "citizen_name": citizen_name,
                "city": city,
                "ward": ward,
                "issue_type": issue_type,
                "photo_hash": photo_hash
            }
        )

        self.save_complaint(complaint)
        return complaint

    def stage_2_run_ai(
        self,
        complaint_id: str,
        image_bytes: Optional[bytes] = None
    ) -> ComplaintMaster:
        """
        Stage 2: Run Multi-Agent AI Analysis.
        Executes Vision, Memory, Risk, and Planning Agents. Updates risk score, SLA ETA (24h for CRITICAL, 48h for others),
        sets status to AI_ANALYZED, and appends Block #02 (AI_ANALYZED).
        """
        complaint = self.get_complaint(complaint_id)
        if not complaint:
            raise ValueError(f"Complaint {complaint_id} not found.")

        now_iso = datetime.now(timezone.utc).isoformat()

        # 1. Vision Agent
        vision_res = self.vision_agent.analyze(image_bytes or b"", complaint.description)
        complaint.vision_analysis = vision_res
        complaint.hazard_flags = vision_res.hazard_flags

        # 2. Memory Agent
        mem_res = self.memory_agent.check_history(
            lat=complaint.latitude,
            lon=complaint.longitude,
            issue_type=complaint.issue_type,
            complaints_db=self.load_all_complaints()
        )
        complaint.memory_analysis = mem_res
        complaint.is_recurring = mem_res.is_recurring

        # 3. Risk Agent
        risk_res = self.risk_agent.calculate(vision=vision_res, memory=mem_res)
        complaint.risk_analysis = risk_res
        complaint.risk_score = risk_res.score
        complaint.priority = risk_res.priority

        # Calculate SLA ETA: 24h for CRITICAL, 48h for others
        try:
            sub_dt = datetime.fromisoformat(complaint.submitted_at.replace("Z", "+00:00"))
        except Exception:
            sub_dt = datetime.now(timezone.utc)

        sla_hours = 24 if complaint.priority == "CRITICAL" else 48
        complaint.resolution_eta = (sub_dt + timedelta(hours=sla_hours)).isoformat()

        # 4. Planning Agent
        plan_res = self.planning_agent.generate_plan(
            issue_type=complaint.issue_type,
            priority=complaint.priority,
            risk_score=int(complaint.risk_score)
        )
        complaint.planning_analysis = plan_res
        complaint.assigned_department = plan_res.department

        # Update status
        complaint.status = ComplaintStatus.AI_ANALYZED
        complaint.status_history.append(
            StatusHistoryEntry(
                status=ComplaintStatus.AI_ANALYZED,
                timestamp=now_iso,
                note=f"AI analysis complete. Priority: {complaint.priority}, Risk: {complaint.risk_score}.",
                actor="AutonomousEngine"
            )
        )

        # Block #02
        self.ledger.append_block(
            ticket_id=complaint_id,
            event="AI_ANALYZED",
            actor="AutonomousEngine",
            payload={
                "risk_score": complaint.risk_score,
                "priority": complaint.priority,
                "resolution_eta": complaint.resolution_eta,
                "assigned_department": complaint.assigned_department,
                "hazard_flags": complaint.hazard_flags
            }
        )

        self.save_complaint(complaint)
        return complaint

    def stage_3_assign(
        self,
        complaint_id: str,
        worker_id: str,
        authority_id: str = "MUNICIPAL_AUTHORITY"
    ) -> ComplaintMaster:
        """
        Stage 3: Dispatch & Assignment.
        Updates status to ASSIGNED, records assigned_worker_id, appends Block #03 (ASSIGNED).
        """
        complaint = self.get_complaint(complaint_id)
        if not complaint:
            raise ValueError(f"Complaint {complaint_id} not found.")

        now_iso = datetime.now(timezone.utc).isoformat()
        complaint.assigned_worker_id = worker_id
        complaint.status = ComplaintStatus.ASSIGNED

        complaint.status_history.append(
            StatusHistoryEntry(
                status=ComplaintStatus.ASSIGNED,
                timestamp=now_iso,
                note=f"Assigned to worker {worker_id} by {authority_id}.",
                actor=authority_id
            )
        )

        # Block #03
        self.ledger.append_block(
            ticket_id=complaint_id,
            event="ASSIGNED",
            actor=authority_id,
            payload={
                "assigned_worker_id": worker_id,
                "authority_id": authority_id
            }
        )

        self.save_complaint(complaint)
        return complaint

    def stage_4_accept(
        self,
        complaint_id: str,
        worker_id: str
    ) -> ComplaintMaster:
        """
        Stage 4: Worker Acceptance.
        Updates status to ACCEPTED. Appends Block #04 (ACCEPTED).
        """
        complaint = self.get_complaint(complaint_id)
        if not complaint:
            raise ValueError(f"Complaint {complaint_id} not found.")

        now_iso = datetime.now(timezone.utc).isoformat()
        complaint.status = ComplaintStatus.ACCEPTED

        complaint.status_history.append(
            StatusHistoryEntry(
                status=ComplaintStatus.ACCEPTED,
                timestamp=now_iso,
                note=f"Work assignment accepted by field worker {worker_id}.",
                actor=worker_id
            )
        )

        # Block #04
        self.ledger.append_block(
            ticket_id=complaint_id,
            event="ACCEPTED",
            actor=worker_id,
            payload={"worker_id": worker_id}
        )

        self.save_complaint(complaint)
        return complaint

    def stage_5_start_work(
        self,
        complaint_id: str,
        worker_id: str
    ) -> ComplaintMaster:
        """
        Stage 5: Execution Start.
        Updates status to IN_PROGRESS. Appends Block #05 (WORK_STARTED).
        """
        complaint = self.get_complaint(complaint_id)
        if not complaint:
            raise ValueError(f"Complaint {complaint_id} not found.")

        now_iso = datetime.now(timezone.utc).isoformat()
        complaint.status = ComplaintStatus.IN_PROGRESS

        complaint.status_history.append(
            StatusHistoryEntry(
                status=ComplaintStatus.IN_PROGRESS,
                timestamp=now_iso,
                note=f"On-site repair work initiated by worker {worker_id}.",
                actor=worker_id
            )
        )

        # Block #05
        self.ledger.append_block(
            ticket_id=complaint_id,
            event="WORK_STARTED",
            actor=worker_id,
            payload={"worker_id": worker_id}
        )

        self.save_complaint(complaint)
        return complaint

    def stage_6_and_7_verify(
        self,
        complaint_id: str,
        worker_id: str,
        completion_image_bytes: bytes
    ) -> ComplaintMaster:
        """
        Stage 6 & 7: Completion Upload & Autonomous Verification.
        Appends Block #06 (COMPLETION_UPLOADED). Runs DroneVerificationAgent.
        If verified: sets status to VERIFIED_COMPLETE, appends Block #07 (DRONE_VERIFIED).
        If failed: sets status to REQUIRES_REWORK.
        """
        complaint = self.get_complaint(complaint_id)
        if not complaint:
            raise ValueError(f"Complaint {complaint_id} not found.")

        now_iso = datetime.now(timezone.utc).isoformat()

        # Stage 6: Upload Completion Proof
        complaint.status = ComplaintStatus.COMPLETION_UPLOADED
        complaint.status_history.append(
            StatusHistoryEntry(
                status=ComplaintStatus.COMPLETION_UPLOADED,
                timestamp=now_iso,
                note=f"Post-repair completion photo submitted by worker {worker_id}.",
                actor=worker_id
            )
        )

        # Block #06
        self.ledger.append_block(
            ticket_id=complaint_id,
            event="COMPLETION_UPLOADED",
            actor=worker_id,
            payload={"worker_id": worker_id}
        )

        # Stage 7: Drone Verification
        verdict, completion_hash = self.drone_agent.verify(
            initial_photo_hash=complaint.photo_hash or "",
            completion_image_bytes=completion_image_bytes
        )
        complaint.drone_verdict = verdict

        if verdict.verdict == "VERIFIED_COMPLETE":
            complaint.status = ComplaintStatus.VERIFIED_COMPLETE
            event_name = "DRONE_VERIFIED"
            note_msg = f"Visual remediation verified complete ({verdict.completion_percentage}%)."
        else:
            complaint.status = ComplaintStatus.REQUIRES_REWORK
            event_name = "DRONE_REJECTED"
            note_msg = f"Visual remediation failed verification ({verdict.verdict}): {verdict.notes}"

        complaint.status_history.append(
            StatusHistoryEntry(
                status=complaint.status,
                timestamp=now_iso,
                note=note_msg,
                actor="DroneVerificationAgent"
            )
        )

        # Block #07
        payload_dict = verdict.model_dump() if hasattr(verdict, "model_dump") else verdict.dict()
        self.ledger.append_block(
            ticket_id=complaint_id,
            event=event_name,
            actor="DroneVerificationAgent",
            payload=payload_dict
        )

        self.save_complaint(complaint)
        return complaint

    def stage_8_citizen_rate(
        self,
        complaint_id: str,
        rating: int,
        comment: str
    ) -> ComplaintMaster:
        """
        Stage 8: Citizen Feedback & Rating.
        Records 1-5 star rating and comment, sets status to CITIZEN_RATED. Appends Block #08 (CITIZEN_RATED).
        """
        complaint = self.get_complaint(complaint_id)
        if not complaint:
            raise ValueError(f"Complaint {complaint_id} not found.")

        now_iso = datetime.now(timezone.utc).isoformat()
        complaint.status = ComplaintStatus.CITIZEN_RATED

        complaint.status_history.append(
            StatusHistoryEntry(
                status=ComplaintStatus.CITIZEN_RATED,
                timestamp=now_iso,
                note=f"Citizen Rating: {rating}/5 stars. Comment: {comment}",
                actor=complaint.citizen_name
            )
        )

        # Block #08
        self.ledger.append_block(
            ticket_id=complaint_id,
            event="CITIZEN_RATED",
            actor=complaint.citizen_name,
            payload={"rating": rating, "comment": comment}
        )

        self.save_complaint(complaint)
        return complaint

    def stage_9_close(
        self,
        complaint_id: str
    ) -> ComplaintMaster:
        """
        Stage 9: Audit & Ticket Closure.
        Sets status to CLOSED, verifies total SLA adherence. Appends Block #09 (CLOSED).
        """
        complaint = self.get_complaint(complaint_id)
        if not complaint:
            raise ValueError(f"Complaint {complaint_id} not found.")

        now_dt = datetime.now(timezone.utc)
        now_iso = now_dt.isoformat()

        # Check SLA adherence
        sla_adhered = True
        if complaint.resolution_eta:
            try:
                eta_dt = datetime.fromisoformat(complaint.resolution_eta.replace("Z", "+00:00"))
                if eta_dt.tzinfo is None:
                    eta_dt = eta_dt.replace(tzinfo=timezone.utc)
                sla_adhered = (now_dt <= eta_dt)
            except Exception:
                sla_adhered = True

        # Calculate duration
        try:
            sub_dt = datetime.fromisoformat(complaint.submitted_at.replace("Z", "+00:00"))
            if sub_dt.tzinfo is None:
                sub_dt = sub_dt.replace(tzinfo=timezone.utc)
            duration_hours = (now_dt - sub_dt).total_seconds() / 3600.0
        except Exception:
            duration_hours = 0.0

        complaint.status = ComplaintStatus.CLOSED
        complaint.status_history.append(
            StatusHistoryEntry(
                status=ComplaintStatus.CLOSED,
                timestamp=now_iso,
                note=f"Ticket closed. SLA Adhered: {sla_adhered} (Duration: {duration_hours:.2f}h).",
                actor="SYSTEM"
            )
        )

        # Block #09
        self.ledger.append_block(
            ticket_id=complaint_id,
            event="CLOSED",
            actor="SYSTEM",
            payload={
                "sla_adhered": sla_adhered,
                "duration_hours": round(duration_hours, 2)
            }
        )

        self.save_complaint(complaint)
        return complaint


# Alias for backward compatibility
AutonomousCivicEngine = CivicSolversEngine
