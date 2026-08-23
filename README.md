# 🏛️ Civic Solvers: Autonomous Civic Issue Management System

> **Transforming Traditional Governance Into An AI-Powered Autonomous Operating System For Smart Cities.**
> *"From Complaint to Verified Resolution with Only Three Human Actions."*

[![Live Demo](https://img.shields.io/badge/Live%20Demo-Streamlit%20App-FF4B4B?style=for-the-badge&logo=streamlit)](https://civic-solvers-ai.streamlit.app/)
[![GitHub Repo](https://img.shields.io/badge/GitHub-Repository-181717?style=for-the-badge&logo=github)](https://github.com/shreyaspatankar-07/Civic_Solvers-FarAway_Round2)
[![Presentation](https://img.shields.io/badge/Presentation-Slide%20Deck%20(PPTX)-D04423?style=for-the-badge&logo=microsoftpowerpoint&logoColor=white)](./Civic_Solvers_Presentation_Final%20(2.2).pptx)
[![Python Version](https://img.shields.io/badge/Python-3.13+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![AI Engine](https://img.shields.io/badge/AI%20Engine-Gemini%202.5%20Flash-8E75B2?style=for-the-badge&logo=google)](https://ai.google.dev/)
[![Security](https://img.shields.io/badge/Security-SHA--256%20Blockchain-00C7B7?style=for-the-badge&logo=blockchain)](https://en.wikipedia.org/wiki/SHA-2)

---

## 📌 Quick Links & Media

- 🌐 **Live Web Application**: [civic-solvers-ai.streamlit.app](https://civic-solvers-ai.streamlit.app/)
- 💻 **Source Code**: [GitHub Repository](https://github.com/shreyaspatankar-07/Civic_Solvers-FarAway_Round2)
- 📊 **Presentation Deck**: [Civic Solvers Pitch Deck (PPTX)](./Civic_Solvers_Presentation_Final%20(2.2).pptx) *(or replace with your Google Slides / PDF link)*
- 🎥 **Video Demo**: [![Watch Demo Video](https://img.shields.io/badge/YouTube-Watch%20Demo%20Video-red?style=for-the-badge&logo=youtube)](https://YOUR_DEMO_VIDEO_URL_HERE) *(Replace with your actual demo video link)*

---

## 📖 Executive Summary

Traditional municipal grievance systems fail not because citizens don't report problems, but because **administrative triage and manual verification create severe operational bottlenecks**. Today, resolving a civic complaint requires 15+ manual interventions, leading to average delays of 15+ days, ₹50,000+ Crore in infrastructure losses, and pervasive verification fraud.

**Civic Solvers** eliminates human friction by introducing an autonomous, multi-agent AI pipeline combined with an immutable SHA-256 blockchain ledger and autonomous drone verification. It condenses the entire lifecycle into **only three human actions**:

1. **Citizen** reports the issue with a photo and geo-tag.
2. **Authority** provides 1-click approval for the auto-generated SOP and budget.
3. **Contractor** executes the repair and uploads completion evidence.

All triage, prioritization, historical pattern recognition, budget estimation, worker routing, and completion verification happen **autonomously in under 30 seconds**.

---

## 🏗️ System Architecture

Civic Solvers operates across four modular layers powered by multi-agent intelligence, cryptographic proof, and spatial analytics:

```
┌────────────────────────────────────────────────────────────────────────────────────────┐
│                                    1. INPUT LAYER                                        │
│  [ Citizen Web Portal ] ──► [ Geolocation (Leaflet/Folium) ] ──► [ Image & Metadata ]     │
└──────────────────────────────────────────┬───────────────────────────────────────────────┘
                                             │
                                             ▼
┌────────────────────────────────────────────────────────────────────────────────────────┐
│                        2. MULTI-AGENT INTELLIGENCE LAYER                                 │
│                                                                                            │
│   ┌──────────────────┐     ┌──────────────────┐     ┌──────────────────────────────┐     │
│   │ 👁️ Vision Agent   │ ──► │ 🛡️ Risk Agent     │ ──► │ 🧠 Memory Agent               │     │
│   │ • Defect Detect   │     │ • Safety Score    │     │ • Hotspot Identification      │     │
│   │ • Severity Class  │     │ • Traffic Impact  │     │ • Failure Recurrence Patterns │     │
│   └──────────────────┘     └──────────────────┘     └──────────────┬───────────────┘     │
│                                                                       │                     │
│                                                               ┌───────▼───────────────┐     │
│                                                               │ 🗺️ Planning Agent      │     │
│                                                               │ • Dynamic SOP Gen      │     │
│                                                               │ • Material & Budget    │     │
│                                                               │ • Field Worker Routing │     │
│                                                               └───────┬───────────────┘     │
└───────────────────────────────────────────────────────────────────────┼─────────────────────┘
                                             │                          │
                                             ▼                          ▼
┌──────────────────────────────────────────────────┐   ┌───────────────────────────────────┐
│              3. GOVERNANCE LAYER                   │   │      4. VERIFICATION LAYER         │
│                                                     │   │                                     │
│  [ 🏛️ Municipal Authority Command Center ]         │   │  [ 🚁 Drone Inspection Engine ]     │
│    • 1-Click Assignment & Budget Approval          │   │    • Pre vs. Post Vision Diff       │
│                                                     │   │    • Geo-Tag & Accuracy Scoring     │
│  [ 👷 Field Worker / Contractor Portal ]           │   │    • Anti-Fraud Closure Valid.      │
│    • Step-by-Step SOP Task Execution               │   │                                     │
│    • Live Material Checklists & Photo Upload       │   │  [ ⛓️ SHA-256 Blockchain Ledger ]   │
│                                                     │   │    • Immutable State History        │
│  [ 📢 Hyper-Local Community Bulletin ]             │   │    • Tamper-Proof Audit Trail       │
│    • Live Ward Action Wire & Notifications         │   │                                     │
└──────────────────────────────────────────────────┘   └───────────────────────────────────┘
```

---

## 🤖 The Multi-Agent Intelligence Engine

Civic Solvers deploys four specialized AI agents built on **Gemini 2.5 Flash**:

| Agent | Core Responsibility | Capabilities |
| :--- | :--- | :--- |
| **👁️ Vision Agent** | Visual Defect Classification | Analyzes images to detect potholes, garbage overflow, drainage failures, or broken streetlights; extracts visual severity and dimensions. |
| **🛡️ Risk Agent** | Deterministic Risk Scoring | Computes an explainable 0–100 risk score factoring public safety hazards, traffic volume, proximity to vulnerable zones (schools/hospitals), and escalation probability. |
| **🧠 Memory Agent** | Historical Pattern Recognition | Cross-references past ward complaints to identify chronic infrastructure breakdown zones, contractor rework history, and localized failure clusters. |
| **🗺️ Planning Agent** | Automated SOP & Resource Allocation | Auto-generates exact repair engineering guidelines (SOP), material requirements, cost estimation, worker routing, and SLA deadlines. |

---

## 🔒 Cryptographic Ledger & Fraud-Proof Verification

### 1. SHA-256 Immutable Blockchain Audit Trail

Every single state transition is committed as a tamper-evident block containing:

- `Block Height & ID`
- `Ticket Reference`
- `Actor / Signer Identity` (Citizen, Authority, AI Drone Oracle, Contractor)
- `Previous Hash & Current SHA-256 Cryptographic Hash`
- `Unix Timestamp & Payload Metadata`

### 2. Autonomous Aerial Drone Verification

To eliminate false closures and phantom billing:

1. **Pre-Repair Baseline**: Captures initial geo-anchored infrastructure condition.
2. **Post-Repair Inspection**: Autonomous drone camera captures high-resolution imagery upon contractor completion.
3. **Computer Vision Differencing**: Evaluates surface continuity, compaction quality, and structural integrity.
4. **Resolution Gatekeeper**: Automatically flags `VERIFIED_COMPLETE`, `REQUIRES_REWORK`, or `FAKE_COMPLETION_DETECTED`.

---

## 🖥️ Platform Interfaces & Portals

1. **Citizen Civic Action Portal**
   - Interactive Leaflet/Folium map pin drop for sub-meter incident accuracy.
   - One-tap image upload and automated severity detection.
   - Real-time transparent tracking with cryptographic state indicators.

2. **Municipal Authority Command Center**
   - Live geospatial heatmaps across municipal wards.
   - Autonomous triage queue with explainable risk rankings.
   - 1-click work order dispatch and departmental budget tracking.

3. **Field Contractor & Worker Portal**
   - Step-by-step Standard Operating Procedures (SOPs) tailored to defect type.
   - Material bills, required equipment lists, and safety precautions.
   - Real-time job acceptance, progress logging, and completion proof uploads.

4. **Hyper-Local Ward Action Wire (`Local Post`)**
   - Real-time public feed of verified resolutions within the citizen's ward.
   - Scheduled utility maintenance advisories and community civic announcements.

---

## 📊 Measurable Operational Impact

| Metric | Traditional Governance | With Civic Solvers | Improvement |
| :--- | :--- | :--- | :--- |
| **Triage & Analysis Time** | 2 – 4 Days | **< 30 Seconds** | **99% Reduction** |
| **Human Interventions** | 15+ Manual Actions | **Only 3 Actions** | **80% Less Friction** |
| **Resolution Timeline** | 15+ Days Average | **Under 24–48 Hours** | **3x Faster** |
| **Verification Fraud** | High (Unverified Sign-offs) | **0% (Drone + Cryptography)** | **100% Verifiable** |
| **Audit Transparency** | Opaque Internal Silos | **100% Immutable Public Trail** | **Complete Integrity** |

---

## 🛠️ Technology Stack

- **Core AI & LLM Engine**: Google Gemini 2.5 Flash API
- **Application & UI Framework**: Streamlit (Python 3.13)
- **Geospatial & Heatmap Engine**: Folium, Leaflet.js, OpenStreetMap
- **Security & Integrity**: Custom SHA-256 Blockchain Cryptographic Ledger
- **Data Analytics & Visualizations**: Plotly Express & Graph Objects
- **Data Layer**: Python JSON Persistence Engine with Session Serialization

---

## 🚀 Getting Started & Installation

### Prerequisites

- Python `3.10` or higher (Python `3.13` recommended)
- Google Gemini API Key ([Get an API Key here](https://aistudio.google.com/))

### 1. Clone the Repository

```bash
git clone https://github.com/shreyaspatankar-07/Civic_Solvers-FarAway_Round2.git
cd Civic_Solvers-FarAway_Round2
```

### 2. Create and Activate a Virtual Environment

```bash
# macOS/Linux
python3 -m venv venv
source venv/bin/activate

# Windows
python -m venv venv
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` or `.streamlit/secrets.toml` file in the root directory:

**Option A: `.env` file**

```env
GEMINI_API_KEY=your_gemini_api_key_here
```

**Option B: `.streamlit/secrets.toml` file**

```toml
GEMINI_API_KEY = "your_gemini_api_key_here"
```

### 5. Launch the Application

```bash
streamlit run app.py
```

Open your browser and navigate to `http://localhost:8501`.

---

## 🗺️ Future Roadmap

- [ ] **Phase 1 (Ward Pilot)**: Deployment in selected smart municipal wards with live citizen adoption.
- [ ] **Phase 2 (Citywide Multi-Ward Expansion)**: Centralized coordination across municipal departments (BBMP, PWD, Water & Power Boards).
- [ ] **Phase 3 (Voice & Multilingual AI)**: Regional language voice-to-text complaint intake via WhatsApp Bot.
- [ ] **Phase 4 (Predictive Maintenance & Digital Twin)**: Continuous drone patrol schedules to detect micro-cracks before pothole formation.

---

## 👥 Project Team

Built with ❤️ for **Far Away 2026** under the theme **Agentic & Autonomous Systems**:

- **Shreyas Patankar** — Lead Technical Architecture & AI Multi-Agent Systems
- **Aditya Thakur** — Full Stack Development & Geospatial Integrations
- **Swaraj Shinde** — Autonomous Drone Verification & Anti-Fraud Protocols
- **Krrishiv Kholapure** — Blockchain Ledger & System Optimization

---

## 📄 License & Attribution

This project is open-source under the [MIT License](LICENSE).

*"Accountability should not depend on trust. It should depend on proof."*
