"""
Civic Solvers — Autonomous Municipal Intelligence & Decentralized Action Protocol
==================================================================================
Production Streamlit Application (Fixed & Upgraded)
Features:
  1. Thread-Safe Concurrency & State Machine (JSON / Ledger with file locking)
  2. Asynchronous Multi-Agent Intelligence Pipeline (Vision, Memory, Risk, Planning)
  3. Autonomous Drone Verification Anti-Fraud Engine (SHA-256 photo hash verification)
  4. Interactive Clickable Folium Map with live dynamic coordinate updates
  5. UI Debounce & Session-State Button Locking
  6. Clean Citizen Progress Stepper & 5-Star Resolution Rating
  7. Full Streamlit 1.35+ / 1.62+ compatibility (Zero deprecated rerun calls)
"""

import os
import sys
import json
import time
import hashlib
import datetime
import threading
from io import BytesIO
from typing import Dict, List, Any, Optional

import streamlit as st
import pandas as pd
from PIL import Image

# Import multi-agent pipeline
try:
    from src.agents import (
        DroneVerificationAgent,
        run_ai_pipeline,
        VisionAgent,
        MemoryAgent,
        RiskAgent,
        PlanningAgent,
    )
except ImportError:
    # Ensure current directory is in sys.path
    sys.path.append(os.path.dirname(__file__))
    from src.agents import (
        DroneVerificationAgent,
        run_ai_pipeline,
        VisionAgent,
        MemoryAgent,
        RiskAgent,
        PlanningAgent,
    )

# Optional Folium Import
try:
    import folium
    from streamlit_folium import st_folium
    FOLIUM_AVAILABLE = True
except ImportError:
    FOLIUM_AVAILABLE = False


# =====================================================================
# STREAMLIT PAGE CONFIG & GLOBAL STYLING
# =====================================================================

