# PROJECT.md — NEXUS Command System
# ✅ STATUS: GROUND TRUTH ESTABLISHED — Full Repo Wiki Scan Complete (2026-03-01)
# ─────────────────────────────────────────────────────────────────────
# QODER INSTRUCTIONS (Read Every Single Session):
#   STEP 1 → Read this entire file before touching any code
#   STEP 2 → Use Repo Wiki to verify all [VERIFY] and [UNKNOWN] tags
#   STEP 3 → Complete ONLY the assigned task for this session
#   STEP 4 → Run the EXPECTED RESULT checks at the end of each prompt
#   STEP 5 → Update the Task Log below with date + git commit hash
#   STEP 6 → NEVER assume. If something is [UNKNOWN], read the file first.
# ─────────────────────────────────────────────────────────────────────

---

## 🎯 WHAT WE ARE BUILDING

**NEXUS** is an offline Edge-AI Vehicle Tracking Command Center.

It simulates a police CCTV surveillance grid across 20 Hyderabad metro
stations to track a target vehicle in real-time.

- **Target Vehicle:** HR30K2344
- **Server Machine:** Mac Mini M4 (stays at home — acts as Police Server Room)
- **Demo Machine:** Friend's MacBook Air M1 (accesses via Ngrok URL in browser)
- **Demo Narrative:** "The NEXUS server is installed in the Police Control Room.
  Any officer can log in from their laptop or phone from anywhere in the city."
- **Connectivity:** Ngrok creates a secure HTTPS tunnel from Mac Mini to the world
- **Requirement:** Fully offline AI processing — zero cloud dependencies

---

## 🛠️ TECHNOLOGY STACK

### Why Each Tool Exists (Clear PM Decisions)

| Tool | Why We Use It | Input | Expected Output |
|------|--------------|-------|-----------------|
| **Flask** | Web server — handles all HTTP routes and serves dashboard | HTTP requests from browser | JSON responses + HTML dashboard |
| **Flask-SocketIO** | Pushes detections to browser INSTANTLY as they happen — no refresh | Detection event from tracker.py | Real-time card appears on dashboard live |
| **SQLite** | Lightweight local database — no install, works offline, perfect for demo | Detection data (location, time, image path, confidence) | Queryable log of all 20 vehicle hits |
| **OpenCV (cv2)** | Reads image files from station folders, validates them, preprocesses for LPRNet | Raw CCTV image file from station folder | Confirmed readable image + cleaned/resized version for plate reading |
| **LPRNet** | Neural network that reads license plate characters from image — the actual AI recognition | Preprocessed image from OpenCV (94×24 pixels, normalized) | Plate text string e.g. "HR30K2344" + confidence score 0.00–1.00 |
| **Llama 3.2 via Ollama** | Local AI that reads SQLite detection log, answers natural language police questions — no internet | Plain English question + all detection records as context | Human answer e.g. "Vehicle last seen at Miyapur at 10:32 AM" |
| **Leaflet.js** | Renders live interactive map in browser, plots station markers as detections happen | Lat/lng coordinates per station hit from SocketIO event | Live map with red pulsing markers appearing one by one at real metro locations |
| **Ngrok** | Secure public HTTPS tunnel from internet → Port 5001 on Mac Mini M4 | Local Port 5001 | Public URL e.g. https://abc123.ngrok.io — works on any device anywhere |
| **Git** | Version control — if any agent breaks code, one command rolls back to safety | Code changes after each working phase | Safe checkpoints, never lose working state |

### 🔍 The OpenCV + LPRNet Pipeline (Phase 1–5 = Simulated | Phase 6 = Real)

```
Station Folder Image
        ↓
  OpenCV: reads file → validates → resizes to 94×24px → normalizes pixels
        ↓
  LPRNet: processes image → outputs character probabilities → decodes plate string
        ↓
  If confidence > 0.90 AND plate matches "HR30K2344"
        ↓
  CONFIRMED HIT → log to SQLite → copy to /evidence/ → emit via SocketIO
```

> ⚠️ IMPORTANT: Phases 1–5 use SIMULATED detection (folder scanning with
> fake confidence scores). OpenCV in simulation = file validation only.
> LPRNet only activates in Phase 6 (the final live video swap).

---

## 📂 FILE STRUCTURE

