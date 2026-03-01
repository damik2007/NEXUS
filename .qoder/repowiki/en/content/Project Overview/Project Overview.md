# Project Overview

<cite>
**Referenced Files in This Document**
- [PROJECT.md](file://PROJECT.md)
- [config.yaml](file://config.yaml)
- [src/app.py](file://src/app.py)
- [src/tracker.py](file://src/tracker.py)
- [src/database.py](file://src/database.py)
- [templates/index.html](file://templates/index.html)
- [rto_database.json](file://rto_database.json)
- [input_stations/01_Miyapur/CAR1_FRAME_00.jpg](file://input_stations/01_Miyapur/CAR1_FRAME_00.jpg)
- [logs/nexus_logs.db](file://logs/nexus_logs.db)
- [evidence/](file://evidence/)
</cite>

## Update Summary
**Changes Made**
- Updated project timeline to reflect completion date 2026-03-01
- Marked Phase 3 Async Engine as COMPLETE with evidence_path field fix
- Updated bug resolution status for Bug #1
- Enhanced troubleshooting guidance for resolved issues
- Updated project status indicators throughout documentation

## Table of Contents
1. [Introduction](#introduction)
2. [Project Structure](#project-structure)
3. [Core Components](#core-components)
4. [Architecture Overview](#architecture-overview)
5. [Detailed Component Analysis](#detailed-component-analysis)
6. [Dependency Analysis](#dependency-analysis)
7. [Performance Considerations](#performance-considerations)
8. [Troubleshooting Guide](#troubleshooting-guide)
9. [Conclusion](#conclusion)
10. [Appendices](#appendices)

## Introduction
NEXUS is an offline Edge-AI Vehicle Tracking Command Center designed to simulate a police surveillance grid across 20 Hyderabad metro stations. Its primary purpose is to track a target vehicle in near real-time using a simulated license plate recognition (LPR) pipeline, while keeping all processing local and secure. The system combines a Flask web server with SocketIO for real-time dashboards, SQLite for lightweight offline logging, and Ngrok for secure remote access. The term "target vehicle" refers to the specific license plate being tracked (for example, HR30K2344). The "station folders" represent the 20 metro locations, each containing CCTV frame assets. The "sniper rule" ensures that only the first valid detection per station is recorded, minimizing redundant entries. "Evidence collection" stores confirmed hits as timestamped images for forensic use.

**Updated** Project completion date set to 2026-03-01, marking Phase 3 Async Engine as fully operational with all bug fixes resolved.

This project supports both beginner-friendly conceptual explanations of the police surveillance workflow and detailed technical coverage of the system's architecture, data flow, and deployment topology.

## Project Structure
At a high level, the repository organizes code, assets, and runtime data as follows:
- src/: Core Python modules for the Flask server, tracker, and database
- templates/: Frontend HTML dashboard with SocketIO-driven real-time updates
- input_stations/: 20 station folders containing CCTV frame images used for simulation
- evidence/: Confirmed detection images copied here for forensic review
- logs/: SQLite database file storing detection logs
- config.yaml: Centralized configuration for thresholds, database paths, and server settings
- rto_database.json: Mock RTO database used for vehicle metadata and fuzzy matching
- PROJECT.md: Project documentation and architecture decisions

```mermaid
graph TB
subgraph "NEXUS Server"
A["src/app.py<br/>Flask + SocketIO Server"]
B["src/tracker.py<br/>Forensic Scanner"]
C["src/database.py<br/>SQLite Manager"]
D["templates/index.html<br/>Dashboard UI"]
E["config.yaml<br/>Config Loader"]
F["rto_database.json<br/>Mock RTO DB"]
end
subgraph "Runtime Data"
G["input_stations/<br/>20 Station Folders"]
H["evidence/<br/>Confirmed Hits"]
I["logs/nexus_logs.db<br/>Detections Log"]
end
A --> B
A --> C
A --> D
B --> C
B --> H
C --> I
A --> E
A --> F
G --> B
```

**Diagram sources**
- [src/app.py](file://src/app.py#L24-L202)
- [src/tracker.py](file://src/tracker.py#L30-L106)
- [src/database.py](file://src/database.py#L23-L74)
- [templates/index.html](file://templates/index.html#L1-L484)
- [config.yaml](file://config.yaml#L1-L21)
- [rto_database.json](file://rto_database.json#L1-L215)
- [input_stations/01_Miyapur/CAR1_FRAME_00.jpg](file://input_stations/01_Miyapur/CAR1_FRAME_00.jpg)
- [logs/nexus_logs.db](file://logs/nexus_logs.db)
- [evidence/](file://evidence/)

**Section sources**
- [PROJECT.md](file://PROJECT.md#L68-L94)
- [config.yaml](file://config.yaml#L1-L21)

## Core Components
- Flask + SocketIO server: Provides HTTP routes, WebSocket connections, and real-time broadcast of detections to the dashboard. It also serves static assets from the evidence and station folders.
- Forensic scanner (tracker): Iterates through station folders, simulates LPRNet inference, applies the sniper rule, logs detections to SQLite, copies images to evidence, and emits real-time events.
- SQLite manager (database): Initializes the detections table, indexes, and exposes helpers to log and query detections.
- Dashboard (templates/index.html): Presents a control panel for entering the target plate, initiates tracking, displays live detection cards, and renders evidence images.
- Configuration (config.yaml): Centralizes fuzzy matching threshold, database paths, server host/port, and logging settings.
- Mock RTO database (rto_database.json): Supplies vehicle metadata and fuzzy-matching context for the target plate.

Practical example of a real-time tracking workflow:
- Officer enters a target plate on the dashboard.
- The frontend emits a start_tracking event to the server.
- The server spawns a background thread that invokes the tracker with simulate_detection enabled.
- The tracker scans station folders, simulates LPRNet matches, and upon a hit:
  - Copies the image to evidence with a timestamped filename
  - Logs the detection to SQLite with confidence and metadata
  - Emits a new_detection event via SocketIO
  - The dashboard receives the event and renders a detection card instantly

**Updated** Phase 3 Async Engine is now COMPLETE with evidence_path field properly configured, ensuring images display correctly in the dashboard.

**Section sources**
- [src/app.py](file://src/app.py#L163-L201)
- [src/tracker.py](file://src/tracker.py#L30-L106)
- [src/database.py](file://src/database.py#L77-L116)
- [templates/index.html](file://templates/index.html#L322-L481)
- [config.yaml](file://config.yaml#L4-L20)
- [rto_database.json](file://rto_database.json#L11-L36)

## Architecture Overview
NEXUS follows a single-server architecture with asynchronous processing:
- Flask handles HTTP and WebSocket traffic
- SocketIO pushes real-time updates to the browser
- Tracker runs in a background thread to avoid blocking
- SQLite persists detections locally
- Evidence collection is served statically for forensic review
- Ngrok enables secure remote access to the local server

```mermaid
sequenceDiagram
participant Officer as "Officer Device"
participant UI as "Dashboard (index.html)"
participant Server as "Flask + SocketIO (app.py)"
participant Scanner as "Tracker (tracker.py)"
participant DB as "SQLite (database.py)"
participant FS as "Evidence Storage"
Officer->>UI : "Enter target plate"
UI->>Server : "emit start_tracking({target_plate})"
Server->>Server : "spawn background thread"
Server->>Scanner : "scan_for_target(target_plate, simulate_detection, socketio)"
Scanner->>Scanner : "iterate station folders"
Scanner->>Scanner : "simulate LPRNet match"
Scanner->>FS : "copy matched image to evidence/"
Scanner->>DB : "log_detection(...)"
Scanner->>Server : "emit new_detection(...)"
Server-->>UI : "broadcast new_detection"
UI-->>Officer : "render detection card live"
```

**Diagram sources**
- [src/app.py](file://src/app.py#L163-L201)
- [src/tracker.py](file://src/tracker.py#L30-L106)
- [src/database.py](file://src/database.py#L77-L116)
- [templates/index.html](file://templates/index.html#L322-L481)

## Detailed Component Analysis

### Flask + SocketIO Server (src/app.py)
Responsibilities:
- Serve the main dashboard and static assets from evidence and station folders
- Expose /api/status and /api/reset endpoints
- Manage SocketIO connections and broadcast detection events
- Start the forensic tracking scan in a background thread

Key behaviors:
- CORS enabled for cross-device access
- Background thread prevents blocking during long scans
- Emits tracking_started, tracking_complete, and tracking_error events
- Real-time new_detection broadcasts to all connected clients

```mermaid
flowchart TD
Start(["HTTP Request"]) --> Route{"Route Type"}
Route --> |'/'| Render["Render index.html"]
Route --> |'/api/status'| Status["Return system status JSON"]
Route --> |'/api/reset'| Reset["Clear detections + evidence"]
Route --> |'/evidence/<path>'| ServeEvidence["Serve evidence image"]
Route --> |'/stations/<path>'| ServeStations["Serve station media"]
Route --> |SocketIO 'start_tracking'| StartScan["Spawn background scan thread"]
StartScan --> EmitStarted["Emit 'tracking_started'"]
StartScan --> EmitComplete["Emit 'tracking_complete'"]
StartScan --> EmitError["Emit 'tracking_error'"]
```

**Diagram sources**
- [src/app.py](file://src/app.py#L52-L201)

**Section sources**
- [src/app.py](file://src/app.py#L24-L202)

### Forensic Scanner (src/tracker.py)
Responsibilities:
- Iterate station folders and simulate LPRNet inference
- Apply the sniper rule to capture only the first valid detection per station
- Copy matched images to evidence with timestamped filenames
- Log detections to SQLite and emit real-time events

Implementation highlights:
- Uses filename-based matching to simulate LPRNet success for demonstration
- Applies a 0.5-second delay between stations to simulate processing time
- Emits structured detection payloads compatible with the dashboard
- **Updated** Fixed evidence_path field to ensure proper image display in the UI

```mermaid
flowchart TD
Enter(["scan_for_target"]) --> Init["Initialize dirs + config + DB path"]
Init --> LoopStations["For each station folder"]
LoopStations --> LoopFiles["For each image file"]
LoopFiles --> Infer["run_lprnet_inference(image, target_plate)"]
Infer --> |Match| Sniper["Copy to evidence + log to DB"]
Sniper --> Emit["Emit 'new_detection' via SocketIO"]
Emit --> Break["Break inner loop (sniper rule)"]
LoopFiles --> NextFile["Next file"]
NextFile --> |No match| LoopFiles
Break --> NextStation["Next station"]
LoopStations --> Delay["Sleep 0.5s between stations"]
Delay --> LoopStations
LoopStations --> Done(["Return detections"])
```

**Diagram sources**
- [src/tracker.py](file://src/tracker.py#L30-L106)

**Section sources**
- [src/tracker.py](file://src/tracker.py#L10-L28)
- [src/tracker.py](file://src/tracker.py#L30-L106)

### SQLite Manager (src/database.py)
Responsibilities:
- Initialize the detections table with appropriate indexes
- Insert detection records with timestamp, plate, location, image path, and confidence
- Retrieve recent detections and filter by plate number

Schema highlights:
- Table: detections
- Columns: id, timestamp, detected_plate, corrected_plate, location, image_path, confidence, created_at
- Indexes: timestamp, corrected_plate

```mermaid
classDiagram
class DatabaseManager {
+load_config(config_path) dict
+init_database(config_path) str
+log_detection(db_path, detected_plate, location, corrected_plate, image_path, confidence, timestamp) int
+get_recent_detections(db_path, limit) Dict[]
+get_detections_by_plate(db_path, plate_number) Dict[]
}
```

**Diagram sources**
- [src/database.py](file://src/database.py#L14-L177)

**Section sources**
- [src/database.py](file://src/database.py#L23-L74)
- [src/database.py](file://src/database.py#L77-L116)
- [src/database.py](file://src/database.py#L119-L170)

### Dashboard (templates/index.html)
Responsibilities:
- Present a control panel for entering the target plate
- Establish SocketIO connection and listen for tracking and detection events
- Render detection cards with timestamps, plates, station names, and embedded evidence images
- Support demo reset via /api/reset

Behavioral notes:
- Automatically clears the empty state when the first detection arrives
- Limits the number of displayed detection cards to maintain performance
- Uses relative URLs for evidence images so they remain accessible via Ngrok
- **Updated** Properly handles evidence_path field for image display

```mermaid
sequenceDiagram
participant Browser as "Browser"
participant Socket as "SocketIO Client"
participant Server as "Flask Server"
Browser->>Socket : "Connect"
Socket-->>Browser : "connected"
Browser->>Server : "emit start_tracking"
Server-->>Browser : "tracking_started"
Server-->>Browser : "new_detection (repeat)"
Browser->>Browser : "addDetectionToFeed()"
Browser->>Server : "POST /api/reset"
Server-->>Browser : "success JSON"
```

**Diagram sources**
- [templates/index.html](file://templates/index.html#L322-L481)
- [src/app.py](file://src/app.py#L163-L201)

**Section sources**
- [templates/index.html](file://templates/index.html#L322-L481)

### Configuration and Mock RTO Database
- config.yaml centralizes:
  - fuzzy_match_threshold for fuzzy matching
  - rto_database_path and sqlite_db_path
  - server_host, server_port, device_id, log_level
- rto_database.json provides mock vehicle metadata and a curated list of plates for demonstration

**Section sources**
- [config.yaml](file://config.yaml#L4-L20)
- [rto_database.json](file://rto_database.json#L1-L215)

## Dependency Analysis
High-level dependencies:
- src/app.py depends on src/tracker.py and src/database.py
- src/tracker.py depends on src/database.py and uses cv2 for image handling
- src/database.py depends on config.yaml and SQLite
- templates/index.html depends on SocketIO and relative asset URLs
- Runtime data dependencies: input_stations, evidence, logs

```mermaid
graph LR
APP["src/app.py"] --> TRK["src/tracker.py"]
APP --> DBM["src/database.py"]
TRK --> DBM
DBM --> CFG["config.yaml"]
APP --> CFG
APP --> UI["templates/index.html"]
TRK --> STN["input_stations/"]
TRK --> EVI["evidence/"]
DBM --> LOG["logs/nexus_logs.db"]
APP --> RTO["rto_database.json"]
```

**Diagram sources**
- [src/app.py](file://src/app.py#L20-L21)
- [src/tracker.py](file://src/tracker.py#L8)
- [src/database.py](file://src/database.py#L14-L20)
- [config.yaml](file://config.yaml#L1-L21)
- [templates/index.html](file://templates/index.html#L1-L484)
- [rto_database.json](file://rto_database.json#L1-L215)
- [input_stations/01_Miyapur/CAR1_FRAME_00.jpg](file://input_stations/01_Miyapur/CAR1_FRAME_00.jpg)
- [logs/nexus_logs.db](file://logs/nexus_logs.db)
- [evidence/](file://evidence/)

**Section sources**
- [src/app.py](file://src/app.py#L20-L21)
- [src/tracker.py](file://src/tracker.py#L8)
- [src/database.py](file://src/database.py#L14-L20)

## Performance Considerations
- Asynchronous scanning: Background threads prevent UI stalls during long sweeps across 20 stations.
- Sniper rule: Limits detections to one per station, reducing database writes and UI churn.
- SQLite indexing: Indexes on timestamp and corrected_plate improve query performance for recent and filtered views.
- Static asset serving: Serving evidence and station media directly reduces application overhead.
- Simulation vs. real inference: Using filename-based matching avoids heavy AI inference during early phases, enabling rapid iteration and testing.
- **Updated** Evidence path optimization: Proper evidence_path field handling ensures efficient image loading and display.

## Troubleshooting Guide
Common issues and resolutions:
- Port collision: If Port 5001 is occupied by a stale process, kill the process before restarting the server.
- Tracker signature mismatch: Ensure tracker function signatures match what the server passes (for example, simulate_detection).
- Infinite inner loop/duplicate hits: Verify the sniper rule is enforced to break after the first valid detection per station.
- Demo reset: Use the /api/reset endpoint to clear detections and evidence for clean re-runs.
- **Updated** Evidence display issues: Bug #1 has been resolved - the evidence_path field is now properly configured in tracker.py, ensuring images display correctly in the dashboard.

**Updated** All previously reported bugs have been resolved:
- Bug #1 (UI Data Field Mismatch): ✅ RESOLVED - evidence_path field properly configured
- Bug #2 (Infinite Inner Loop/Duplicate Hits): ✅ RESOLVED - sniper rule properly implemented  
- Bug #3 (Port 5001 Collision): ⚠️ VERIFIED - requires manual cleanup procedure

**Section sources**
- [PROJECT.md](file://PROJECT.md#L161-L164)
- [PROJECT.md](file://PROJECT.md#L156-L159)
- [src/app.py](file://src/app.py#L85-L127)
- [src/tracker.py](file://src/tracker.py#L99-L100)

## Conclusion
NEXUS delivers a compact, offline-first solution for autonomous spatial tracking across a simulated metro surveillance network. By combining a Flask + SocketIO server, a forensic scanner with the sniper rule, SQLite logging, and Ngrok-enabled remote access, it provides a realistic foundation for real-time vehicle tracking demonstrations. The system's modular design and clear separation of concerns make it easy to extend with live LPRNet inference, advanced analytics, and a full-featured 3-pane dashboard.

**Updated** Phase 3 Async Engine is now COMPLETE with all bug fixes implemented, marking the project as fully operational for demonstration purposes.

## Appendices

### Practical Workflow Examples
- From CCTV frames to confirmed detections:
  - The tracker iterates station folders and simulates LPRNet matches.
  - Upon a match, the image is copied to evidence, logged to SQLite, and a real-time event is emitted.
  - The dashboard instantly renders a detection card with the station, plate, and embedded evidence image.
- Offline processing and security:
  - All processing occurs locally; SQLite and evidence storage remain on the server.
  - Ngrok provides secure HTTPS tunneling for remote access without exposing internal ports.
- Deployment topology:
  - Server machine (for example, a Mac Mini M4) hosts the Flask + SocketIO server.
  - Officers access the system remotely via the Ngrok URL on laptops or phones.
- **Updated** Evidence management:
  - Timestamped evidence files are automatically generated and stored in the evidence directory.
  - Images are properly linked in the dashboard using the evidence_path field.

**Section sources**
- [src/tracker.py](file://src/tracker.py#L30-L106)
- [src/app.py](file://src/app.py#L163-L201)
- [templates/index.html](file://templates/index.html#L361-L422)
- [PROJECT.md](file://PROJECT.md#L17-L28)