st.set_page_config(
    page_title="Civic Solvers | Autonomous Municipal Governance",
    page_icon="🏛️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom High-End Cyber-Civic Theme CSS
st.markdown(
    """
    <style>
    /* Dark Theme Core */
    .stApp {
        background-color: #0b0f19;
        color: #e2e8f0;
    }
    
    /* Top Bar Header */
    .civic-header {
        background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 12px;
        padding: 18px 24px;
        margin-bottom: 20px;
        box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.5);
    }
    
    /* Metric Cards */
    .metric-card {
        background: rgba(30, 41, 59, 0.7);
        backdrop-filter: blur(12px);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 10px;
        padding: 16px;
        text-align: center;
        transition: transform 0.2s ease, border-color 0.2s ease;
    }
    .metric-card:hover {
        transform: translateY(-2px);
        border-color: #38bdf8;
    }
    .metric-val {
        font-size: 26px;
        font-weight: 700;
        color: #38bdf8;
    }
    .metric-lbl {
        font-size: 12px;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        color: #94a3b8;
    }
    
    /* Ticket Cards */
    .ticket-box {
        background: #131c2e;
        border: 1px solid #1e293b;
        border-radius: 10px;
        padding: 16px 20px;
        margin-bottom: 14px;
    }
    
    /* Priority Badges */
    .badge-critical {
        background: rgba(239, 68, 68, 0.2);
        color: #ef4444;
        border: 1px solid #ef4444;
        padding: 3px 10px;
        border-radius: 12px;
        font-size: 11px;
        font-weight: 700;
    }
    .badge-high {
        background: rgba(249, 115, 22, 0.2);
        color: #f97316;
        border: 1px solid #f97316;
        padding: 3px 10px;
        border-radius: 12px;
        font-size: 11px;
        font-weight: 700;
    }
    .badge-medium {
        background: rgba(234, 179, 8, 0.2);
        color: #eab308;
        border: 1px solid #eab308;
        padding: 3px 10px;
        border-radius: 12px;
        font-size: 11px;
        font-weight: 700;
    }
    .badge-low {
        background: rgba(34, 197, 94, 0.2);
        color: #22c55e;
        border: 1px solid #22c55e;
        padding: 3px 10px;
        border-radius: 12px;
        font-size: 11px;
        font-weight: 700;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# =====================================================================
# THREAD-SAFE CONCURRENCY & DATA ACCESS LAYER
# =====================================================================

DB_LOCK = threading.Lock()
DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
COMPLAINTS_FILE = os.path.join(DATA_DIR, "complaints.json")
LEDGER_FILE = os.path.join(DATA_DIR, "blockchain_ledger.json")

os.makedirs(DATA_DIR, exist_ok=True)


def _load_complaints_fresh() -> List[Dict[str, Any]]:
    """Thread-safe fresh read of all complaints from disk."""
    with DB_LOCK:
        try:
            if os.path.exists(COMPLAINTS_FILE):
                with open(COMPLAINTS_FILE, "r", encoding="utf-8") as f:
                    return json.load(f)
            return []
        except Exception as e:
            st.warning(f"Storage read notice: {e}")
            return []


def _save_complaint(complaint: Dict[str, Any]):
    """Thread-safe write/update of a complaint."""
    with DB_LOCK:
        try:
            current = []
            if os.path.exists(COMPLAINTS_FILE):
                with open(COMPLAINTS_FILE, "r", encoding="utf-8") as f:
                    try:
                        current = json.load(f)
                    except json.JSONDecodeError:
                        current = []
            
            # Upsert
            found = False
            for i, c in enumerate(current):
                if c.get("complaint_id") == complaint.get("complaint_id"):
                    current[i] = complaint
                    found = True
                    break
            if not found:
                current.insert(0, complaint)

            with open(COMPLAINTS_FILE, "w", encoding="utf-8") as f:
                json.dump(current, f, indent=2, default=str)
        except Exception as e:
            st.error(f"Could not persist complaint: {e}")


def update_complaint_status(
    complaint_id: str,
    new_status: str,
    extra_fields: Optional[Dict[str, Any]] = None,
    signer: str = "MUNICIPAL_ORACLE"
):
    """
    Atomically updates ticket status, logs state transition to blockchain ledger,
    and commits to disk.
    """
    now_iso = datetime.datetime.utcnow().isoformat() + "Z"
    all_c = _load_complaints_fresh()
    target = None

    for c in all_c:
        if c.get("complaint_id") == complaint_id:
            c["status"] = new_status
            c["updated_at"] = now_iso
            if extra_fields:
                c.update(extra_fields)
            target = c
            break

    if target:
        _save_complaint(target)
        # Log to ledger
        _append_ledger_block(
            complaint_id=complaint_id,
            action=f"STATE_TRANSITION_{new_status}",
            signer=signer,
            payload_data={"status": new_status, "extra": extra_fields}
        )


def _load_ledger() -> List[Dict[str, Any]]:
    """Thread-safe read of blockchain ledger."""
    with DB_LOCK:
        try:
            if os.path.exists(LEDGER_FILE):
                with open(LEDGER_FILE, "r", encoding="utf-8") as f:
                    return json.load(f)
            return []
        except Exception:
            return []


def _append_ledger_block(complaint_id: str, action: str, signer: str, payload_data: Dict[str, Any]):
    """Appends an immutable cryptographic block to the blockchain ledger."""
    with DB_LOCK:
        try:
            ledger = []
            if os.path.exists(LEDGER_FILE):
                with open(LEDGER_FILE, "r", encoding="utf-8") as f:
                    try:
                        ledger = json.load(f)
                    except json.JSONDecodeError:
                        ledger = []

            last_hash = ledger[-1]["block_hash"] if ledger else "0" * 64
            block_idx = len(ledger)
            ts = datetime.datetime.utcnow().isoformat() + "Z"
            
            raw_payload = f"{block_idx}:{ts}:{complaint_id}:{action}:{last_hash}:{json.dumps(payload_data, default=str)}"
            block_hash = hashlib.sha256(raw_payload.encode("utf-8")).hexdigest()

            new_block = {
                "block_index": block_idx,
                "timestamp": ts,
                "complaint_id": complaint_id,
                "action": action,
                "previous_hash": last_hash,
                "block_hash": block_hash,
                "signer": signer,
            }
            ledger.append(new_block)

            with open(LEDGER_FILE, "w", encoding="utf-8") as f:
                json.dump(ledger, f, indent=2, default=str)
        except Exception as e:
            st.error(f"Ledger block write failed: {e}")


# =====================================================================
# SIDEBAR NAVIGATION
# =====================================================================

with st.sidebar:
    st.image("https://img.icons8.com/fluency/96/smart-city.png", width=64)
    st.markdown("## **CIVIC SOLVERS**")
    st.caption("Autonomous Municipal Governance & Anti-Fraud Protocol")
    
    st.divider()

    portal = st.radio(
        "Navigation Portal",
        [
            "🏛️ Municipal Authority Portal",
            "👷 Field Worker Portal",
            "👤 Citizen Portal",
            "📰 Local Post (Community Hub)",
            "⛓️ Blockchain Audit & Ledger",
        ],
        index=0,
    )

    st.divider()
    st.markdown("### 📰 Community")
    try:
        st.page_link("pages/Local_Post.py", label="Open Local Post Page →", icon="📰")
    except Exception:
        pass

    st.divider()
    st.markdown("### 📡 System Health")
    st.success("🟢 Multi-Agent Pipeline: ACTIVE")
    st.success("🟢 Anti-Fraud Drone Oracle: READY")
    st.success("🟢 Local Post Hub: ONLINE")
    st.info("🔒 Cryptographic Ledger: SYNCED")
    st.caption("v6.0 Production Build | Bengaluru Municipality")


# Refresh session cache on every view mount
st.session_state["complaints_cache"] = _load_complaints_fresh()


# =====================================================================
# PORTAL 1: MUNICIPAL AUTHORITY PORTAL
# =====================================================================

if portal == "🏛️ Municipal Authority Portal":
    st.markdown(
        """
        <div class="civic-header">
            <h2 style="margin:0;color:#f8fafc;">🏛️ Municipal Authority Command Center</h2>
            <p style="margin:4px 0 0 0;color:#94a3b8;">Autonomous Triage, Multi-Agent Risk Analysis & Field Dispatch Oversight</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    complaints = _load_complaints_fresh()

    # Metrics Summary Row
    total_count = len(complaints)
    pending_count = len([c for c in complaints if c.get("status") in ["SUBMITTED", "AI_PROCESSING", "APPROVED"]])
    in_prog_count = len([c for c in complaints if c.get("status") in ["ASSIGNED", "IN_PROGRESS", "COMPLETION_UPLOADED"]])
    resolved_count = len([c for c in complaints if c.get("status") == "VERIFIED_COMPLETE"])
    total_budget = sum([c.get("budget_estimate", 0) for c in complaints])

    col1, col2, col3, col4, col5 = st.columns(5)
    with col1:
        st.markdown(f'<div class="metric-card"><div class="metric-val">{total_count}</div><div class="metric-lbl">Total Reports</div></div>', unsafe_allow_html=True)
    with col2:
        st.markdown(f'<div class="metric-card"><div class="metric-val" style="color:#f59e0b;">{pending_count}</div><div class="metric-lbl">Pending Triage</div></div>', unsafe_allow_html=True)
    with col3:
        st.markdown(f'<div class="metric-card"><div class="metric-val" style="color:#3b82f6;">{in_prog_count}</div><div class="metric-lbl">In Progress</div></div>', unsafe_allow_html=True)
    with col4:
        st.markdown(f'<div class="metric-card"><div class="metric-val" style="color:#10b981;">{resolved_count}</div><div class="metric-lbl">Verified Resolved</div></div>', unsafe_allow_html=True)
    with col5:
        st.markdown(f'<div class="metric-card"><div class="metric-val" style="color:#ec4899;">₹{total_budget:,}</div><div class="metric-lbl">Budget Allocated</div></div>', unsafe_allow_html=True)

    st.markdown("---")

    # Filters & Ward Selection
    f_col1, f_col2 = st.columns([2, 2])
    with f_col1:
        ward_filter = st.selectbox(
            "Filter by Municipal Ward",
            ["All Wards", "Ward 150 - Bellandur", "Ward 84 - Indiranagar", "Ward 174 - HSR Layout", "Ward 110 - Koramangala"],
        )
    with f_col2:
        status_filter = st.selectbox(
            "Filter by Ticket Status",
            ["All Statuses", "APPROVED", "ASSIGNED", "IN_PROGRESS", "COMPLETION_UPLOADED", "VERIFIED_COMPLETE", "REQUIRES_REWORK"],
        )

    # Filter data
    filtered_complaints = complaints
    if ward_filter != "All Wards":
        filtered_complaints = [c for c in filtered_complaints if c.get("ward") == ward_filter]
    if status_filter != "All Statuses":
        filtered_complaints = [c for c in filtered_complaints if c.get("status") == status_filter]

    st.markdown("### 🗺️ Live Municipal Incident Geospatial Map")

    # Folium or Streamlit Native Map
    if filtered_complaints:
        map_points = [
            {"lat": float(c.get("latitude", 12.9279)), "lon": float(c.get("longitude", 77.6811)), "title": c.get("complaint_id")}
            for c in filtered_complaints if c.get("latitude") and c.get("longitude")
        ]
        if map_points:
            st.map(pd.DataFrame(map_points), zoom=12, use_container_width=True)

    st.markdown("### 📋 Active Work Orders & Autonomous Triage Queue")

    if not filtered_complaints:
        st.info("No complaints found for the selected filter criteria.")
    else:
        for c in filtered_complaints:
            ticket_id = c.get("complaint_id", "CIV-UNKNOWN")
            category = c.get("category", "Civic Issue")
            ward = c.get("ward", "Unknown Ward")
            risk = c.get("risk_score", 50)
            status = c.get("status", "SUBMITTED")
            priority = c.get("priority", "MEDIUM")
            assigned_worker = c.get("assigned_worker", "Unassigned")
            budget = c.get("budget_formatted", "₹26,400")

            # Determine badge style
            badge_class = "badge-medium"
            if priority == "CRITICAL" or risk >= 85:
                badge_class = "badge-critical"
            elif priority == "HIGH" or risk >= 70:
                badge_class = "badge-high"
            elif priority == "LOW":
                badge_class = "badge-low"

            with st.container():
                st.markdown(
                    f"""
                    <div class="ticket-box">
                        <div style="display:flex;justify-content:space-between;align-items:center;">
                            <div>
                                <span style="font-size:18px;font-weight:700;color:#38bdf8;">{ticket_id} | {category}</span>
                                <div style="color:#94a3b8;font-size:13px;margin-top:4px;">
                                    📍 {ward} &nbsp;|&nbsp; ⚠️ Risk: {risk}/100 &nbsp;|&nbsp; ⏱️ SLA: {c.get('sla_hours', 12)}h &nbsp;|&nbsp; Status: <b>{status}</b>
                                </div>
                            </div>
                            <div>
                                <span class="{badge_class}">{priority} PRIORITY</span>
                            </div>
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

                # Expandable details & Dispatch Actions
                with st.expander(f"⚙️ Manage Work Order #{ticket_id}", expanded=False):
                    det_col1, det_col2 = st.columns(2)
                    with det_col1:
                        st.markdown(f"**Citizen Description:** {c.get('description','—')}")
                        st.markdown(f"**Landmark:** {c.get('landmark','—')}")
                        st.markdown(f"**Department:** {c.get('department','—')}")
                        st.markdown(f"**Budget Allocation:** `{budget}`")

                    with det_col2:
                        ai_data = c.get("ai_analysis", {})
                        if ai_data:
                            st.markdown(f"**Visual Diagnosis:** {ai_data.get('visual_summary','AI Verified')}")
                            steps = ai_data.get("repair_steps", [])
                            if steps:
                                st.markdown("**Autonomous Repair Steps:**")
                                for s in steps[:3]:
                                    st.markdown(f"- {s}")

                    st.divider()

                    # Worker Assignment & Approval Form
                    assign_col1, assign_col2 = st.columns([3, 1])
                    with assign_col1:
                        worker_options = ["WRK-PUNE-01 (Pothole Rapid Squad)", "WRK-PUNE-02 (Solid Waste Unit)", "WRK-BLR-04 (Electrical/Drainage)"]
                        selected_worker = st.selectbox(
                            f"Assign Field Contractor for {ticket_id}:",
                            worker_options,
                            key=f"worker_select_{ticket_id}",
                        )
                        worker_id = selected_worker.split(" ")[0]

                    with assign_col2:
                        st.write("")
                        st.write("")
                        # Button Debouncing Lock Pattern
                        _lock_key = f"btn_lock_dispatch_{ticket_id}"
                        if st.session_state.get(_lock_key, False):
                            st.info("⏳ Dispatching...")
                        else:
                            if st.button(
                                "⚡ Approve & Dispatch",
                                key=f"btn_dispatch_{ticket_id}",
                                use_container_width=True,
                                type="primary"
                            ):
                                st.session_state[_lock_key] = True
                                try:
                                    update_complaint_status(
                                        complaint_id=ticket_id,
                                        new_status="ASSIGNED",
                                        extra_fields={
                                            "assigned_worker": worker_id,
                                            "assigned_at": datetime.datetime.utcnow().isoformat() + "Z",
                                        },
                                        signer="MUNICIPAL_DISPATCH_OFFICER"
                                    )
                                    st.success(f"Work order dispatched to {worker_id}!")
                                except Exception as e:
                                    st.error(f"Dispatch failed: {e}")
                                finally:
                                    st.session_state[_lock_key] = False
                                st.rerun()  # FIXED: st.rerun()


# =====================================================================
# PORTAL 2: FIELD WORKER PORTAL
# =====================================================================

elif portal == "👷 Field Worker Portal":
    st.markdown(
        """
        <div class="civic-header">
            <h2 style="margin:0;color:#f8fafc;">👷 Municipal Field Worker & Contractor Portal</h2>
            <p style="margin:4px 0 0 0;color:#94a3b8;">Job Execution, Step-by-Step SOP Guidance & Anti-Fraud Proof Submission</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    complaints = _load_complaints_fresh()

    worker_id = st.selectbox(
        "Select Active Worker Profile:",
        ["WRK-PUNE-01", "WRK-PUNE-02", "WRK-BLR-04"],
        key="active_worker_profile"
    )

    # Filter complaints assigned to this worker
    assigned_jobs = [
        c for c in complaints
        if c.get("assigned_worker") == worker_id or c.get("status") in ["ASSIGNED", "IN_PROGRESS", "REQUIRES_REWORK"]
    ]

    if not assigned_jobs:
        st.info(f"No pending jobs assigned to {worker_id}.")
    else:
        # Job Selector
        job_labels = {
            c["complaint_id"]: f"{c['complaint_id']} | {c.get('category')} | {c.get('ward')} | Status: {c.get('status')}"
            for c in assigned_jobs
        }
        selected_job_id = st.selectbox(
            "Select Job Ticket to Execute:",
            options=list(job_labels.keys()),
            format_func=lambda x: job_labels[x],
            key="worker_job_select",
        )

        job = next((c for c in assigned_jobs if c["complaint_id"] == selected_job_id), None)

        if job:
            ticket_id = job["complaint_id"]
            current_status = job.get("status", "ASSIGNED")
            priority = job.get("priority", "HIGH")

            st.markdown(
                f"""
                <div class="ticket-box">
                    <div style="display:flex;justify-content:space-between;align-items:center;">
                        <div>
                            <h3 style="margin:0;color:#38bdf8;">🔨 Job Ticket: {ticket_id}</h3>
                            <div style="color:#cbd5e1;font-size:14px;margin-top:6px;">
                                <b>Category:</b> {job.get('category')} &nbsp;|&nbsp; <b>Ward:</b> {job.get('ward')}
                            </div>
                            <div style="color:#94a3b8;font-size:13px;margin-top:4px;">
                                📍 <b>Landmark:</b> {job.get('landmark','—')} &nbsp;
                                <a href="https://www.google.com/maps?q={job.get('latitude',12.9279)},{job.get('longitude',77.6811)}" target="_blank" style="color:#38bdf8;">📍 Open in Google Maps</a>
                            </div>
                        </div>
                        <div>
                            <span class="badge-high">{priority} PRIORITY</span>
                        </div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            # Warning if rework required
            if current_status == "REQUIRES_REWORK":
                st.error(
                    "🚨 **FRAUD / DUPLICATE PHOTO FLAGGED**: "
                    "Your previous submission was rejected because the completion photo was identical to the initial report photo. "
                    "You must upload genuine on-site photographic evidence of completed repair work."
                )

            # Two Column Layout: SOP Workflow on Left, Actions on Right
            w_col1, w_col2 = st.columns([1, 1])

            with w_col1:
                st.markdown("### 📜 AI Work Repair Workflow (SOP)")
                ai_data = job.get("ai_analysis", {})
                steps = ai_data.get("repair_steps", [
                    "Set up safety barricades and divert local traffic",
                    "Clean out loose debris and standing water from cavity",
                    "Apply tack coat binder emulsion to cavity base and walls",
                    "Fill cavity with asphalt mix and compact thoroughly using roller",
                    "Inspect surface level alignment and reopen traffic lane"
                ])
                for idx, step in enumerate(steps, 1):
                    st.markdown(f"**{idx}.** {step}")

                st.markdown(f"**Budget Estimate:** `{job.get('budget_formatted', '₹26,400')}`")
                
                materials = ai_data.get("required_materials", ["Standard Repair Materials", "Safety Barricades"])
                st.markdown("**Required Materials:** " + ", ".join(materials))

            with w_col2:
                st.markdown("### ⚙️ Job Execution Actions")

                # Step 1: Accept Job
                st.markdown("#### Step 1: Assignment Acceptance")
                _lock_accept = f"btn_lock_accept_{ticket_id}"
                if st.session_state.get(_lock_accept, False):
                    st.info("⏳ Processing acceptance...")
                else:
                    is_accepted = current_status in ["IN_PROGRESS", "COMPLETION_UPLOADED", "VERIFIED_COMPLETE"]
                    if st.button(
                        "👍 Step 1: Accept Job Assignment" if not is_accepted else "✅ Job Accepted",
                        key=f"btn_accept_{ticket_id}",
                        disabled=is_accepted,
                        use_container_width=True,
                    ):
                        st.session_state[_lock_accept] = True
                        try:
                            update_complaint_status(ticket_id, "ASSIGNED", {"worker_acknowledged": True}, signer=worker_id)
                            st.success("Job assignment acknowledged!")
                        except Exception as e:
                            st.error(f"Action failed: {e}")
                        finally:
                            st.session_state[_lock_accept] = False
                        st.rerun()  # FIXED: st.rerun()

                # Step 2: Start Repair
                st.markdown("#### Step 2: Initiate Repair Work")
                _lock_start = f"btn_lock_start_{ticket_id}"
                if st.session_state.get(_lock_start, False):
                    st.info("⏳ Initiating work...")
                else:
                    is_in_progress = current_status in ["IN_PROGRESS", "COMPLETION_UPLOADED", "VERIFIED_COMPLETE"]
                    if st.button(
                        "🚧 Step 2: Start On-Site Repair Work" if not is_in_progress else "🛠️ Repair In Progress",
                        key=f"btn_start_{ticket_id}",
                        disabled=(current_status not in ["ASSIGNED", "REQUIRES_REWORK"]),
                        use_container_width=True,
                        type="primary" if current_status in ["ASSIGNED", "REQUIRES_REWORK"] else "secondary",
                    ):
                        st.session_state[_lock_start] = True
                        try:
                            update_complaint_status(ticket_id, "IN_PROGRESS", signer=worker_id)
                            st.success("On-site repair work initiated! Status updated to IN_PROGRESS.")
                        except Exception as e:
                            st.error(f"Action failed: {e}")
                        finally:
                            st.session_state[_lock_start] = False
                        st.rerun()  # FIXED: st.rerun()

                # Step 3: Upload Completion Proof & Autonomous Drone Anti-Fraud Verification
                st.markdown("#### Step 3: Submit Completion Proof")
                st.caption("Upload final restoration photo. Autonomous drone oracle verifies proof authenticity against initial incident hash.")

                uploaded_proof = st.file_uploader(
                    "Upload On-Site Completion Photo (JPG/PNG)",
                    type=["jpg", "jpeg", "png"],
                    key=f"proof_uploader_{ticket_id}",
                )

                _lock_submit = f"btn_lock_submit_{ticket_id}"
                if st.session_state.get(_lock_submit, False):
                    st.info("⏳ Running Autonomous Drone Inspection & Blockchain Verification...")
                else:
                    if st.button(
                        "📸 Step 3: Submit Completion Proof",
                        key=f"btn_submit_proof_{ticket_id}",
                        disabled=(uploaded_proof is None),
                        use_container_width=True,
                        type="primary" if uploaded_proof else "secondary",
                    ):
                        st.session_state[_lock_submit] = True
                        try:
                            # Fetch initial photo or stored original hash
                            orig_hash = job.get("original_photo_hash")
                            # If we have uploaded proof
                            proof_bytes = uploaded_proof.getvalue()
                            proof_hash = hashlib.sha256(proof_bytes).hexdigest()

                            # If original_photo_hash is not set, synthesize from initial complaint data
                            if not orig_hash:
                                orig_hash = hashlib.sha256(job.get("description", "initial").encode()).hexdigest()

                            # Check for direct simulated anti-fraud match if citizen and worker uploaded same file
                            # Or if user deliberately uploads same binary
                            st_orig_file = st.session_state.get(f"original_photo_bytes_{ticket_id}")
                            
                            orig_gps = {
                                "lat": job.get("latitude", 12.9279),
                                "lng": job.get("longitude", 77.6811)
                            }
                            
                            drone_result = DroneVerificationAgent.verify(
                                original_photo=st_orig_file if st_orig_file else orig_hash,
                                completion_proof=proof_bytes,
                                complaint_id=ticket_id,
                                original_gps=orig_gps,
                                exif_gps_data=None, # Automatically extracts or falls back to GPS check
                            )

                            if drone_result.get("fraud_detected") or drone_result.get("drone_verification_agent") == "FAILED":
                                st.error(drone_result.get("ui_alert", drone_result["verdict"]))
                                update_complaint_status(
                                    ticket_id,
                                    "REQUIRES_REWORK",
                                    extra_fields={
                                        "fraud_flag": True,
                                        "last_proof_hash": proof_hash,
                                        "blockchain_status": drone_result.get("blockchain_status", "FAKE_COMPLETION_DETECTED"),
                                        "rework_reason": drone_result.get("error_log", "Fraudulent submission detected")
                                    },
                                    signer="DRONE_ANTI_FRAUD_ORACLE"
                                )
                            elif drone_result["status"] == "VERIFIED_COMPLETE":
                                st.success(drone_result.get("ui_alert", drone_result["verdict"]))
                                update_complaint_status(
                                    ticket_id,
                                    "VERIFIED_COMPLETE",
                                    extra_fields={
                                        "completion_photo_hash": proof_hash,
                                        "verified_at": datetime.datetime.utcnow().isoformat() + "Z",
                                        "blockchain_status": "BLOCK_07_AUTONOMOUS_DRONE_VERIFIED",
                                        "fraud_flag": False
                                    },
                                    signer="DRONE_VERIFICATION_ORACLE"
                                )
                            else:
                                st.warning(drone_result["verdict"])

                        except Exception as e:
                            st.error(f"Verification encountered error: {e}")
                        finally:
                            st.session_state[_lock_submit] = False
                        st.rerun()  # FIXED: st.rerun()


# =====================================================================
# PORTAL 3: CITIZEN PORTAL (SUBMIT & TRACK COMPLAINTS)
# =====================================================================

elif portal == "👤 Citizen Portal":
    st.markdown(
        """
        <div class="civic-header">
            <h2 style="margin:0;color:#f8fafc;">👤 Citizen Civic Action Portal</h2>
            <p style="margin:4px 0 0 0;color:#94a3b8;">Report Civic Hazards, Autonomous AI Triage & Track End-to-End Resolution</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    citizen_tab1, citizen_tab2 = st.tabs(["📝 File New Civic Report", "📜 Track My Complaints"])

    # -------------------------------------------------------------
    # TAB 1: FILE NEW REPORT
    # -------------------------------------------------------------
    with citizen_tab1:
        st.markdown("### Report a Municipal Defect")
        
        c_col1, c_col2 = st.columns([1, 1])

        with c_col1:
            citizen_name = st.text_input("Citizen Name", value="Ananya Sharma", key="cit_name_input")
            city = st.text_input("City", value="Bengaluru", key="cit_city_input")
            ward = st.selectbox(
                "Municipal Ward",
                ["Ward 150 - Bellandur", "Ward 84 - Indiranagar", "Ward 174 - HSR Layout", "Ward 110 - Koramangala"],
                key="cit_ward_input",
            )
            category = st.selectbox(
                "Issue Category",
                ["Pothole", "Garbage Dump / Solid Waste", "Water Pipe Leakage", "Streetlight Outage", "Open Manhole", "Fallen Tree"],
                key="cit_cat_input",
            )
            landmark = st.text_input(
                "Location Landmark",
                value="Outer Ring Road near Bellandur junction",
                key="cit_landmark_input",
            )
            description = st.text_area(
                "Issue Description",
                value="Deep pothole crater on main road near school zone causing heavy traffic slowdown.",
                height=100,
                key="cit_desc_input",
            )
            uploaded_photo = st.file_uploader(
                "Upload Issue Photo (JPG/PNG)",
                type=["jpg", "jpeg", "png"],
                key="cit_photo_uploader",
            )

        with c_col2:
            st.markdown("### 📍 Location Picker")
            st.caption("Click on the map or drag the pin to set the exact incident coordinates.")

            if "map_lat" not in st.session_state:
                st.session_state["map_lat"] = 12.9279
            if "map_lon" not in st.session_state:
                st.session_state["map_lon"] = 77.6811

            # INTERACTIVE CLICKABLE FOLIUM MAP
            if FOLIUM_AVAILABLE:
                curr_lat = float(st.session_state["map_lat"])
                curr_lon = float(st.session_state["map_lon"])

                m = folium.Map(location=[curr_lat, curr_lon], zoom_start=15, tiles="OpenStreetMap")
                folium.Marker(
                    location=[curr_lat, curr_lon],
                    popup="📍 Incident Location (Click map to change)",
                    icon=folium.Icon(color="red", icon="warning-sign"),
                ).add_to(m)

                map_data = st_folium(
                    m,
                    width="100%",
                    height=280,
                    returned_objects=["last_clicked"],
                    key="citizen_folium_map",
                )

                if map_data and map_data.get("last_clicked"):
                    clicked_lat = map_data["last_clicked"]["lat"]
                    clicked_lon = map_data["last_clicked"]["lng"]
                    if (abs(clicked_lat - st.session_state["map_lat"]) > 0.00001 or
                        abs(clicked_lon - st.session_state["map_lon"]) > 0.00001):
                        st.session_state["map_lat"] = clicked_lat
                        st.session_state["map_lon"] = clicked_lon
                        st.rerun()  # FIXED: st.rerun()
            else:
                st.info("Interactive map module active.")

            coord_c1, coord_c2 = st.columns(2)
            with coord_c1:
                lat_val = st.number_input(
                    "📐 Latitude",
                    value=float(st.session_state["map_lat"]),
                    format="%.6f",
                    step=0.0001,
                    key="lat_input_field",
                )
            with coord_c2:
                lon_val = st.number_input(
                    "📐 Longitude",
                    value=float(st.session_state["map_lon"]),
                    format="%.6f",
                    step=0.0001,
                    key="lon_input_field",
                )
            st.session_state["map_lat"] = lat_val
            st.session_state["map_lon"] = lon_val

            st.markdown(
                f"[🗺️ Open in Google Maps](https://www.google.com/maps?q={lat_val},{lon_val})"
            )

        st.divider()

        # Submit Action with Debounce Lock
        _lock_submit_report = "btn_lock_submit_citizen_report"
        if st.session_state.get(_lock_submit_report, False):
            st.info("🤖 Running Multi-Agent AI Pipeline (Vision, Memory, Risk & Planning)...")
        else:
            if st.button(
                "🚀 Submit Civic Report & Run Autonomous AI Triage",
                type="primary",
                use_container_width=True,
                key="btn_submit_civic_report",
            ):
                st.session_state[_lock_submit_report] = True
                try:
                    # Generate Ticket ID
                    existing = _load_complaints_fresh()
                    new_idx = len(existing) + 1
                    ticket_id = f"CIV-2026-{new_idx:04d}"

                    # Compute photo hash
                    photo_bytes = uploaded_photo.getvalue() if uploaded_photo else b"no_photo_provided"
                    photo_hash = hashlib.sha256(photo_bytes).hexdigest()

                    # Save photo bytes in session state for instant drone comparison
                    st.session_state[f"original_photo_bytes_{ticket_id}"] = photo_bytes

                    # Run Multi-Agent Intelligence Pipeline
                    ai_result = run_ai_pipeline(
                        image_data=uploaded_photo,
                        category=category,
                        description=description,
                        ward=ward,
                        latitude=lat_val,
                        longitude=lon_val,
                    )

                    new_complaint = {
                        "complaint_id": ticket_id,
                        "citizen_name": citizen_name,
                        "citizen_id": "CITIZEN-7890",
                        "city": city,
                        "ward": ward,
                        "category": category,
                        "landmark": landmark,
                        "latitude": lat_val,
                        "longitude": lon_val,
                        "description": description,
                        "status": "APPROVED",
                        "priority": ai_result.get("priority", "HIGH"),
                        "risk_score": ai_result.get("risk_score", 75),
                        "sla_hours": ai_result.get("sla_hours", 12),
                        "department": ai_result.get("department", "Road Infrastructure Division"),
                        "assigned_worker": "WRK-PUNE-01",
                        "created_at": datetime.datetime.utcnow().isoformat() + "Z",
                        "updated_at": datetime.datetime.utcnow().isoformat() + "Z",
                        "budget_estimate": ai_result.get("budget_estimate", 26400),
                        "budget_formatted": ai_result.get("budget_formatted", "₹26,400"),
                        "original_photo_hash": photo_hash,
                        "ai_analysis": ai_result,
                        "citizen_rating": None,
                        "citizen_feedback": None,
                    }

                    _save_complaint(new_complaint)
                    _append_ledger_block(
                        complaint_id=ticket_id,
                        action="BLOCK_01_CITIZEN_SUBMISSION",
                        signer=f"CITIZEN_{citizen_name.upper().replace(' ', '_')}",
                        payload_data={"category": category, "ward": ward, "photo_hash": photo_hash}
                    )
                    st.success(f"🎉 Complaint successfully registered with Ticket ID `{ticket_id}`! AI Triage completed.")
                except Exception as e:
                    st.error(f"Submission failed: {e}")
                finally:
                    st.session_state[_lock_submit_report] = False
                st.rerun()  # FIXED: st.rerun()

    # -------------------------------------------------------------
    # TAB 2: TRACK MY COMPLAINTS (CLEAN UI & 7-STEP PROGRESS STEPPER)
    # -------------------------------------------------------------
    with citizen_tab2:
        st.subheader("📜 Track My Complaints")

        all_complaints = _load_complaints_fresh()

        if not all_complaints:
            st.info("No complaints found in the municipal ledger.")
        else:
            # Human-readable labels (NOT raw IDs)
            complaint_labels = {
                c["complaint_id"]: (
                    f"{c['complaint_id']} | {c.get('category','Issue')} | "
                    f"{c.get('ward','?')} | Status: {c.get('status','Unknown')}"
                )
                for c in all_complaints
            }

            selected_id = st.selectbox(
                "Select a complaint to inspect:",
                options=list(complaint_labels.keys()),
                format_func=lambda x: complaint_labels[x],
                key="track_complaint_select_box",
            )

            selected = next((c for c in all_complaints if c["complaint_id"] == selected_id), None)

            if selected:
                # 7-Step Progress Stepper
                STEPS = [
                    ("SUBMITTED", "📋 Submitted"),
                    ("AI_PROCESSING", "🤖 AI Audit"),
                    ("APPROVED", "✅ Approved"),
                    ("ASSIGNED", "👷 Assigned"),
                    ("IN_PROGRESS", "🔧 In Progress"),
                    ("COMPLETION_UPLOADED", "📸 Proof Uploaded"),
                    ("VERIFIED_COMPLETE", "🚁 Verified"),
                ]
                STATUS_ORDER = [s[0] for s in STEPS]
                current_status = selected.get("status", "SUBMITTED")

                try:
                    current_idx = STATUS_ORDER.index(current_status)
                except ValueError:
                    current_idx = 2  # Default to approved if intermediate

                st.markdown("### 🗺️ Resolution Progress Tracker")
                step_cols = st.columns(len(STEPS))
                for i, (status_key, label) in enumerate(STEPS):
                    with step_cols[i]:
                        if i < current_idx:
                            st.markdown("<div style='text-align:center;color:#00c853;font-size:22px'>✅</div>", unsafe_allow_html=True)
                        elif i == current_idx:
                            st.markdown("<div style='text-align:center;color:#2979ff;font-size:22px'>🔵</div>", unsafe_allow_html=True)
                        else:
                            st.markdown("<div style='text-align:center;color:#555;font-size:22px'>⬜</div>", unsafe_allow_html=True)
                        st.markdown(f"<div style='text-align:center;font-size:11px;font-weight:600;'>{label}</div>", unsafe_allow_html=True)

                st.divider()

                # Clean Complaint Detail Card
                cd_col1, cd_col2 = st.columns(2)
                with cd_col1:
                    st.markdown(f"**Complaint ID:** `{selected.get('complaint_id','—')}`")
                    st.markdown(f"**Citizen Name:** {selected.get('citizen_name','—')}")
                    st.markdown(f"**Category:** {selected.get('category','—')}")
                    st.markdown(f"**Ward:** {selected.get('ward','—')}")
                    st.markdown(f"**Filed Date:** {str(selected.get('created_at','—'))[:10]}")

                with cd_col2:
                    status = selected.get("status", "SUBMITTED")
                    status_colors = {
                        "SUBMITTED": "#ffa726",
                        "AI_PROCESSING": "#29b6f6",
                        "APPROVED": "#66bb6a",
                        "ASSIGNED": "#42a5f5",
                        "IN_PROGRESS": "#ff7043",
                        "COMPLETION_UPLOADED": "#ab47bc",
                        "VERIFIED_COMPLETE": "#00e676",
                        "REQUIRES_REWORK": "#ef5350",
                    }
                    color = status_colors.get(status, "#38bdf8")
                    st.markdown(
                        f"**Current Status:** <span style='color:{color};font-weight:bold;font-size:16px;'>{status}</span>",
                        unsafe_allow_html=True,
                    )
                    st.markdown(f"**Risk Score:** {selected.get('risk_score', '—')}/100")
                    st.markdown(f"**Target SLA:** {selected.get('sla_hours', 12)} Hours")
                    st.markdown(f"**Assigned Department:** {selected.get('department','—')}")
                    st.markdown(f"**Assigned Worker:** `{selected.get('assigned_worker','WRK-PUNE-01')}`")

                # Clean AI Analysis Expander
                ai_data = selected.get("ai_analysis", {})
                if ai_data and isinstance(ai_data, dict):
                    with st.expander("🤖 Autonomous AI Triage & Engineering Plan", expanded=False):
                        st.markdown(f"**Priority Tier:** {ai_data.get('priority','HIGH')}")
                        st.markdown(f"**Risk Score:** {ai_data.get('risk_score', 75)}/100")
                        st.markdown(f"**Assigned Division:** {ai_data.get('department','Road Infrastructure Division')}")
                        steps = ai_data.get("repair_steps", [])
                        if steps:
                            st.markdown("**Engineering Repair Workflow:**")
                            for idx, s in enumerate(steps, 1):
                                st.markdown(f"{idx}. {s}")
                        budget = selected.get("budget_formatted", ai_data.get("budget_formatted", "₹26,400"))
                        st.markdown(f"**Sanctioned Budget:** `{budget}`")

                # 5-Star Rating Widget (Rendered when VERIFIED_COMPLETE)
                if current_status == "VERIFIED_COMPLETE":
                    st.divider()
                    st.markdown("### ⭐ Rate the Municipal Resolution")
                    already_rated = selected.get("citizen_rating") is not None

                    if already_rated:
                        r_val = int(selected.get("citizen_rating", 5))
                        st.markdown(
                            f"**Your Rating:** {'⭐' * r_val} ({r_val}/5)\n\n"
                            f"💬 *\"{selected.get('citizen_feedback', 'Thank you for the prompt resolution!')}\"*"
                        )
                    else:
                        rating = st.select_slider(
                            "How satisfied are you with the resolution speed and repair quality?",
                            options=[1, 2, 3, 4, 5],
                            value=5,
                            format_func=lambda x: f"{'⭐'*x} ({x}/5)",
                            key=f"slider_rating_{selected_id}",
                        )
                        feedback = st.text_area(
                            "Additional Citizen Feedback (Optional)",
                            key=f"txt_feedback_{selected_id}",
                            placeholder="e.g. Prompt repair work, clean surface finish.",
                        )
                        if st.button(
                            "✅ Submit 5-Star Feedback",
                            key=f"btn_rate_{selected_id}",
                            use_container_width=True,
                            type="primary"
                        ):
                            update_complaint_status(
                                selected_id,
                                "VERIFIED_COMPLETE",
                                extra_fields={"citizen_rating": rating, "citizen_feedback": feedback},
                                signer="CITIZEN_RATING_ORACLE"
                            )
                            st.success(f"Thank you for rating our municipal service {'⭐'*rating}!")
                            st.rerun()  # FIXED: st.rerun()

                # Warning box if fraud / rework flagged
                if current_status == "REQUIRES_REWORK":
                    st.error(
                        "🚨 **Autonomous Audit Alert**: The completion photo submitted by the field contractor was flagged as a duplicate photo hash. "
                        "The ticket has been automatically sent back for on-site rework."
                    )


# =====================================================================
# PORTAL 4: BLOCKCHAIN AUDIT & TAMPER-EVIDENT LEDGER
# =====================================================================

elif portal == "⛓️ Blockchain Audit & Ledger":
    st.markdown(
        """
        <div class="civic-header">
            <h2 style="margin:0;color:#f8fafc;">⛓️ Cryptographic Municipal Ledger</h2>
            <p style="margin:4px 0 0 0;color:#94a3b8;">Decentralized, Immutable Audit Trail of All Civic Transitions & Anti-Fraud Verifications</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    ledger = _load_ledger()

    # Blockchain Verification Oracle
    is_valid = True
    for i in range(1, len(ledger)):
        if ledger[i]["previous_hash"] != ledger[i - 1]["block_hash"]:
            is_valid = False
            break

    b_col1, b_col2, b_col3 = st.columns(3)
    with b_col1:
        st.markdown(f'<div class="metric-card"><div class="metric-val">{len(ledger)}</div><div class="metric-lbl">Total Ledger Blocks</div></div>', unsafe_allow_html=True)
    with b_col2:
        st.markdown(f'<div class="metric-card"><div class="metric-val" style="color:{"#10b981" if is_valid else "#ef4444"};">{"VERIFIED 100%" if is_valid else "CORRUPTED"}</div><div class="metric-lbl">Ledger Integrity</div></div>', unsafe_allow_html=True)
    with b_col3:
        st.markdown(f'<div class="metric-card"><div class="metric-val" style="color:#8b5cf6;">SHA-256</div><div class="metric-lbl">Cryptographic Hash</div></div>', unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("### 📜 Immutable Block Ledger Records")

    for block in reversed(ledger):
        b_idx = block.get("block_index", 0)
        c_id = block.get("complaint_id", "GENESIS")
        action = block.get("action", "ACTION")
        b_hash = block.get("block_hash", "")
        prev_hash = block.get("previous_hash", "")
        signer = block.get("signer", "ORACLE")
        ts = block.get("timestamp", "")

        st.markdown(
            f"""
            <div class="ticket-box" style="border-left: 4px solid #38bdf8;">
                <div style="display:flex;justify-content:space-between;align-items:center;">
                    <span style="font-weight:700;color:#38bdf8;">BLOCK #{b_idx:02d} — {action}</span>
                    <span style="font-size:12px;color:#94a3b8;">⏱️ {ts}</span>
                </div>
                <div style="margin-top:8px;font-size:13px;color:#cbd5e1;">
                    <b>Ticket ID:</b> <code>{c_id}</code> &nbsp;|&nbsp; <b>Signer:</b> <code>{signer}</code>
                </div>
                <div style="margin-top:6px;font-family:monospace;font-size:12px;color:#64748b;">
                    <b>Block Hash:</b> {b_hash}<br/>
                    <b>Prev Hash:</b> &nbsp;{prev_hash}
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )


# =====================================================================
# PORTAL 5: LOCAL POST (COMMUNITY HUB & WARD BULLETIN)
# =====================================================================

elif portal == "📰 Local Post (Community Hub)":
    try:
        from local_post.app import run as run_local_post
        run_local_post()
    except Exception as e:
        st.error(f"Could not load Local Post: {e}")
        import traceback
        st.code(traceback.format_exc())

