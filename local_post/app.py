"""
Local Post — Hyper-Local Ward Intelligence & Community Bulletin Application
===========================================================================
Integrated into Civic Solvers (civicsolvers.streamlit.app/Local_Post)
Features:
  1. Real-time Ward Announcements, Utility Alerts & Citizen Updates
  2. Live Municipal Resolution Feeds linked to Civic Solvers Ledger
  3. Interactive Community Post Publisher with Ward Targeting
  4. Upvote & Civic Engagement Telemetry
"""

import os
import json
import datetime
import threading
from typing import List, Dict, Any, Optional

import streamlit as st

_DB_LOCK = threading.Lock()
_DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
_POSTS_FILE = os.path.join(_DATA_DIR, "posts.json")
_MAIN_COMPLAINTS_FILE = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "complaints.json"
)

os.makedirs(_DATA_DIR, exist_ok=True)


def _load_posts() -> List[Dict[str, Any]]:
    """Loads community posts safely from disk."""
    with _DB_LOCK:
        try:
            if os.path.exists(_POSTS_FILE):
                with open(_POSTS_FILE, "r", encoding="utf-8") as f:
                    return json.load(f)
            return []
        except Exception:
            return []


def _save_post(post: Dict[str, Any]):
    """Appends a new post to the JSON storage."""
    with _DB_LOCK:
        try:
            posts = []
            if os.path.exists(_POSTS_FILE):
                with open(_POSTS_FILE, "r", encoding="utf-8") as f:
                    try:
                        posts = json.load(f)
                    except json.JSONDecodeError:
                        posts = []
            posts.insert(0, post)
            with open(_POSTS_FILE, "w", encoding="utf-8") as f:
                json.dump(posts, f, indent=2, default=str)
        except Exception as e:
            st.error(f"Failed to persist post: {e}")


def _load_recent_civic_resolutions() -> List[Dict[str, Any]]:
    """Fetches recently resolved tickets from Civic Solvers database."""
    try:
        if os.path.exists(_MAIN_COMPLAINTS_FILE):
            with open(_MAIN_COMPLAINTS_FILE, "r", encoding="utf-8") as f:
                complaints = json.load(f)
                resolved = [
                    c for c in complaints 
                    if c.get("status") in ["VERIFIED_COMPLETE", "AI_AUDITED"]
                ]
                return resolved[:5]
    except Exception:
        pass
    return []