```
NEXUS/
│
├── .claude/
│   └── settings.local.json       # Claude IDE settings
│
├── .qoder/
│   ├── agents/                   # Qoder agent configurations (empty)
│   └── skills/                   # Qoder skills (empty)
│
├── evidence/                     # Confirmed hit images (timestamped) — EMPTY currently
│
├── input_stations/               # 20 Hyderabad metro station folders
│   ├── 01_Miyapur/               # 1 image: CAR1_FRAME_00.jpg
│   ├── 02_JNTU/                  # 1 image: CAR1_FRAME_01.jpg
│   ├── 03_KPHB/                  # 1 image: CAR1_FRAME_02.jpg
│   ├── 04_Kukatpally/            # 2 images: CAR1_FRAME_03.jpg, CAR2_FRAME_00.jpg
│   ├── 05_Balanagar/             # 1 image: CAR2_FRAME_01.jpg
│   ├── 06_Moosapet/              # 1 image: CAR2_FRAME_02.jpg
│   ├── 07_BharatNagar/           # 2 images: CAR2_FRAME_03.jpg, CAR3_FRAME_00.jpg
│   ├── 08_Erragadda/             # 2 images: CAR2_FRAME_04.jpg, CAR3_FRAME_01.jpg
│   ├── 09_ESI_Hospital/          # 2 images: CAR2_FRAME_05.jpg, CAR3_FRAME_02.jpg
│   ├── 10_SR_Nagar/              # 2 images: CAR2_FRAME_06.jpg, CAR4_FRAME_00.jpg
│   ├── 11_Ameerpet/              # 2 images: CAR2_FRAME_07.jpg, CAR4_FRAME_01.jpg
│   ├── 12_Punjagutta/            # 2 images: CAR2_FRAME_08.jpg, CAR4_FRAME_02.jpg
│   ├── 13_IrrumManzil/           # 1 image: CAR4_FRAME_03.jpg
│   ├── 14_Khairatabad/           # 1 image: CAR4_FRAME_04.jpg
│   ├── 15_Lakdikapul/            # EMPTY
│   ├── 16_Assembly/              # EMPTY
│   ├── 17_Nampally/              # EMPTY
│   ├── 18_GandhiBhavan/          # EMPTY
│   ├── 19_OsmaniaMedical/        # EMPTY
│   └── 20_LBNagar/               # EMPTY
│
├── logs/
│   └── nexus_logs.db             # SQLite database (28KB, exists and initialized)
│
├── src/
│   ├── app.py                    # Flask & SocketIO core server (250 lines)
│   ├── database.py               # SQLite operations (177 lines)
│   ├── intel_brain.py             # Llama 3.2 AI integration via Ollama
│   └── tracker.py                # Vehicle tracking engine (106 lines)
│
├── templates/
│   └── index.html                # Dashboard UI (484 lines)
│
├── PROJECT.md                    # THIS FILE — update after every task
├── config.yaml                   # Server configuration (port 5001, host 0.0.0.0)
├── rto_database.json             # Mock RTO data with 24 vehicle records
└── server.log                    # Previous server run logs
```

---

## 🔌 API & FUNCTION MAP

### src/app.py
- **Flask port:** 5001 (from config.yaml, fallback 5000)
- **Flask host:** 0.0.0.0 (verified — correct for remote access)
- **Template folder:** `project_root / 'templates'`

**Routes defined:**
| Method | Path | Purpose |
|--------|------|---------|
| GET | `/evidence/<filename>` | Serve evidence images |
| GET | `/stations/<filename>` | Serve station images/videos |
| GET | `/` | Main dashboard (index.html) |
| GET | `/api/status` | System status JSON |
| POST | `/api/reset` | Clear DB + evidence folder |

**SocketIO events emitted by app.py:**
| Event | Data Shape | When |
|-------|------------|------|
| `connected` | `{'message': 'Connected to NEXUS Core'}` | On client connect |
| `pong` | `{'timestamp': ..., 'server': 'nexus'}` | Ping response |
| `new_detection` | `{timestamp, detected_plate, corrected_plate, location, confidence, image_path}` | Detection broadcast |
| `tracking_started` | `{'target_plate': ...}` | Tracking begins |
| `tracking_complete` | `{'target_plate': ..., 'hits_found': N}` | Tracking ends |
| `tracking_error` | `{'target_plate': ..., 'error': ...}` | Error during tracking |

**How app.py calls tracker.py:**
```python
# Line 181-185 in app.py
results = scan_for_target(
    target_plate=target_plate,      # str: uppercase plate from user input
    simulate_detection=True,        # bool: hardcoded True
    socketio=socketio               # SocketIO instance for real-time emits
)
```

### src/tracker.py

**Actual function signature (line 30):**
```python
def scan_for_target(target_plate, simulate_detection=True, socketio=None, **kwargs):
```

**Arguments it accepts:**
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `target_plate` | str | required | License plate to search for |
| `simulate_detection` | bool | `True` | Simulation flag (UNUSED in function body) |
| `socketio` | SocketIO | `None` | SocketIO instance for real-time emits |
| `**kwargs` | dict | `{}` | Catches extra arguments |

