# Computer Vision Processing

<cite>
**Referenced Files in This Document**
- [PROJECT.md](file://PROJECT.md)
- [config.yaml](file://config.yaml)
- [rto_database.json](file://rto_database.json)
- [src/app.py](file://src/app.py)
- [src/database.py](file://src/database.py)
- [src/tracker.py](file://src/tracker.py)
- [templates/index.html](file://templates/index.html)
</cite>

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
This document explains the NEXUS computer vision processing architecture designed to simulate a license plate recognition (LPR) pipeline across 20 Hyderabad metro stations. The system uses filename-based matching as a proxy for LPRNet inference, implements a sniper rule for efficient multi-station scanning, and integrates SQLite logging for detection records. It documents the evidence collection workflow, mock AI processing rationale, and the relationship between computer vision processing and the broader tracking system.

## Project Structure
The repository organizes the NEXUS system into a Flask web server, a tracker engine, and a lightweight database layer, plus a static dashboard and configuration.

```mermaid
graph TB
subgraph "NEXUS Root"
CFG["config.yaml"]
RTO["rto_database.json"]
LOGS["logs/nexus_logs.db"]
EVID["evidence/"]
STN["input_stations/"]
SRC["src/"]
TPL["templates/"]
end
SRC_APP["src/app.py"]
SRC_DB["src/database.py"]
SRC_TRK["src/tracker.py"]
TPL_IDX["templates/index.html"]
SRC_APP --> SRC_TRK
SRC_APP --> SRC_DB
SRC_TRK --> SRC_DB
SRC_DB --> LOGS
SRC_TRK --> EVID
SRC_APP --> TPL_IDX
CFG --> SRC_APP
CFG --> SRC_DB
CFG --> SRC_TRK
RTO --> SRC_APP
STN --> SRC_TRK
```

**Diagram sources**
- [src/app.py](file://src/app.py#L1-L250)
- [src/database.py](file://src/database.py#L1-L177)
- [src/tracker.py](file://src/tracker.py#L1-L106)
- [templates/index.html](file://templates/index.html#L1-L484)
- [config.yaml](file://config.yaml#L1-L21)
- [rto_database.json](file://rto_database.json#L1-L215)

**Section sources**
- [PROJECT.md](file://PROJECT.md#L68-L119)
- [src/app.py](file://src/app.py#L24-L202)
- [src/database.py](file://src/database.py#L23-L74)
- [src/tracker.py](file://src/tracker.py#L30-L106)
- [templates/index.html](file://templates/index.html#L1-L484)
- [config.yaml](file://config.yaml#L1-L21)
- [rto_database.json](file://rto_database.json#L1-L215)

## Core Components
- Flask + SocketIO server: Handles HTTP routes, WebSocket events, and real-time detection broadcasts.
- Tracker engine: Scans station folders, simulates LPRNet inference via filename matching, enforces sniper rule, and logs detections.
- SQLite logging: Stores detection records with indexes for performance.
- Frontend dashboard: Subscribes to SocketIO events and renders detection cards with evidence images.

Key implementation highlights:
- Filename-based matching simulates LPRNet inference by checking whether the target plate appears in the image filename.
- Sniper rule ensures at most one detection per station to reduce scanning overhead.
- SQLite schema includes indexes on timestamp and corrected plate for fast retrieval.
- Evidence images are timestamped and served via static routes.

**Section sources**
- [src/app.py](file://src/app.py#L128-L201)
- [src/tracker.py](file://src/tracker.py#L10-L28)
- [src/tracker.py](file://src/tracker.py#L30-L106)
- [src/database.py](file://src/database.py#L46-L74)
- [src/database.py](file://src/database.py#L77-L116)
- [templates/index.html](file://templates/index.html#L361-L422)

## Architecture Overview
The system follows a synchronous scanning loop per station with asynchronous real-time updates to the dashboard. The server exposes REST endpoints and SocketIO channels, while the tracker performs forensic scans and writes to SQLite.

```mermaid
sequenceDiagram
participant Browser as "Dashboard (index.html)"
participant Server as "Flask + SocketIO (app.py)"
participant Tracker as "scan_for_target (tracker.py)"
participant DB as "SQLite (database.py)"
participant FS as "Filesystem"
Browser->>Server : "start_tracking({target_plate})"
Server->>Server : "emit tracking_started"
Server->>Tracker : "scan_for_target(..., simulate_detection=True)"
Tracker->>FS : "Iterate input_stations/*"
loop Per station
Tracker->>Tracker : "run_lprnet_inference(image_path, target_plate)"
alt Match found
Tracker->>FS : "Copy to evidence/"
Tracker->>DB : "log_detection(...)"
Server-->>Browser : "new_detection {...}"
end
Tracker->>Tracker : "Break inner loop (sniper rule)"
Tracker->>Tracker : "Sleep 0.5s between stations"
end
Server-->>Browser : "tracking_complete {hits_found}"
```

**Diagram sources**
- [src/app.py](file://src/app.py#L163-L201)
- [src/tracker.py](file://src/tracker.py#L30-L106)
- [src/database.py](file://src/database.py#L77-L116)
- [templates/index.html](file://templates/index.html#L361-L377)

## Detailed Component Analysis

### Mock LPRNet Inference via Filename Matching
The mock inference function reads an image and determines a match by checking if the target plate substring is present in the filename. This avoids requiring an actual neural network while preserving the scanning logic.

```mermaid
flowchart TD
Start(["run_lprnet_inference(image_path, target_plate)"]) --> ReadImg["OpenCV read image"]
ReadImg --> ImgOk{"Image loaded?"}
ImgOk --> |No| ReturnFalse["Return False"]
ImgOk --> |Yes| Normalize["Normalize target and filename to lowercase"]
Normalize --> Check["Check if target in filename"]
Check --> |Match| ReturnTrue["Return True"]
Check --> |No match| ReturnFalse
```

**Diagram sources**
- [src/tracker.py](file://src/tracker.py#L10-L28)

**Section sources**
- [src/tracker.py](file://src/tracker.py#L10-L28)

### Sniper Rule Implementation for Multi-Station Scanning
The sniper rule limits each station to a single candidate per pass, dramatically reducing search time and memory pressure. After the first match within a station, the inner loop breaks and the outer loop proceeds to the next station.

```mermaid
flowchart TD
Enter(["scan_for_target"]) --> Init["Initialize dirs and config"]
Init --> ForStations["For each station folder"]
ForStations --> ForImages["For each image in station"]
ForImages --> Infer["run_lprnet_inference(...)"]
Infer --> Found{"Match?"}
Found --> |Yes| HandleHit["Timestamp, copy to evidence,<br/>log to DB, emit event, append to results"]
HandleHit --> Sniper["Break inner loop (sniper rule)"]
Found --> |No| NextImg["Next image"]
NextImg --> ForImages
Sniper --> Sleep["Sleep 0.5s between stations"]
Sleep --> ForStations
ForStations --> Done(["Return results"])
```

**Diagram sources**
- [src/tracker.py](file://src/tracker.py#L30-L106)

**Section sources**
- [src/tracker.py](file://src/tracker.py#L48-L106)

### Evidence Collection Workflow
Evidence images are timestamped and copied into the evidence directory. The server serves these images via a static route, and the dashboard renders them in detection cards.

```mermaid
sequenceDiagram
participant Tracker as "tracker.py"
participant FS as "Filesystem"
participant DB as "database.py"
participant Server as "app.py"
participant UI as "index.html"
Tracker->>FS : "Generate timestamped filename"
Tracker->>FS : "shutil.copy2(source, evidence/new_filename)"
Tracker->>DB : "log_detection(db_path, detected_plate, location, ...)"
Server-->>UI : "Emit new_detection {image_path : /evidence/...}"
UI->>Server : "GET /evidence/<filename>"
Server-->>UI : "Serve image"
```

**Diagram sources**
- [src/tracker.py](file://src/tracker.py#L59-L97)
- [src/database.py](file://src/database.py#L77-L116)
- [src/app.py](file://src/app.py#L51-L63)
- [templates/index.html](file://templates/index.html#L396-L402)

**Section sources**
- [src/tracker.py](file://src/tracker.py#L59-L97)
- [src/app.py](file://src/app.py#L51-L63)
- [templates/index.html](file://templates/index.html#L396-L402)

### SQLite Logging and Confidence Scoring
The SQLite schema stores detection records with optional corrected plate, confidence, and image path. Indexes on timestamp and corrected plate improve query performance. Confidence scores are set to a fixed high value in simulation mode.

```mermaid
erDiagram
DETECTIONS {
integer id PK
text timestamp
text detected_plate
text corrected_plate
text location
text image_path
real confidence
text created_at
}
```

**Diagram sources**
- [src/database.py](file://src/database.py#L46-L74)
- [src/database.py](file://src/database.py#L77-L116)

**Section sources**
- [src/database.py](file://src/database.py#L46-L74)
- [src/database.py](file://src/database.py#L77-L116)
- [src/database.py](file://src/database.py#L119-L170)

### Frontend Integration and Real-Time Updates
The dashboard connects via SocketIO, listens for tracking events, and renders detection cards. It expects an evidence path field and constructs image URLs accordingly.

```mermaid
sequenceDiagram
participant UI as "index.html"
participant Server as "app.py"
UI->>Server : "connect"
Server-->>UI : "connected"
UI->>Server : "start_tracking({target_plate})"
Server-->>UI : "tracking_started"
loop For each detection
Server-->>UI : "new_detection {timestamp, detected_plate, corrected_plate, location, confidence, image_path}"
UI->>UI : "Render card and lazy-load /evidence/<filename>"
end
Server-->>UI : "tracking_complete {hits_found}"
```

**Diagram sources**
- [templates/index.html](file://templates/index.html#L322-L377)
- [templates/index.html](file://templates/index.html#L361-L422)
- [src/app.py](file://src/app.py#L163-L201)

**Section sources**
- [templates/index.html](file://templates/index.html#L322-L377)
- [templates/index.html](file://templates/index.html#L361-L422)
- [src/app.py](file://src/app.py#L163-L201)

## Dependency Analysis
The system exhibits clear layering: the web layer depends on the tracker, which depends on the database module. Configuration is shared across modules.

```mermaid
graph LR
CFG["config.yaml"] --> APP["src/app.py"]
CFG --> DBMOD["src/database.py"]
CFG --> TRK["src/tracker.py"]
APP --> TRK
APP --> DBMOD
TRK --> DBMOD
RTO["rto_database.json"] -. optional downstream .-> APP
```

**Diagram sources**
- [config.yaml](file://config.yaml#L1-L21)
- [src/app.py](file://src/app.py#L20-L21)
- [src/database.py](file://src/database.py#L14-L21)
- [src/tracker.py](file://src/tracker.py#L4-L8)
- [rto_database.json](file://rto_database.json#L1-L215)

**Section sources**
- [src/app.py](file://src/app.py#L20-L21)
- [src/database.py](file://src/database.py#L14-L21)
- [src/tracker.py](file://src/tracker.py#L4-L8)
- [config.yaml](file://config.yaml#L1-L21)

## Performance Considerations
- Search algorithms and complexity:
  - Per-station iteration over images is O(S × I) where S is number of stations and I average images per station.
  - Filename-based matching is O(L) per image where L is filename length; negligible compared to I.
  - Sniper rule reduces effective I to ~1 per station, yielding near O(S) scanning time.
- Memory management:
  - Images are not loaded into memory beyond minimal validation; only filenames are processed.
  - Evidence copying occurs once per hit; manage disk space for large datasets.
- Real-time processing:
  - SocketIO emits detections immediately upon capture.
  - A 0.5s sleep between stations simulates processing time and prevents CPU spikes.
- Scalability for 20+ stations and thousands of frames:
  - Use sniper rule to cap hits per station.
  - Pre-scan and sort station folders to minimize filesystem overhead.
  - Consider batching database writes and using WAL mode for SQLite if throughput becomes a bottleneck.
  - Offload image serving to a CDN or reverse proxy if scaling beyond local network.
- Error handling:
  - Missing or unreadable images are skipped by the mock inference returning False.
  - Database errors are handled in the reset endpoint; extend similar guards around log_detection calls.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
- UI data field mismatch:
  - Symptom: Detection cards appear but evidence images do not load.
  - Cause: Tracker emits image_path; UI expects evidence_path.
  - Fix: Align field names in tracker.py emission and UI rendering.
  - Reference: [Bug #1](file://PROJECT.md#L267-L273)
- Infinite inner loop / duplicate hits:
  - Status: Sniper rule implemented to break after first match per station.
  - Reference: [Bug #2](file://PROJECT.md#L275-L278)
- Port collision:
  - Symptom: Port 5001 busy on restart.
  - Fix: Kill existing process before starting server.
  - Reference: [Bug #3](file://PROJECT.md#L279-L282)
- Reset endpoint failures:
  - Ensure database path resolution and permissions for evidence folder deletion.
  - Reference: [src/app.py reset handler](file://src/app.py#L85-L126)

**Section sources**
- [PROJECT.md](file://PROJECT.md#L267-L282)
- [src/app.py](file://src/app.py#L85-L126)

## Conclusion
NEXUS implements a pragmatic, offline-first computer vision pipeline for police surveillance. By replacing neural network inference with filename-based matching and enforcing a sniper rule, it achieves efficient multi-station scanning suitable for large datasets. SQLite logging and real-time SocketIO updates integrate seamlessly with a compact dashboard, enabling forensic tracking across 20+ metro stations with minimal infrastructure.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Practical Examples and Benchmarks
- Image preprocessing simulation:
  - Validate image readability and skip invalid files.
  - Timestamp and rename evidence files for forensic compliance.
  - References: [src/tracker.py](file://src/tracker.py#L15-L17), [src/tracker.py](file://src/tracker.py#L59-L65)
- Detection simulation logic:
  - Target plate substring search in filename.
  - Fixed confidence score in simulation mode.
  - References: [src/tracker.py](file://src/tracker.py#L19-L26), [src/tracker.py](file://src/tracker.py#L76-L79)
- Performance benchmarking:
  - Measure wall-clock time for S stations with sniper rule enabled.
  - Compare with naive O(S × I) scanning without sniper rule.
  - Monitor SQLite write latency and disk I/O under repeated resets.
  - References: [src/tracker.py](file://src/tracker.py#L102-L103), [src/database.py](file://src/database.py#L107-L116)

### Configuration Options
- Fuzzy matching threshold and RTO database path are configurable.
- SQLite database path and server host/port are configurable.
- References: [config.yaml](file://config.yaml#L4-L21)

**Section sources**
- [src/tracker.py](file://src/tracker.py#L15-L17)
- [src/tracker.py](file://src/tracker.py#L59-L65)
- [src/tracker.py](file://src/tracker.py#L76-L79)
- [src/tracker.py](file://src/tracker.py#L102-L103)
- [src/database.py](file://src/database.py#L107-L116)
- [config.yaml](file://config.yaml#L4-L21)