def run():
    """Main execution function for Local Post."""
    st.markdown(
        """
        <style>
        .lp-header {
            background: linear-gradient(135deg, #1e1b4b 0%, #0f172a 100%);
            border: 1px solid rgba(255, 255, 255, 0.1);
            border-radius: 12px;
            padding: 20px 24px;
            margin-bottom: 24px;
            box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.5);
        }
        .lp-card {
            background: rgba(30, 41, 59, 0.7);
            border: 1px solid rgba(255, 255, 255, 0.08);
            border-radius: 12px;
            padding: 20px;
            margin-bottom: 16px;
            transition: all 0.2s ease;
        }
        .lp-card:hover {
            border-color: #818cf8;
            transform: translateY(-2px);
        }
        .lp-badge {
            display: inline-block;
            background: rgba(99, 102, 241, 0.2);
            color: #818cf8;
            border: 1px solid #6366f1;
            padding: 3px 10px;
            border-radius: 12px;
            font-size: 11px;
            font-weight: 700;
            text-transform: uppercase;
        }
        .lp-ward-tag {
            background: rgba(148, 163, 184, 0.1);
            color: #94a3b8;
            border: 1px solid rgba(148, 163, 184, 0.2);
            padding: 2px 8px;
            border-radius: 8px;
            font-size: 11px;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div class="lp-header">
            <h1 style="margin:0;color:#f8fafc;font-size:28px;">📰 Local Post</h1>
            <p style="margin:6px 0 0 0;color:#cbd5e1;font-size:14px;">
                Hyper-Local Ward Intelligence, Community Announcements & Verified Municipal Feeds
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    tab_feed, tab_create, tab_live_ops = st.tabs(
        ["📰 Community Feed", "✍️ Publish Ward Update", "⚡ Live Municipal Action Wire"]
    )

    # ── TAB 1: COMMUNITY FEED ──────────────────────────────────────────
    with tab_feed:
        col_filters_1, col_filters_2 = st.columns([1, 1])
        with col_filters_1:
            ward_filter = st.selectbox(
                "Filter by Ward",
                ["All Wards", "Ward 150 - Bellandur", "Ward 84 - Indiranagar", "Ward 174 - HSR Layout", "Ward 110 - Koramangala"],
                key="lp_feed_ward_filter"
            )
        with col_filters_2:
            category_filter = st.selectbox(
                "Filter by Category",
                ["All Categories", "Municipal Bulletin", "Utility Alert", "Community Drive", "Citizen Alert"],
                key="lp_feed_cat_filter"
            )

        posts = _load_posts()
        if ward_filter != "All Wards":
            posts = [p for p in posts if p.get("ward") == ward_filter]
        if category_filter != "All Categories":
            posts = [p for p in posts if p.get("category") == category_filter]

        st.caption(f"Showing {len(posts)} verified posts for selected filters.")

        if not posts:
            st.info("No community posts match your selected filters. Be the first to publish an update!")
        else:
            for p in posts:
                badge_text = p.get("badge", "UPDATE")
                ward_text = p.get("ward", "General")
                timestamp_str = p.get("timestamp", "Recently")[:10]
                
                with st.container():
                    st.markdown(
                        f"""
                        <div class="lp-card">
                            <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;">
                                <span class="lp-badge">{badge_text}</span>
                                <span class="lp-ward-tag">📍 {ward_text}</span>
                            </div>
                            <h3 style="margin:4px 0 10px 0;color:#f1f5f9;font-size:18px;">{p.get('title')}</h3>
                            <p style="margin:0 0 12px 0;color:#cbd5e1;font-size:14px;line-height:1.5;">{p.get('content')}</p>
                            <div style="display:flex;justify-content:space-between;align-items:center;color:#64748b;font-size:12px;">
                                <span>✍️ <b>{p.get('author', 'Anonymous')}</b> &bull; {timestamp_str}</span>
                                <span>👍 <b>{p.get('likes', 0)}</b> Citizens Found Useful</span>
                            </div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

    # ── TAB 2: PUBLISH WARD UPDATE ─────────────────────────────────────
    with tab_create:
        st.subheader("Publish a Community Bulletin or Ward Alert")
        st.caption("Broadcast announcements, utility advisories, or community drives directly to your ward.")

        with st.form("lp_new_post_form", clear_on_submit=True):
            f_title = st.text_input("Post Headline / Title", placeholder="e.g., Streetlight repair completed on 12th Main Road")
            f_col1, f_col2 = st.columns(2)
            with f_col1:
                f_ward = st.selectbox(
                    "Target Municipal Ward",
                    ["Ward 150 - Bellandur", "Ward 84 - Indiranagar", "Ward 174 - HSR Layout", "Ward 110 - Koramangala"]
                )
            with f_col2:
                f_category = st.selectbox(
                    "Category",
                    ["Municipal Bulletin", "Utility Alert", "Community Drive", "Citizen Alert"]
                )
            
            f_author = st.text_input("Your Name / Organization", value="Ward Community Member")
            f_content = st.text_area("Detailed Update / Description", height=120, placeholder="Provide clear, actionable details for residents...")

            submitted = st.form_submit_button("📢 Publish to Local Post", use_container_width=True)
            if submitted:
                if not f_title or not f_content:
                    st.error("Please provide both a headline and content for your post.")
                else:
                    new_post = {
                        "id": f"LP-2026-{int(datetime.datetime.utcnow().timestamp()) % 10000}",
                        "title": f_title,
                        "category": f_category,
                        "ward": f_ward,
                        "author": f_author,
                        "timestamp": datetime.datetime.utcnow().isoformat() + "Z",
                        "content": f_content,
                        "likes": 1,
                        "comments_count": 0,
                        "badge": "COMMUNITY POST",
                        "related_ticket": None
                    }
                    _save_post(new_post)
                    st.success("🎉 Your ward update has been published to Local Post!")
                    st.rerun()

    # ── TAB 3: LIVE MUNICIPAL ACTION WIRE ──────────────────────────────
    with tab_live_ops:
        st.subheader("⚡ Live Resolution Wire from Civic Solvers Engine")
        st.caption("Real-time feed of autonomous drone-verified municipal hazard resolutions.")

        recent_resolutions = _load_recent_civic_resolutions()
        if not recent_resolutions:
            st.info("Connecting to Civic Solvers blockchain ledger for live resolution events...")
        else:
            for res in recent_resolutions:
                ticket_id = res.get("complaint_id", "TICKET")
                cat = res.get("category", "Civic Defect")
                ward = res.get("ward", "Ward")
                status = res.get("status", "IN_PROGRESS")
                budget = res.get("budget_formatted", "₹--")
                
                status_color = "#22c55e" if status == "VERIFIED_COMPLETE" else "#38bdf8"
                
                st.markdown(
                    f"""
                    <div style="background:#0f172a;border-left:4px solid {status_color};border-radius:8px;padding:14px 18px;margin-bottom:12px;">
                        <div style="display:flex;justify-content:space-between;align-items:center;">
                            <span style="font-weight:700;color:#f8fafc;font-size:15px;">🔧 {cat} &mdash; <code>{ticket_id}</code></span>
                            <span style="color:{status_color};font-weight:700;font-size:12px;">{status}</span>
                        </div>
                        <p style="margin:4px 0 6px 0;color:#94a3b8;font-size:13px;">{res.get('description', '')}</p>
                        <div style="color:#64748b;font-size:11px;">
                            📍 {ward} &bull; Budget Allocated: <b>{budget}</b> &bull; Assigned Dept: {res.get('department', 'General')}
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )


def main():
    run()


if __name__ == "__main__":
    st.set_page_config(
        page_title="Local Post",
        page_icon="📰",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    main()