**What it does step by step:**
1. Sets base paths for `input_stations/` and `evidence/`
2. Loads config to get DB path
3. Iterates through station folders (sorted)
4. For each station, iterates through image files
5. Calls `run_lprnet_inference()` — checks if target_plate string is in filename
6. On match: timestamps filename, copies to evidence, logs to DB, emits SocketIO event
7. **SNIPER RULE: `break` after first match per station (line 100)**
8. Sleeps 0.5s between stations (simulated processing time)
9. Returns list of detection dictionaries

### src/database.py

**log_detection() exact signature (line 77-84):**
```python
def log_detection(
    db_path: str,
    detected_plate: str,
    location: str,
    corrected_plate: Optional[str] = None,
    image_path: Optional[str] = None,
    confidence: Optional[float] = None,
    timestamp: Optional[str] = None
) -> int
```

**SQLite table name:** `detections`

**Column names and types:**
| Column | Type | Notes |
|--------|------|-------|
| `id` | INTEGER PRIMARY KEY AUTOINCREMENT | Auto-generated |
| `timestamp` | TEXT NOT NULL | ISO format |
| `detected_plate` | TEXT NOT NULL | Raw OCR result |
| `corrected_plate` | TEXT | Fuzzy-corrected |
| `location` | TEXT NOT NULL | Station name |
| `image_path` | TEXT | Evidence file path |
| `confidence` | REAL | 0.0-1.0 score |
| `created_at` | TEXT DEFAULT CURRENT_TIMESTAMP | Auto-generated |

**Other functions present:**
- `load_config(config_path='config.yaml') -> dict`
- `init_database(config_path='config.yaml') -> str`
- `get_recent_detections(db_path, limit=100) -> List[Dict]`
- `get_detections_by_plate(db_path, plate_number) -> List[Dict]`

### templates/index.html

**SocketIO events it listens for:**
| Event | Handler | Action |
|-------|---------|--------|
| `connect` | Updates ws-status to "Connected" | Green indicator |
| `disconnect` | Updates ws-status to "Disconnected" | Red indicator |
| `tracking_started` | showStatus() with 'active' class | "Tracking initiated..." |
| `tracking_complete` | showStatus() with 'complete' class | "Scan complete: N hits" |
| `tracking_error` | showStatus() with 'error' class | Error message display |
| `new_detection` | addDetectionToFeed() | Renders detection card |

**How detection cards are rendered:**
```javascript
// Lines 380-422
function addDetectionToFeed(data) {
    // Creates div with class 'detection-item'
    // Displays: timestamp, plate, station, owner, vehicle model
    // Shows evidence image if data.evidence_path exists (line 398)
    // Keeps only last 20 items
}
```

**UI State:** PARTIALLY WORKING — The UI is functional but has a **data field mismatch bug**:
- tracker.py sends: `image_path` (line 79)
- index.html expects: `evidence_path` (line 398 checks `data.evidence_path`)

This means images won't display in the dashboard even though detections will appear.

---

## 📊 PHASE STATUS

| Phase | Description | Status | Notes |
|-------|-------------|--------|-------|
| Phase 1 | Flask Foundation & State Management | ✅ WORKING | Server starts on 0.0.0.0:5001 (verified in server.log) |
| Phase 2 | SQLite Data Layer | ✅ WORKING | logs/nexus_logs.db exists (28KB), schema initialized |
| Phase 3 | Async Engine (tracker.py + SocketIO) | ✅ COMPLETE | evidence_path fixed, sniper logic verified, empty stations handled |
| Phase 4 | Llama 3.2 Intel Brain | ✅ COMPLETE | intel_brain.py created, /api/intel + /api/rto routes live |
| Phase 5 | 3-Pane Master Dashboard | ✅ COMPLETE | 3-pane command center with Evidence Locker, Live Map, Intel Dossier |
| Phase 6 | Ngrok Remote Access | ✅ COMPLETE | start_nexus.sh created — run after ngrok auth |
| Phase 7 | LPRNet Live Feed Swap | ⏳ FUTURE SCOPE | Replace simulation with real video |

---

## 🐛 BUG LEDGER

### Bug #1 — UI Data Field Mismatch (RESOLVED ✅)
- **Error:** Detection cards appear but images don't display
- **Root Cause:** tracker.py sent `image_path`, index.html expected `evidence_path`
- **Fix Applied:** Changed tracker.py hit dictionary key from `image_path` to `evidence_path`
- **Fixed in:** Prompt 1 — commit f97225a

