"""
Civic Solvers - Autonomous Civic Issue Management System Dashboard.
Persona-Based Navigation: Citizen Portal, Authority Command Center, Field Worker Portal.
"""

import io
import os
import json
from datetime import datetime, timezone
from PIL import Image, ImageDraw

import streamlit as st
import folium
from streamlit_folium import st_folium

from src.models import ComplaintStatus, ComplaintMaster
from src.engine import CivicSolversEngine
from src.agents import hash_image_bytes
from src.geo_analytics import render_ward_heatmap, render_sla_metrics_chart
import seed_data

# --- Streamlit Page Configuration ---
st.set_page_config(
    page_title="Civic Solvers | Autonomous Civic Management",
    page_icon="🏙️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- Custom Dark-Mode Glassmorphism CSS ---
st.markdown("""
<style>
    /* Global Theme Overrides */
    .stApp {
        background-color: #0F172A;
        color: #F8FAFC;
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }
    
    /* Header Container */
    .main-header {
        background: linear-gradient(135deg, #1E293B 0%, #0F172A 100%);
        border: 1px solid #334155;
        border-radius: 16px;
        padding: 24px 32px;
        margin-bottom: 24px;
        box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.5);
    }
    .header-title {
        font-size: 2.2rem;
        font-weight: 800;
        background: linear-gradient(90deg, #38BDF8 0%, #818CF8 50%, #C084FC 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin: 0;
    }
    .header-subtitle {
        color: #94A3B8;
        font-size: 1.05rem;
        margin-top: 6px;
    }

    /* Custom Glassmorphic Cards */
    .glass-card {
        background: rgba(30, 41, 59, 0.75);
        backdrop-filter: blur(12px);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 14px;
        padding: 20px;
        margin-bottom: 16px;
        transition: transform 0.2s ease, border-color 0.2s ease;
    }
    .glass-card:hover {
        border-color: #38BDF8;
        transform: translateY(-2px);
    }

    /* Status Badges */
    .badge {
        display: inline-block;
        padding: 4px 12px;
        border-radius: 9999px;
        font-size: 0.8rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    .badge-critical { background: rgba(244, 63, 94, 0.2); color: #F43F5E; border: 1px solid #F43F5E; }
    .badge-high { background: rgba(245, 158, 11, 0.2); color: #F59E0B; border: 1px solid #F59E0B; }
    .badge-medium { background: rgba(56, 189, 248, 0.2); color: #38BDF8; border: 1px solid #38BDF8; }
    .badge-success { background: rgba(16, 185, 129, 0.2); color: #10B981; border: 1px solid #10B981; }

    /* Progress Stepper Bar */
    .stepper-container {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin: 20px 0;
        position: relative;
    }
    .stepper-item {
        flex: 1;
        text-align: center;
        position: relative;
        z-index: 2;
    }
    .step-circle {
        width: 38px;
        height: 38px;
        border-radius: 50%;
        background: #1E293B;
        border: 2px solid #475569;
        display: flex;
        align-items: center;
        justify-content: center;
        margin: 0 auto 8px auto;
        font-weight: 700;
        font-size: 0.9rem;
        color: #94A3B8;
    }
    .step-active .step-circle {
        background: #38BDF8;
        border-color: #38BDF8;
        color: #0F172A;
        box-shadow: 0 0 15px rgba(56, 189, 248, 0.5);
    }
    .step-complete .step-circle {
        background: #10B981;
        border-color: #10B981;
        color: #0F172A;
    }
    .step-label {
        font-size: 0.75rem;
        font-weight: 600;
        color: #64748B;
    }
    .step-active .step-label { color: #38BDF8; }
    .step-complete .step-label { color: #10B981; }

    /* Gamification Badge */
    .reward-badge {
        background: linear-gradient(135deg, #F59E0B 0%, #D97706 100%);
        color: #FFFFFF;
        padding: 10px 18px;
        border-radius: 12px;
        font-weight: 800;
        font-size: 0.95rem;
        display: inline-flex;
        align-items: center;
        gap: 8px;
        box-shadow: 0 4px 14px rgba(245, 158, 11, 0.4);
    }
</style>
""", unsafe_allow_html=True)

# --- Initialize Engine Singleton with Auto-Seeding for Ephemeral Containers ---
@st.cache_resource
def get_engine():
    c_path = "data/complaints.json"
    l_path = "data/blockchain_ledger.json"

    need_seed = False
    if not os.path.exists(c_path) or not os.path.exists(l_path):
        need_seed = True
    else:
        try:
            with open(c_path, "r", encoding="utf-8") as f:
                c_data = json.load(f)
                if not c_data:
                    need_seed = True
        except Exception:
            need_seed = True

    if need_seed:
        try:
            seed_data.seed()
        except Exception:
            pass

    return CivicSolversEngine(
        storage_path=c_path,
        ledger_path=l_path
    )

engine = get_engine()

# Helper for synthetic demo photo generation when no upload provided
def get_demo_image_bytes(label: str = "CIVIC ISSUE DEMO PHOTO") -> bytes:
    img = Image.new("RGB", (600, 400), color=(30, 41, 59))
    draw = ImageDraw.Draw(img)
    draw.rectangle([30, 30, 570, 370], outline=(56, 189, 248), width=4)
    draw.text((60, 180), f"CIVIC SOLVERS DEMO EVIDENCE: {label}", fill=(241, 245, 249))
    buf = io.BytesIO()
    img.save(buf, format="JPEG")
    return buf.getvalue()


# --- Top Header ---
st.markdown("""
<div class="main-header">
    <div class="header-title">🏙️ Civic Solvers</div>
    <div class="header-subtitle">Autonomous Civic Issue Management Engine with Multi-Agent AI & Cryptographic Blockchain Audit</div>
</div>
""", unsafe_allow_html=True)

# --- Top Navigation Bar: Persona Selection ---
persona = st.radio(
    "Select User Persona Portal:",
    ["🏛️ Citizen Portal", "🛰️ Authority Command Center", "🛠️ Field Worker Portal"],
    horizontal=True,
    key="persona_selector"
)

st.markdown("---")

# ==============================================================================
# PERSONA 1: CITIZEN PORTAL
# ==============================================================================
if persona == "🏛️ Citizen Portal":
    tab_report, tab_track = st.tabs(["📝 Report New Issue", "🔍 Track My Complaints"])

    # --------------------------------------------------------------------------
    # Tab A: Report New Issue
    # --------------------------------------------------------------------------
    with tab_report:
        st.subheader("Submit a Civic Incident Report")
        st.caption("Upload a photo and details to trigger autonomous multi-agent AI verification, risk scoring, and work planning.")

        col_form, col_map = st.columns([3, 2])

        with col_form:
            with st.form("citizen_report_form"):
                c_name = st.text_input("Citizen Name", value="Ananya Sharma")
                c_col1, c_col2 = st.columns(2)
                c_city = c_col1.text_input("City", value="Bengaluru")
                c_ward = c_col2.selectbox("Ward", [
                    "Ward 150 - Bellandur",
                    "Ward 174 - HSR Layout",
                    "Ward 84 - Indiranagar",
                    "Ward 112 - Koramangala",
                    "Ward 98 - Whitefield"
                ])

                i_type = st.selectbox("Issue Category", [
                    "Pothole",
                    "Garbage Overflow",
                    "Drainage",
                    "Streetlight"
                ])

                location_txt = st.text_input("Location Landmark", value="Outer Ring Road near Bellandur junction")
                
                l_col1, l_col2 = st.columns(2)
                lat_val = l_col1.number_input("Latitude", value=12.9279, format="%.4f")
                lon_val = l_col2.number_input("Longitude", value=77.6811, format="%.4f")

                desc_txt = st.text_area("Issue Description", value="Deep pothole crater on main road near school zone causing heavy traffic slowdown.")
                
                uploaded_photo = st.file_uploader("Upload Issue Photo (JPG/PNG)", type=["jpg", "jpeg", "png"])
                
                submit_btn = st.form_submit_button("🚀 Submit Issue & Trigger Autonomous AI Triage")

        with col_map:
            st.markdown("##### 📍 Location Picker")
            m_picker = folium.Map(location=[lat_val, lon_val], zoom_start=14)
            folium.Marker(
                [lat_val, lon_val],
                popup="Report Location",
                icon=folium.Icon(color="red", icon="info-sign")
            ).add_to(m_picker)
            st_folium(m_picker, height=340, width=None, key="citizen_picker_map")

        if submit_btn:
            # Read photo bytes or fallback
            if uploaded_photo is not None:
                img_bytes = uploaded_photo.read()
            else:
                img_bytes = get_demo_image_bytes(f"{i_type} at {c_ward}")

            # Trigger Stage 1 & Stage 2
            c_ticket = engine.stage_1_submit(
                citizen_name=c_name,
                city=c_city,
                ward=c_ward,
                issue_type=i_type,
                description=desc_txt,
                location_text=location_txt,
                lat=lat_val,
                lon=lon_val,
                image_bytes=img_bytes
            )

            c_analyzed = engine.stage_2_run_ai(
                complaint_id=c_ticket.complaint_id,
                image_bytes=img_bytes
            )

            st.toast(f"⚡ AI Triage Complete! Ticket {c_analyzed.complaint_id} Created.", icon="✅")
            st.success(f"Ticket **{c_analyzed.complaint_id}** submitted and triaged successfully!")

            # Display Instant AI Triage Cards
            st.markdown("### ⚡ Instant AI Triage Breakdown")
            
            k1, k2, k3, k4 = st.columns(4)
            
            # Risk Score styling
            risk_color = "#F43F5E" if c_analyzed.priority == "CRITICAL" else ("#F59E0B" if c_analyzed.priority == "HIGH" else "#38BDF8")
            k1.markdown(f"""
            <div class="glass-card" style="text-align: center; border-left: 4px solid {risk_color};">
                <div style="color: #94A3B8; font-size: 0.85rem;">RISK SCORE</div>
                <div style="font-size: 2.2rem; font-weight: 800; color: {risk_color};">{c_analyzed.risk_score:.0f}/100</div>
                <span class="badge badge-{'critical' if c_analyzed.priority=='CRITICAL' else ('high' if c_analyzed.priority=='HIGH' else 'medium')}">{c_analyzed.priority}</span>
            </div>
            """, unsafe_allow_html=True)

            k2.markdown(f"""
            <div class="glass-card" style="text-align: center;">
                <div style="color: #94A3B8; font-size: 0.85rem;">DETECTED TYPE</div>
                <div style="font-size: 1.4rem; font-weight: 700; color: #F8FAFC;">{c_analyzed.vision_analysis.detected_type if c_analyzed.vision_analysis else c_analyzed.issue_type}</div>
                <div style="color: #10B981; font-size: 0.85rem;">Severity: {c_analyzed.vision_analysis.severity_score if c_analyzed.vision_analysis else 7}/10</div>
            </div>
            """, unsafe_allow_html=True)

            k3.markdown(f"""
            <div class="glass-card" style="text-align: center;">
                <div style="color: #94A3B8; font-size: 0.85rem;">ASSIGNED DEPARTMENT</div>
                <div style="font-size: 1.1rem; font-weight: 700; color: #818CF8;">{c_analyzed.assigned_department}</div>
                <div style="color: #94A3B8; font-size: 0.8rem;">SLA ETA: {c_analyzed.resolution_eta[:16] if c_analyzed.resolution_eta else '24h'}</div>
            </div>
            """, unsafe_allow_html=True)

            k4.markdown(f"""
            <div class="glass-card" style="text-align: center;">
                <div style="color: #94A3B8; font-size: 0.85rem;">BUDGET & TEAM</div>
                <div style="font-size: 1.4rem; font-weight: 700; color: #10B981;">₹{c_analyzed.planning_analysis.budget_inr:,.0f}</div>
                <div style="color: #94A3B8; font-size: 0.85rem;">Crew: {c_analyzed.planning_analysis.team_size} workers</div>
            </div>
            """, unsafe_allow_html=True)

            with st.expander("🔍 View Action Plan & Required Materials"):
                st.write("**Action Steps:**")
                for s in c_analyzed.planning_analysis.steps:
                    st.write(f"- {s}")
                st.write(f"**Required Materials:** {', '.join(c_analyzed.planning_analysis.required_materials)}")

    # --------------------------------------------------------------------------
    # Tab B: Track My Complaints
    # --------------------------------------------------------------------------
    with tab_track:
        st.subheader("Track Lifecycle & Submit Feedback")
        # Bug Fix #3: Always read fresh from disk on tab mount — no ephemeral cache dependency.
        all_c = engine.load_all_complaints()

        if not all_c:
            st.info("No complaints found in system. Please submit a complaint in Tab A!")
        else:
            # Bug Fix #4: Rich dropdown labels (ID + type + status) instead of bare ticket IDs
            reversed_complaints = list(reversed(all_c))
            dropdown_labels = [
                f"{c.complaint_id} — {c.issue_type} [{c.status.value}]"
                for c in reversed_complaints
            ]
            label_to_id = {
                f"{c.complaint_id} — {c.issue_type} [{c.status.value}]": c.complaint_id
                for c in reversed_complaints
            }
            selected_label = st.selectbox("Select Complaint to Track", dropdown_labels)
            selected_id = label_to_id[selected_label]
            # Always re-fetch from disk to avoid stale state across portal switches
            ticket = engine.get_complaint(selected_id)

            if ticket:
                # 7-Step Horizontal Visual Progress Bar
                status_stages = [
                    ("1. Submit", [ComplaintStatus.PENDING, ComplaintStatus.AI_ANALYZED, ComplaintStatus.ASSIGNED, ComplaintStatus.ACCEPTED, ComplaintStatus.IN_PROGRESS, ComplaintStatus.COMPLETION_UPLOADED, ComplaintStatus.VERIFIED_COMPLETE, ComplaintStatus.CITIZEN_RATED, ComplaintStatus.CLOSED]),
                    ("2. AI Triage", [ComplaintStatus.AI_ANALYZED, ComplaintStatus.ASSIGNED, ComplaintStatus.ACCEPTED, ComplaintStatus.IN_PROGRESS, ComplaintStatus.COMPLETION_UPLOADED, ComplaintStatus.VERIFIED_COMPLETE, ComplaintStatus.CITIZEN_RATED, ComplaintStatus.CLOSED]),
                    ("3. Dispatched", [ComplaintStatus.ASSIGNED, ComplaintStatus.ACCEPTED, ComplaintStatus.IN_PROGRESS, ComplaintStatus.COMPLETION_UPLOADED, ComplaintStatus.VERIFIED_COMPLETE, ComplaintStatus.CITIZEN_RATED, ComplaintStatus.CLOSED]),
                    ("4. Accepted", [ComplaintStatus.ACCEPTED, ComplaintStatus.IN_PROGRESS, ComplaintStatus.COMPLETION_UPLOADED, ComplaintStatus.VERIFIED_COMPLETE, ComplaintStatus.CITIZEN_RATED, ComplaintStatus.CLOSED]),
                    ("5. In Progress", [ComplaintStatus.IN_PROGRESS, ComplaintStatus.COMPLETION_UPLOADED, ComplaintStatus.VERIFIED_COMPLETE, ComplaintStatus.CITIZEN_RATED, ComplaintStatus.CLOSED]),
                    ("6. Proof Uploaded", [ComplaintStatus.COMPLETION_UPLOADED, ComplaintStatus.VERIFIED_COMPLETE, ComplaintStatus.CITIZEN_RATED, ComplaintStatus.CLOSED]),
                    ("7. Verified & Closed", [ComplaintStatus.VERIFIED_COMPLETE, ComplaintStatus.CITIZEN_RATED, ComplaintStatus.CLOSED])
                ]

                stepper_html = '<div class="stepper-container">'
                for idx, (label, valid_statuses) in enumerate(status_stages, 1):
                    if ticket.status in valid_statuses:
                        state_cls = "step-complete" if ticket.status in valid_statuses[1:] else "step-active"
                    else:
                        state_cls = ""
                    stepper_html += f"""
                    <div class="stepper-item {state_cls}">
                        <div class="step-circle">{idx}</div>
                        <div class="step-label">{label}</div>
                    </div>
                    """
                stepper_html += '</div>'
                st.markdown(stepper_html, unsafe_allow_html=True)

                st.markdown("---")

                col_info, col_gamify = st.columns([3, 2])

                with col_info:
                    st.markdown(f"#### Ticket: `{ticket.complaint_id}`")
                    st.write(f"**Category:** {ticket.issue_type} | **Ward:** {ticket.ward}")
                    st.write(f"**Description:** {ticket.description}")
                    st.write(f"**Status:** `{ticket.status.value}` | **Priority:** `{ticket.priority}` | **Risk Score:** `{ticket.risk_score:.0f}`")
                    st.write(f"**Assigned Department:** {ticket.assigned_department or 'Unassigned'}")

                with col_gamify:
                    st.markdown("""
                    <div style="text-align: center; padding: 20px;" class="glass-card">
                        <div class="reward-badge">🏆 +85 Civic Reward Points Earned!</div>
                        <p style="color: #94A3B8; font-size: 0.85rem; margin-top: 12px;">
                            Thank you for contributing to municipal governance! Your report earned civic activity points.
                        </p>
                    </div>
                    """, unsafe_allow_html=True)

                # Bug Fix #4: Conditional rendering — only show rating/audit for resolved tickets.
                # Suppresses raw dict/object dumps from st.write() on unresolved tickets.
                if ticket.status in [ComplaintStatus.VERIFIED_COMPLETE, ComplaintStatus.CITIZEN_RATED, ComplaintStatus.CLOSED]:
                    st.markdown("### 🌟 Citizen Feedback & Rating")

                    # Bug Fix #4: Render drone audit card cleanly instead of raw dict dump
                    if ticket.drone_verdict is not None:
                        dv = ticket.drone_verdict
                        drone_color = "#10B981" if dv.verdict == "VERIFIED_COMPLETE" else "#F59E0B"
                        st.markdown(f"""
                        <div class="glass-card" style="border-left: 4px solid {drone_color}; margin-bottom: 12px;">
                            <div style="color: #94A3B8; font-size: 0.8rem;">🛸 DRONE VERIFICATION AUDIT</div>
                            <div style="font-size: 1.1rem; font-weight: 700; color: {drone_color}; margin: 4px 0;">{'✅ VERIFIED COMPLETE' if dv.verdict == 'VERIFIED_COMPLETE' else '⚠️ ' + dv.verdict}</div>
                            <div style="font-size: 0.85rem; color: #CBD5E1;">Completion: <strong>{dv.completion_percentage:.0f}%</strong> · Confidence: <strong>{dv.confidence:.2f}</strong></div>
                            <div style="font-size: 0.8rem; color: #94A3B8; margin-top: 6px;">{dv.notes}</div>
                        </div>
                        """, unsafe_allow_html=True)

                    # Show rating form only if not yet rated; show audit card if already rated/closed
                    if ticket.status == ComplaintStatus.VERIFIED_COMPLETE:
                        with st.form(f"rating_form_{ticket.complaint_id}"):
                            st.markdown("**Rate the Quality of Repair Work:**")
                            rating_val = st.slider("Stars (1 = Poor, 5 = Excellent)", 1, 5, 5)
                            comment_val = st.text_input("Comment", value="Excellent and prompt repair execution!")
                            rate_btn = st.form_submit_button("⭐ Submit Rating")

                            if rate_btn:
                                engine.stage_8_citizen_rate(ticket.complaint_id, rating_val, comment_val)
                                st.toast("Thank you for your rating! Recorded on blockchain ledger.", icon="🌟")
                                st.rerun()

                    elif ticket.status in [ComplaintStatus.CITIZEN_RATED, ComplaintStatus.CLOSED]:
                        # Find the rating entry from status_history — no raw dict dumps
                        rating_entry = next(
                            (e for e in reversed(ticket.status_history) if e.status == ComplaintStatus.CITIZEN_RATED),
                            None
                        )
                        if rating_entry:
                            st.markdown(f"""
                            <div class="glass-card" style="border-left: 4px solid #F59E0B;">
                                <div style="color: #94A3B8; font-size: 0.8rem;">⭐ CITIZEN RATING SUBMITTED</div>
                                <div style="font-size: 0.9rem; color: #F8FAFC; margin-top: 6px;">{rating_entry.note}</div>
                                <div style="font-size: 0.75rem; color: #64748B; margin-top: 4px;">Submitted at: {rating_entry.timestamp[:16]}</div>
                            </div>
                            """, unsafe_allow_html=True)
                        else:
                            st.success("✅ Rating already submitted. Ticket is fully closed.")


# ==============================================================================
# PERSONA 2: AUTHORITY COMMAND CENTER
# ==============================================================================
elif persona == "🛰️ Authority Command Center":
    st.subheader("Municipal Executive Command Center")
    all_c = engine.load_all_complaints()

    # Top KPI Cards
    total_cnt = len(all_c)
    critical_cnt = sum(1 for c in all_c if c.priority == "CRITICAL")
    in_progress_cnt = sum(1 for c in all_c if c.status in [ComplaintStatus.ASSIGNED, ComplaintStatus.ACCEPTED, ComplaintStatus.IN_PROGRESS])
    resolved_cnt = sum(1 for c in all_c if c.status in [ComplaintStatus.VERIFIED_COMPLETE, ComplaintStatus.CITIZEN_RATED, ComplaintStatus.CLOSED])
    sla_breach_pct = 0.0

    kpi1, kpi2, kpi3, kpi4, kpi5 = st.columns(5)
    kpi1.metric("Total Complaints", total_cnt)
    kpi2.metric("Critical Severity", critical_cnt, delta="High Priority" if critical_cnt > 0 else "Normal")
    kpi3.metric("In Progress", in_progress_cnt)
    kpi4.metric("SLA Breach %", f"{sla_breach_pct:.1f}%")
    kpi5.metric("Verified Resolved", resolved_cnt)

    st.markdown("---")

    col_map_view, col_triage = st.columns([3, 2])

    with col_map_view:
        st.markdown("#### 🗺️ Ward Risk & Incident Density Heatmap")
        map_cmd = render_ward_heatmap(all_c)
        st_folium(map_cmd, height=450, width=None, key="authority_map")

    with col_triage:
        st.markdown("#### ⚡ Live Triage Queue (Approve & Dispatch)")
        pending_dispatch = [c for c in all_c if c.status in [ComplaintStatus.PENDING, ComplaintStatus.AI_ANALYZED]]

        if not pending_dispatch:
            st.success("No tickets currently awaiting dispatch!")
        else:
            for t in pending_dispatch:
                with st.container():
                    st.markdown(f"""
                    <div class="glass-card">
                        <div style="display: flex; justify-content: space-between;">
                            <strong>{t.complaint_id} | {t.issue_type}</strong>
                            <span class="badge badge-{'critical' if t.priority=='CRITICAL' else 'high'}">{t.priority}</span>
                        </div>
                        <div style="font-size: 0.85rem; color: #94A3B8; margin-top: 4px;">{t.ward} | Risk: {t.risk_score:.0f}/100</div>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    w_id = st.selectbox(f"Assign Worker for {t.complaint_id}", ["WRK-PUNE-01", "WRK-PUNE-02", "WRK-NAG-01", "WRK-NAG-02"], key=f"sel_{t.complaint_id}")
                    if st.button(f"⚡ Approve & Dispatch {t.complaint_id}", key=f"btn_disp_{t.complaint_id}"):
                        engine.stage_3_assign(t.complaint_id, worker_id=w_id, authority_id="AUTHORITY-COMMAND-01")
                        st.toast(f"Worker {w_id} Dispatched for {t.complaint_id}!", icon="🚚")
                        st.rerun()

    st.markdown("---")

    # Plotly SLA Metrics Chart
    st.markdown("#### 📊 Municipal SLA Performance & Turnaround Metrics")
    fig_sla = render_sla_metrics_chart(all_c)
    st.plotly_chart(fig_sla, use_container_width=True)

    st.markdown("---")

    # Full Blockchain Explorer Drawer
    with st.expander("🔗 Full Blockchain Audit Ledger & Integrity Inspector", expanded=False):
        ledger_valid = engine.ledger.verify_integrity()
        if ledger_valid:
            st.success("✅ LEDGER INTEGRITY VALID: Immutable SHA-256 Chain Unbroken across all blocks.")
        else:
            st.error("❌ LEDGER INTEGRITY FAILURE: Hash linkage mismatch detected!")

        st.write(f"**Total Cryptographic Blocks Recorded:** `{len(engine.ledger.chain)}`")
        
        all_ids = list(set([b.ticket_id for b in engine.ledger.chain]))
        selected_ticket = st.selectbox("Filter Chain by Complaint Ticket ID", ["ALL"] + all_ids)

        if selected_ticket == "ALL":
            chain_to_show = engine.ledger.chain
        else:
            chain_to_show = engine.ledger.get_chain_for_ticket(selected_ticket)

        for b in reversed(chain_to_show):
            st.markdown(f"""
            <div class="glass-card" style="border-left: 4px solid #818CF8;">
                <div style="display: flex; justify-content: space-between;">
                    <strong>Block #{b.block_index} | Ticket: {b.ticket_id}</strong>
                    <span style="color: #38BDF8; font-family: monospace;">Event: {b.event}</span>
                </div>
                <div style="font-size: 0.8rem; color: #94A3B8; margin: 4px 0;">Actor: {b.actor} | Timestamp: {b.timestamp}</div>
                <div style="font-size: 0.75rem; font-family: monospace; color: #64748B;">
                    <strong>Prev Hash:</strong> {b.previous_hash[:32]}...<br/>
                    <strong>Curr Hash:</strong> {b.current_hash[:32]}...
                </div>
            </div>
            """, unsafe_allow_html=True)
            with st.expander(f"View Block #{b.block_index} Payload JSON"):
                st.json(b.payload)


# ==============================================================================
# PERSONA 3: FIELD WORKER PORTAL
# ==============================================================================
elif persona == "🛠️ Field Worker Portal":
    st.subheader("Field Repair Crew Dispatch Portal")

    col_worker_sel, _ = st.columns([2, 3])
    with col_worker_sel:
        worker_id = st.selectbox("Select Worker ID identity", ["WRK-BELL-01", "WRK-HSR-02", "WRK-IND-03", "WRK-777"])

    # Bug Fix #3: Always read fresh from disk on portal mount
    all_c = engine.load_all_complaints()
    # Filter tickets assigned to worker or available
    assigned_tickets = [c for c in all_c if c.assigned_worker_id == worker_id or c.status in [ComplaintStatus.ASSIGNED, ComplaintStatus.ACCEPTED, ComplaintStatus.IN_PROGRESS]]

    if not assigned_tickets:
        st.info(f"No active repair jobs assigned to worker `{worker_id}`. (Dispatch a ticket from Authority Command Center!).")
    else:
        selected_job_id = st.selectbox("Select Assigned Job Card", [c.complaint_id for c in assigned_tickets])
        # Bug Fix #3: Always re-fetch from disk to get latest state
        job = engine.get_complaint(selected_job_id)

        if job:
            st.markdown(f"""
            <div class="glass-card" style="border-left: 5px solid #38BDF8;">
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <h3>🔨 Job Ticket: {job.complaint_id}</h3>
                    <span class="badge badge-{'critical' if job.priority=='CRITICAL' else 'high'}">{job.priority} PRIORITY</span>
                </div>
                <p><strong>Category:</strong> {job.issue_type} | <strong>Ward:</strong> {job.ward}</p>
                <p><strong>Location Landmark:</strong> {job.location_text} (<a href="https://www.google.com/maps/search/?api=1&query={job.latitude},{job.longitude}" target="_blank" style="color:#38BDF8;">📍 Open in Google Maps</a>)</p>
                <p><strong>Status:</strong> <code style="color:#38BDF8;">{job.status.value}</code></p>
            </div>
            """, unsafe_allow_html=True)

            col_plan, col_actions = st.columns([3, 2])

            with col_plan:
                st.markdown("#### 📋 AI Work Repair Workflow")
                if job.planning_analysis:
                    for i, step in enumerate(job.planning_analysis.steps, 1):
                        st.write(f"**{i}.** {step}")
                    st.write(f"**Budget Estimate:** ₹{job.planning_analysis.budget_inr:,.0f}")
                    st.write(f"**Required Materials:** {', '.join(job.planning_analysis.required_materials)}")
                else:
                    st.write("Default repair workflow: Barricade site -> Repair defect -> Clear debris.")

            with col_actions:
                st.markdown("#### ⚙️ Job Execution Actions")

                # Bug Fix #2: Session-state debounce locks prevent multi-click state corruption.
                _lock_accept = f"_lock_accept_{job.complaint_id}"
                _lock_start  = f"_lock_start_{job.complaint_id}"
                _lock_verify = f"_lock_verify_{job.complaint_id}"

                if job.status == ComplaintStatus.ASSIGNED:
                    if not st.session_state.get(_lock_accept, False):
                        if st.button("👍 Step 1: Accept Job Assignment", use_container_width=True, key=f"btn_accept_{job.complaint_id}"):
                            st.session_state[_lock_accept] = True
                            try:
                                engine.stage_4_accept(job.complaint_id, worker_id)
                                st.toast("Job accepted! Worker dispatched.", icon="👍")
                            except Exception as e:
                                st.error(f"Error accepting job: {e}")
                            finally:
                                st.session_state[_lock_accept] = False
                            st.rerun()
                    else:
                        st.info("Processing acceptance... please wait.")

                elif job.status == ComplaintStatus.ACCEPTED:
                    if not st.session_state.get(_lock_start, False):
                        if st.button("🚜 Step 2: Start On-Site Repair Work", use_container_width=True, key=f"btn_start_{job.complaint_id}"):
                            st.session_state[_lock_start] = True
                            try:
                                engine.stage_5_start_work(job.complaint_id, worker_id)
                                st.toast("On-site repair work initiated!", icon="🚜")
                            except Exception as e:
                                st.error(f"Error starting work: {e}")
                            finally:
                                st.session_state[_lock_start] = False
                            st.rerun()
                    else:
                        st.info("Processing... please wait.")

                elif job.status in [ComplaintStatus.IN_PROGRESS, ComplaintStatus.COMPLETION_UPLOADED, ComplaintStatus.REQUIRES_REWORK]:
                    st.markdown("##### 📸 Step 3: Upload Completion Proof")
                    comp_file = st.file_uploader("Upload Post-Repair Photo", type=["jpg", "jpeg", "png"], key=f"comp_file_{job.complaint_id}")

                    if not st.session_state.get(_lock_verify, False):
                        if st.button("🛸 Submit & Run Drone Verification", use_container_width=True, key=f"btn_verify_{job.complaint_id}"):
                            st.session_state[_lock_verify] = True
                            try:
                                if comp_file is not None:
                                    comp_bytes = comp_file.read()
                                else:
                                    # Generate completion demo image
                                    comp_bytes = get_demo_image_bytes(f"REPAIRED COMPLETION SITE: {job.complaint_id}")

                                # Bug Fix #2: Wrap drone verification in try/except to catch
                                # hash deserialization failures and surface fraud verdict cleanly.
                                try:
                                    updated_job = engine.stage_6_and_7_verify(job.complaint_id, worker_id, comp_bytes)
                                    st.toast("Drone Verification Completed!", icon="🛸")
                                except Exception as verify_err:
                                    st.error(f"Drone verification error: {verify_err}")
                            finally:
                                st.session_state[_lock_verify] = False
                            st.rerun()
                    else:
                        st.info("🛸 Drone verification in progress... please wait.")

                # Bug Fix #4: Render drone verdict as structured card — never dump raw dict.
                if job.drone_verdict:
                    st.markdown("---")
                    st.markdown("#### 🛸 Autonomous Drone Verification Verdict")
                    dv = job.drone_verdict

                    if dv.verdict == "FRAUD_DETECTED":
                        st.error("🚨 FRAUD DETECTED: Identical photo submitted for completion proof! Re-upload genuine completion photo.")
                        st.markdown(f"""
                        <div class="glass-card" style="border-left: 4px solid #F43F5E;">
                            <div style="color: #F43F5E; font-weight: 700;">⛔ Blockchain Anti-Fraud Block Activated</div>
                            <div style="color: #94A3B8; font-size: 0.85rem; margin-top: 6px;">Completion photo hash matches the original incident photo hash. Event recorded on immutable ledger.</div>
                        </div>
                        """, unsafe_allow_html=True)
                    elif dv.verdict == "VERIFIED_COMPLETE":
                        st.success(f"✅ VERIFIED COMPLETE ({dv.completion_percentage:.0f}% completion rating, Confidence: {dv.confidence:.2f})")
                        st.markdown(f"""
                        <div class="glass-card" style="border-left: 4px solid #10B981;">
                            <div style="color: #94A3B8; font-size: 0.85rem;">📋 Inspector Notes</div>
                            <div style="color: #F8FAFC; margin-top: 4px;">{dv.notes}</div>
                        </div>
                        """, unsafe_allow_html=True)
                    else:
                        st.warning(f"⚠️ REQUIRES REWORK: {dv.notes}")
                        st.markdown(f"""
                        <div class="glass-card" style="border-left: 4px solid #F59E0B;">
                            <div style="color: #94A3B8; font-size: 0.85rem;">📋 Rework Instructions</div>
                            <div style="color: #F8FAFC; margin-top: 4px;">{dv.notes}</div>
                            <div style="color: #F59E0B; font-size: 0.8rem; margin-top: 8px;">Please re-upload a genuine post-repair photo showing the completed remediation work.</div>
                        </div>
                        """, unsafe_allow_html=True)
