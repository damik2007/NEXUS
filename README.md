# 🚨 NEXUS — Edge-AI Vehicle Tracking Command Center

> *"The server lives in the Police Control Room. Every officer accesses it from their device — from anywhere in the city."*

![Python](https://img.shields.io/badge/Python-3.10+-blue)
![Flask](https://img.shields.io/badge/Flask-SocketIO-green)
![Llama](https://img.shields.io/badge/Llama-3.2-orange)
![SQLite](https://img.shields.io/badge/SQLite-Offline-lightgrey)
![License](https://img.shields.io/badge/License-MIT-yellow)

---

## 🎯 What Is NEXUS?

NEXUS is an **offline Edge-AI vehicle tracking command center** that simulates a police CCTV surveillance grid across 20 Hyderabad metro stations.

Enter a suspect vehicle's number plate → NEXUS scans all 20 stations → shows you where the vehicle was spotted, when, with evidence photos, a live map trail, and an AI analyst you can interrogate in plain English.

**Zero cloud. Zero internet. Runs entirely on local hardware.**

---




### Demo Screenshots

| Evidence Locker | Live Map | Intel Dossier |
|----------------|----------|---------------|
| Red-bordered detection cards with car photos | Real Hyderabad metro GPS coordinates | Owner profile + Llama AI chat |
<img width="1920" height="959" alt="Screenshot 2026-03-02 at 12 11 02 AM" src="https://github.com/user-attachments/assets/5ef35714-808e-4bc4-94c7-7f1e74ffee98" />
<img width="1920" height="951" alt="Screenshot 2026-03-02 at 12 11 48 AM" src="https://github.com/user-attachments/assets/ad34b4b1-7bfb-4c5d-b250-bb4f71739c80" />


---

## ⚡ Key Features

- **Real-time detection feed** — WebSocket pushes detections to browser instantly, no refresh
- **Live tactical map** — Leaflet.js plots red markers at real Hyderabad metro GPS coordinates
- **AI interrogation** — Ask Llama 3.2 questions in plain English, get answers from real database
- **RTO database** — Mock vehicle registry with owner names, chassis numbers, criminal status
- **Evidence trail** — Timestamped photos with realistic yesterday timestamps and travel gaps
- **Multi-device access** — Works on any phone, laptop, tablet via HTTPS tunnel
- **Self-healing server** — PM2 auto-restarts Flask and tunnel if anything crashes
- **One-command demo reset** — Clears all data for fresh demo runs

---

## 🛠️ Technology Stack

| Tool | Why | Role |
|------|-----|------|
| **Flask** | Lightweight Python web server | HTTP routes, serves dashboard |
| **Flask-SocketIO** | Real-time push without polling | Instant detection cards in browser |
| **SQLite** | Zero-install, offline database | Detection logs, evidence trail |
| **OpenCV (cv2)** | Image validation | Reads and validates station images |
| **Llama 3.2 via Ollama** | Local AI, no cloud | Natural language querying of detections |
| **Leaflet.js** | Free mapping, no API key | Live map with metro station markers |
| **Localtunnel** | HTTPS tunnel, no account needed | Remote access from any device |
| **PM2** | Enterprise process manager | Auto-restart on crash, production logging |

---

## 🚗 Tracked Vehicles

| Plate | Vehicle | Color | Status |
|-------|---------|-------|--------|
| **HR30K2344** | Hyundai Santro Xing | White | 🔴 BLACKLISTED |
| **HR26DG7793** | Ford Endeavour Titanium | Black | 🔴 STOLEN |
| **HR26DF9390** | Hyundai Creta SX | Red | 🔴 WANTED |
| **HR26EA7905** | Hyundai i20 Sportz | White | 🔴 BLACKLISTED |

---

## 🗺️ Coverage — 20 Hyderabad Metro Stations

```
Miyapur → JNTU → KPHB → Kukatpally → Balanagar →
Moosapet → BharatNagar → Erragadda → ESI Hospital →
SR Nagar → Ameerpet → Punjagutta → IrrumManzil →
Khairatabad → LakdiKaPul → Assembly → Nampally →
GandhiBhavan → OsmaniaMedical → LB Nagar
```

---

## 📋 Architecture

```
User enters plate number
        ↓
Flask receives request (app.py)
        ↓
tracker.py scans 20 station folders
        ↓
PLATE_MAP: HR30K2344 → search CAR1 files
        ↓
HIT found → copy to evidence/ + log to SQLite
        ↓
SocketIO emits: location + timestamp + GPS + image
        ↓
┌─────────────────────────────────────┐
│         index.html updates          │
│  LEFT:   Detection card added       │
│  CENTER: Map marker at GPS coords   │
│  RIGHT:  Detection counter updates  │
└─────────────────────────────────────┘
        ↓
User asks AI: "Where was vehicle first seen?"
        ↓
intel_brain.py reads ALL SQLite detections
        ↓
Sends context + question to Llama 3.2
        ↓
"HR30K2344 first detected at Miyapur
 on 2026-02-28 at 10:16 AM, 97.3% confidence"
```

---

## 🚀 Quick Start

### Prerequisites

```bash
# Required
Python 3.10+
Node.js (for PM2 + Localtunnel)
Ollama with Llama 3.2

# Install Ollama
brew install ollama
ollama pull llama3.2
```

### Installation

```bash
# Clone the repo
git clone https://github.com/damik2007/NEXUS.git
cd NEXUS

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install Python dependencies
pip install flask flask-socketio opencv-python requests pyyaml

# Install PM2 and Localtunnel
npm install -g pm2 localtunnel

# Make start script executable
chmod +x start_nexus.sh
```

### Run NEXUS

```bash
# Start everything with one command
./start_nexus.sh
```

You will see:
```
✅ Sleep prevention active
✅ Port 5001 cleared
✅ Virtual environment active
✅ Database backed up
✅ PM2 processes started
✅ Health check passed — NEXUS ONLINE

🔗 DEMO URL: https://nexus-police.loca.lt
```

### Access the Dashboard

```
Local:  http://localhost:5001
Remote: https://nexus-police.loca.lt
        (first visit: click "Continue" + enter IP)
```

---

## 🎮 How to Use

1. **Open dashboard** in browser
2. **Enter plate number** — try `HR30K2344`
3. **Click Start Tracking**
4. Watch 3 panels update simultaneously:
   - Evidence cards appear one by one
   - Red markers plot on Hyderabad map
   - Intel dossier loads owner profile
5. **Ask the AI** — type any question in the chat:
   - *"Where was the vehicle first spotted?"*
   - *"How many stations detected the target?"*
   - *"Summarize the suspect's route"*
6. **Click RESET** for a fresh demo run

---

## 📂 File Structure

```
NEXUS/
├── src/
│   ├── app.py              # Flask + SocketIO server
│   ├── tracker.py          # Vehicle scanning engine
│   ├── intel_brain.py      # Llama 3.2 AI integration
│   └── database.py         # SQLite operations
├── templates/
│   └── index.html          # 3-pane command center UI
├── input_stations/         # 20 metro station folders with images
├── evidence/               # Confirmed hit photos (generated)
├── logs/                   # SQLite database
├── ecosystem.config.js     # PM2 process configuration
├── start_nexus.sh          # One-command boot script
├── rto_database.json       # Mock RTO vehicle registry
└── config.yaml             # Server configuration
```

---

## 🔌 API Reference

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Main dashboard |
| GET | `/health` | Server health check |
| GET | `/api/status` | System status JSON |
| GET | `/api/rto/<plate>` | RTO lookup for plate |
| POST | `/api/intel` | AI question answering |
| POST | `/api/reset` | Clear all detections |

### SocketIO Events

| Event | Direction | When |
|-------|-----------|------|
| `tracking_started` | Server → Client | Scan begins |
| `new_detection` | Server → Client | Vehicle spotted at station |
| `detection_miss` | Server → Client | Station had no match |
| `tracking_complete` | Server → Client | All 20 stations scanned |
| `system_reset` | Server → Client | Dashboard cleared |

---

## 🧠 AI Chat Examples

```
You:  "Where was HR30K2344 first spotted?"
AI:   "HR30K2344 was first detected at 01_Miyapur
       station on 2026-02-28 at 10:16 AM with
       97.3% confidence."

You:  "Summarize the suspect's route"
AI:   "The vehicle was tracked moving south through
       9 stations over approximately 5 hours,
       entering at Miyapur (10:16 AM) and last
       seen at Punjagutta (3:02 PM)."
```

---

## 🔒 Self-Healing Architecture

```
PM2 monitors both processes 24/7:

nexus-server (Flask):
  Crash → PM2 detects → restarts in 3 seconds
  Log: logs/nexus-out.log + nexus-error.log

nexus-tunnel (Localtunnel):
  Drop → PM2 detects → reconnects in 3 seconds
  Log: logs/tunnel-out.log

Mac Mini sleep prevention:
  caffeinate -i runs in background
  Server stays alive for 7+ hours unattended
```

---

## 🗺️ Demo Day Setup

```bash
# Morning of demo (5 minutes total)
cd ~/Desktop/NEXUS
./start_nexus.sh          # Boot everything
# Wait for all green checkmarks
# Test on phone once
# Click RESET
# Leave home
# Server runs itself all day
```

---

## 🔭 Future Scope

| Phase | Feature | Status |
|-------|---------|--------|
| Phase 7 | LPRNet live plate recognition | Planned |
| Phase 8 | Real CCTV camera integration | Planned |
| Phase 9 | Multi-city deployment | Planned |
| Phase 10 | Cloud hybrid mode | Planned |

> Currently uses simulated detection (folder scanning). Phase 7 replaces this with LPRNet neural network reading actual license plates from live video feeds.

---

## 💡 Why Offline-First?

Real police tracking systems cost crores and require cloud infrastructure. NEXUS proves the same architecture works:

- On commodity hardware (Mac Mini M4)
- With zero internet dependency  
- At zero infrastructure cost
- In areas with poor connectivity
- With data that never leaves the device

---

## 🎓 About This Project

Built as a 4th semester Computer Science mini project at [Your College Name].

**Role:** Product Manager + Developer  
**Timeline:** One weekend  
**Stack decisions:** All architecture choices made independently with documented reasoning in PROJECT.md

---

## 📄 License

MIT License — free to use, modify, and distribute.

---

## 🤝 Connect

**Damik Reddy**  
[LinkedIn]([https://linkedin.com/in/your-profile](https://www.linkedin.com/in/damik-reddy-2a3a39323/overlay/about-this-profile/?lipi=urn%3Ali%3Apage%3Ad_flagship3_profile_view_base%3BtkN4rwXGSbK0UDB0EtsTug%3D%3D)) | [GitHub](https://github.com/damik2007)

---

*"Built small. Thinks big. Runs offline."*