### Bug #2 — Infinite Inner Loop / Duplicate Hits (RESOLVED ✅)
- **Status:** SNIPER RULE already implemented (line 100 in tracker.py: `break` after first match)
- **Verification:** Code correctly breaks inner loop after first valid CAR image per station

### Bug #3 — Port 5001 Collision (VERIFIED 🔴)
- **Issue:** Ghost Flask process occupies Port 5001 on restart (seen in server.log)
- **Fix:** `kill -9 $(lsof -t -i:5001)` before every server start
- **Handled in:** start_nexus.sh (Prompt 2)

---

## 🗺️ DEMO SETUP (Critical — Read Before Demo Day)

```
[Mac Mini M4 at home]          [Hyderabad Police HQ in your story]
Flask running on Port 5001  →  Ngrok tunnel  →  Public HTTPS URL
                                                        ↓
                                          [Friend's MacBook Air M1]
                                          Opens URL in browser
                                          = Officer's Laptop anywhere
```

**Demo Narrative to Say:**
> "The NEXUS server is permanently installed in the Police Control Room.
> No setup needed on officer devices. Any officer opens this URL on their
> laptop or phone and gets live access to the tracking system from anywhere."

**Demo Day Checklist:** (fill this in after Prompt 4)
- [ ] Mac Mini plugged in and powered on
- [ ] Configure Ngrok authtoken (one-time setup):
  - Sign up at https://dashboard.ngrok.com/signup
  - Get token: https://dashboard.ngrok.com/get-started/your-authtoken
  - Run: `ngrok config add-authtoken YOUR_TOKEN`
- [ ] Run `./start_nexus.sh`
- [ ] Copy Ngrok HTTPS URL → send to friend's MacBook
- [ ] Confirm `/health` loads on MacBook browser
- [ ] Run one test sweep before class
- [ ] Hit RESET → ready for live demo in front of examiner

**Quick Start:**
```bash
# One-time Ngrok setup
ngrok config add-authtoken YOUR_NGROK_TOKEN

# Start the full system
./start_nexus.sh

# Share the HTTPS URL with the officer's device
```

---

## 📋 PROMPT EXECUTION TRACKER

| Prompt | Task | Status | Date | Git Commit Hash |
|--------|------|--------|------|-----------------|
| Prompt 0 | Repo Wiki scan → PROJECT.md ground truth | ✅ COMPLETE | 2026-03-01 | 0631314 |
| Prompt 1 | Git init + tracker.py fix + Phase 3 complete | ✅ COMPLETE | 2026-03-01 | f97225a |
| Prompt 2 | Ngrok setup + remote access working | ✅ COMPLETE | 2026-03-01 | d0057c3 |
| Prompt 3 | Llama brain + 3-pane dashboard (Phase 4+5) | ✅ COMPLETE | 2026-03-01 | 756667f |
| Prompt 4 | Demo hardening + reset flow + dry run | ⏳ | — | — |

---

## 🔄 TASK LOG (Qoder: append a new row after every completed task)

| Date | Task Completed | Files Changed | Git Commit |
|------|---------------|---------------|------------|
| — | PROJECT.md skeleton created | PROJECT.md | — |
| 2026-03-01 | Repo Wiki scan — ground truth established | PROJECT.md | 0631314 |
| 2026-03-01 | Phase 3 complete — evidence_path fixed, sniper logic, empty stations | src/tracker.py, templates/index.html | f97225a |
| 2026-03-01 | Phase 6 complete — Ngrok setup, start_nexus.sh, /health endpoint | src/app.py, start_nexus.sh | d0057c3 |
| 2026-03-01 | Phase 4+5 complete — intel_brain.py, /api/intel, /api/rto, 3-pane dashboard, Leaflet map, station coords | src/intel_brain.py, src/app.py, src/tracker.py, templates/index.html | 756667f |
| 2026-03-01 | Pre-demo fixes — JS errors fixed, full images, AI chat remote, Localtunnel | templates/index.html, start_nexus.sh | 51bab55 |

---

## 📌 ARCHITECTURE DECISIONS (Locked — Do Not Re-debate)

1. **Single server, no microservices** — Flask handles everything on one port
2. **Simulated detection for Phases 1–5** — folder scanning with fake confidence
3. **One image per station (Sniper Logic)** — BREAK after first valid CAR image
4. **Relative image paths only** — no absolute Mac paths, must work via Ngrok
5. **3-pane single dashboard** — not 3 separate pages, one command-center view
6. **Offline everything** — Ollama local, SQLite local, Leaflet via CDN cache
7. **Demo reset via button** — `/api/reset` clears DB + evidence for clean re-runs
