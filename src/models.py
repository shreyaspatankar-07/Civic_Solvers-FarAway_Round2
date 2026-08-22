"""
Core Pydantic data models for the Civic Solvers autonomous civic issue management system.
"""

from enum import Enum
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field


class ComplaintStatus(str, Enum):
    PENDING = "PENDING"
    AI_ANALYZED = "AI_ANALYZED"
    ASSIGNED = "ASSIGNED"
    ACCEPTED = "ACCEPTED"
    IN_PROGRESS = "IN_PROGRESS"
    COMPLETION_UPLOADED = "COMPLETION_UPLOADED"
    VERIFIED_COMPLETE = "VERIFIED_COMPLETE"
    REQUIRES_REWORK = "REQUIRES_REWORK"
    CITIZEN_RATED = "CITIZEN_RATED"
    CLOSED = "CLOSED"


class VisionAnalysis(BaseModel):
    """Result of multimodal vision AI issue verification and severity detection."""
    issue_confirmed: bool = Field(..., description="Whether the civic issue is confirmed by vision analysis")
    detected_type: str = Field(..., description="Categorized issue type detected in photo")
    severity_score: int = Field(..., ge=1, le=10, description="Severity score from 1 (minor) to 10 (critical)")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Model confidence score")
    hazard_flags: List[str] = Field(default_factory=list, description="Immediate safety or environmental hazard flags")
    description: str = Field(..., description="Detailed description of visual evidence")


class RiskAnalysis(BaseModel):
    """Calculated public risk score and priority categorization."""
    score: float = Field(..., ge=0.0, le=100.0, description="Composite risk score (0-100)")
    priority: str = Field(..., description="Priority label: CRITICAL, HIGH, MEDIUM, LOW")
    calculation: Dict[str, Any] = Field(default_factory=dict, description="Detailed calculation breakdown and factor weights")


class MemoryAnalysis(BaseModel):
    """Historical cross-reference analysis for recurring issues."""
    is_recurring: bool = Field(..., description="Flag indicating if similar issue occurred in vicinity")
    recurring_count: int = Field(..., ge=0, description="Number of past incidents logged near location")
    summary: str = Field(..., description="Summary of historical context and pattern analysis")
    first_reported_at: Optional[str] = Field(None, description="ISO timestamp of first known occurrence")


class PlanningAnalysis(BaseModel):
    """Automated work plan, resource allocation, and budget estimate."""
    steps: List[str] = Field(default_factory=list, description="Step-by-step repair workflow")
    budget_inr: float = Field(..., ge=0.0, description="Estimated total repair budget in INR")
    required_materials: List[str] = Field(default_factory=list, description="List of required equipment and materials")
    team_size: int = Field(..., ge=1, description="Recommended crew size for dispatch")
    duration_hours: float = Field(..., ge=0.0, description="Estimated repair duration in hours")
    department: str = Field(..., description="Responsible municipal department")


class DroneVerdict(BaseModel):
    """Post-repair verification analysis by drone/vision inspection."""
    verdict: str = Field(..., description="Inspection outcome e.g. VERIFIED, REJECTED, REQUIRES_REWORK")
    completion_percentage: float = Field(..., ge=0.0, le=100.0, description="Evaluated repair completion percentage")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Inspection confidence score")
    notes: str = Field(..., description="Detailed inspector notes and observation details")


class StatusHistoryEntry(BaseModel):
    """Audit log entry for status lifecycle transitions."""
    status: ComplaintStatus = Field(..., description="Updated status value")
    timestamp: str = Field(..., description="ISO 8601 timestamp of transition")
    note: str = Field(..., description="Contextual note or transition reason")
    actor: str = Field(..., description="Agent or user ID triggering transition")


class Complaint(BaseModel):
    """Complete schema for civic issue tickets managed by Civic Solvers."""
    complaint_id: str = Field(..., description="Unique ticket identifier e.g. CIV-2026-0001")
    citizen_name: str = Field(..., description="Full name of reporting citizen")
    city: str = Field(..., description="City name")
    ward: str = Field(..., description="Municipal ward identifier or name")
    issue_type: str = Field(..., description="Reported civic issue category (Pothole, Water Leak, Garbage, etc.)")
    description: str = Field(..., description="Citizen's description of problem")
    location_text: str = Field(..., description="Human-readable address or landmark")
    latitude: float = Field(..., description="Geographic latitude coordinate")
    longitude: float = Field(..., description="Geographic longitude coordinate")
    photo_hash: Optional[str] = Field(None, description="SHA-256 hash or path of submitted issue photo")
    submitted_at: str = Field(..., description="ISO timestamp when ticket was submitted")
    status: ComplaintStatus = Field(default=ComplaintStatus.PENDING, description="Current lifecycle status")
    risk_score: float = Field(default=0.0, ge=0.0, le=100.0, description="Assigned composite risk score")
    priority: str = Field(default="LOW", description="Priority level (LOW, MEDIUM, HIGH, CRITICAL)")
    assigned_department: Optional[str] = Field(None, description="Assigned municipal department")
    assigned_worker_id: Optional[str] = Field(None, description="Assigned field crew worker ID")
    resolution_eta: Optional[str] = Field(None, description="Estimated resolution date/time")
    hazard_flags: List[str] = Field(default_factory=list, description="Identified environmental or structural hazards")
    is_recurring: bool = Field(default=False, description="Flag indicating recurring civic issue")
    
    # Sub-analysis components
    vision_analysis: Optional[VisionAnalysis] = Field(None, description="Multi-modal vision analysis results")
    risk_analysis: Optional[RiskAnalysis] = Field(None, description="Risk scoring analysis details")
    memory_analysis: Optional[MemoryAnalysis] = Field(None, description="Historical spatial-temporal memory analysis")
    planning_analysis: Optional[PlanningAnalysis] = Field(None, description="Autonomous planning and budgeting analysis")
    drone_verdict: Optional[DroneVerdict] = Field(None, description="Verification verdict from drone inspection")
    status_history: List[StatusHistoryEntry] = Field(default_factory=list, description="Lifecycle status audit entries")


# Alias for backward compatibility & specifications
ComplaintMaster = Complaint

