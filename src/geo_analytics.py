"""
Geospatial Analytics, Heatmaps, and Plotly SLA Metrics Visualizations.
"""

from typing import List, Any
import folium
from folium.plugins import HeatMap
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

from .models import Complaint, ComplaintMaster


def render_ward_heatmap(
    complaints_list: List[Any],
    center_lat: float = 18.5204,  # Default Pune center
    center_lng: float = 73.8567
) -> folium.Map:
    """
    Renders an interactive Folium map with HeatMap density layer and CircleMarkers displaying
    complaint ID, defect photo preview, risk score, and status.
    """
    if complaints_list:
        # Calculate dynamic center if complaints exist
        lats = [float(getattr(c, "latitude", getattr(c, "lat", 18.5204))) for c in complaints_list]
        lngs = [float(getattr(c, "longitude", getattr(c, "lon", 73.8567))) for c in complaints_list]
        center_lat = sum(lats) / len(lats)
        center_lng = sum(lngs) / len(lngs)

    m = folium.Map(location=[center_lat, center_lng], zoom_start=12, tiles="cartodbpositron")

    # 1. Add HeatMap Layer
    heat_data = []
    for c in complaints_list:
        lat = float(getattr(c, "latitude", 0.0))
        lng = float(getattr(c, "longitude", 0.0))
        risk = float(getattr(c, "risk_score", 50.0))
        if lat != 0.0 and lng != 0.0:
            weight = max(0.1, risk / 100.0)
            heat_data.append([lat, lng, weight])

    if heat_data:
        HeatMap(heat_data, radius=25, blur=15, min_opacity=0.4).add_to(m)

    # 2. Add CircleMarkers with popups
    for c in complaints_list:
        cid = getattr(c, "complaint_id", "CIV-TICKET")
        itype = getattr(c, "issue_type", "Pothole")
        status = getattr(c, "status", "PENDING")
        status_str = status.value if hasattr(status, "value") else str(status)
        risk = float(getattr(c, "risk_score", 50.0))
        priority = getattr(c, "priority", "MEDIUM")
        lat = float(getattr(c, "latitude", 0.0))
        lng = float(getattr(c, "longitude", 0.0))
        ward = getattr(c, "ward", "Municipal Ward")
        location_text = getattr(c, "location_text", "Ward Boundary")

        if lat == 0.0 or lng == 0.0:
            continue

        # Color mapping
        if priority == "CRITICAL" or risk >= 80:
            color = "#F43F5E"  # Vibrant Red
        elif priority == "HIGH" or risk >= 50:
            color = "#F59E0B"  # Vibrant Amber/Orange
        else:
            color = "#38BDF8"  # Cyan/Blue

        # Photo preview HTML SVG snippet
        photo_html = f"""
        <div style="background:#1E293B; border-radius:8px; padding:8px; margin-top:6px; text-align:center;">
            <svg width="180" height="90" style="background:#0F172A; border-radius:6px;">
                <rect width="180" height="90" fill="#0F172A" />
                <text x="90" y="45" fill="#38BDF8" font-size="11" text-anchor="middle" font-family="sans-serif">
                    📷 Photo Evidence
                </text>
                <text x="90" y="65" fill="#94A3B8" font-size="9" text-anchor="middle" font-family="sans-serif">
                    {itype} in {ward[:15]}
                </text>
            </svg>
        </div>
        """

        popup_content = f"""
        <div style="font-family: sans-serif; width: 220px; color: #0F172A;">
            <h4 style="margin: 0 0 6px 0; color: #1E293B; border-bottom: 2px solid {color}; padding-bottom: 4px;">
                {cid}
            </h4>
            <div style="font-size: 12px; margin-bottom: 4px;">
                <strong>Category:</strong> {itype}<br/>
                <strong>Ward:</strong> {ward}<br/>
                <strong>Status:</strong> <span style="color: {color}; font-weight: bold;">{status_str}</span><br/>
                <strong>Risk Score:</strong> <span style="font-weight: bold;">{risk:.0f}/100</span> ({priority})
            </div>
            {photo_html}
        </div>
        """

        folium.CircleMarker(
            location=[lat, lng],
            radius=8,
            popup=folium.Popup(popup_content, max_width=260),
            tooltip=f"{cid}: {itype} (Risk: {risk:.0f})",
            color=color,
            fill=True,
            fill_color=color,
            fill_opacity=0.8
        ).add_to(m)

    return m


def render_sla_metrics_chart(complaints_list: List[Any]) -> go.Figure:
    """
    Renders a Plotly Express / Graph Objects chart showing turnaround times vs SLA deadlines.
    """
    data = []
    for c in complaints_list:
        cid = getattr(c, "complaint_id", "TICKET")
        itype = getattr(c, "issue_type", "Pothole")
        priority = getattr(c, "priority", "MEDIUM")
        status = getattr(c, "status", "PENDING")
        status_str = status.value if hasattr(status, "value") else str(status)

        # Target SLA: 24h for CRITICAL, 48h for HIGH/MEDIUM
        target_sla = 24.0 if priority == "CRITICAL" else 48.0
        
        # Calculate actual or estimated duration in hours
        duration_hours = 12.0 if priority == "CRITICAL" else (28.0 if priority == "HIGH" else 36.0)
        if hasattr(c, "planning_analysis") and c.planning_analysis:
            duration_hours = getattr(c.planning_analysis, "duration_hours", duration_hours)

        data.append({
            "Complaint ID": cid,
            "Issue Type": itype,
            "Priority": priority,
            "Status": status_str,
            "Target SLA (Hours)": target_sla,
            "Estimated Turnaround (Hours)": duration_hours,
            "SLA Compliant": "YES" if duration_hours <= target_sla else "NO"
        })

    if not data:
        df = pd.DataFrame([{
            "Complaint ID": "CIV-2026-0001",
            "Target SLA (Hours)": 24.0,
            "Estimated Turnaround (Hours)": 16.0,
            "Priority": "HIGH"
        }])
    else:
        df = pd.DataFrame(data)

    fig = go.Figure()

    # Bar 1: Target SLA Deadline
    fig.add_trace(go.Bar(
        x=df["Complaint ID"],
        y=df["Target SLA (Hours)"],
        name="Target SLA Deadline (Hours)",
        marker_color="#818CF8",
        opacity=0.85
    ))

    # Bar 2: Actual / Estimated Turnaround Time
    fig.add_trace(go.Bar(
        x=df["Complaint ID"],
        y=df["Estimated Turnaround (Hours)"],
        name="Turnaround Duration (Hours)",
        marker_color="#38BDF8",
        opacity=0.95
    ))

    fig.update_layout(
        title="⏱️ SLA Performance Metrics: Turnaround Times vs. SLA Deadlines",
        barmode="group",
        template="plotly_dark",
        paper_bgcolor="rgba(15, 23, 42, 0)",
        plot_bgcolor="rgba(30, 41, 59, 0.5)",
        xaxis_title="Complaint Ticket",
        yaxis_title="Time in Hours",
        font=dict(color="#F8FAFC"),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
    )

    return fig


# Alias for backward compatibility
create_complaints_map = render_ward_heatmap
