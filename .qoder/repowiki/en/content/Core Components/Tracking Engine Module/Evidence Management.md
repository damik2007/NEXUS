# Evidence Management

<cite>
**Referenced Files in This Document**
- [PROJECT.md](file://PROJECT.md)
- [config.yaml](file://config.yaml)
- [src/app.py](file://src/app.py)
- [src/tracker.py](file://src/tracker.py)
- [src/database.py](file://src/database.py)
- [templates/index.html](file://templates/index.html)
- [evidence/](file://evidence/)
- [input_stations/](file://input_stations/)
- [logs/nexus_logs.db](file://logs/nexus_logs.db)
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

## Introduction
This document explains the evidence management system for the NEXUS autonomous spatial tracking network. It covers the complete workflow from detection to secure storage, including timestamped filename generation, file copying mechanisms, database logging, web path generation, and the relationship between evidence files and detection records. It also addresses file naming conflicts, storage optimization, and chain of custody considerations.

## Project Structure
Evidence management spans several directories and modules:
- Evidence storage: the evidence/ directory receives confirmed hit images
- Input media: input_stations/ contains station imagery used for detection
- Database: logs/nexus_logs.db stores detection metadata and links to evidence
- Web serving: Flask routes serve evidence and station images for the dashboard
- Frontend: templates/index.html displays detection cards with evidence images

```mermaid
graph TB
subgraph "Evidence Management"
EVIDENCE["evidence/"]
STATIONS["input_stations/"]
DB["logs/nexus_logs.db"]
APP["src/app.py"]
TRACKER["src/tracker.py"]
DATABASE["src/database.py"]
FRONTEND["templates/index.html"]
end
STATIONS --> TRACKER
TRACKER --> EVIDENCE
TRACKER --> DATABASE
DATABASE --> DB
APP --> EVIDENCE
APP --> STATIONS
FRONTEND --> APP
```

**Diagram sources**
- [src/tracker.py](file://src/tracker.py#L30-L106)
- [src/database.py](file://src/database.py#L23-L74)
- [src/app.py](file://src/app.py#L51-L63)
- [templates/index.html](file://templates/index.html#L390-L422)

**Section sources**
- [PROJECT.md](file://PROJECT.md#L68-L119)
- [config.yaml](file://config.yaml#L11-L12)

## Core Components
Evidence management comprises three primary components:
- Evidence collection and storage: timestamped filenames, copying to evidence/, and web path generation
- Database logging: insertion of detection metadata including the evidence path
- Web serving and display: routes to serve evidence and station images, and frontend rendering

Key responsibilities:
- Timestamped filename generation: combines a timestamp, target plate, station name, and original filename
- File copying: uses safe copy semantics to preserve metadata
- Web path generation: produces relative URLs for frontend consumption
- Database linkage: stores the evidence path alongside detection metadata
- Frontend integration: renders detection cards with evidence images

**Section sources**
- [src/tracker.py](file://src/tracker.py#L59-L68)
- [src/tracker.py](file://src/tracker.py#L82-L91)
- [src/database.py](file://src/database.py#L77-L116)
- [src/app.py](file://src/app.py#L51-L63)
- [templates/index.html](file://templates/index.html#L390-L422)

## Architecture Overview
The evidence lifecycle follows a deterministic flow:
1. Detection scanning identifies a matching image within station folders
2. A timestamped filename is generated and the image copied to evidence/
3. A web-accessible path is constructed for the evidence file
4. The detection is logged to SQLite with the evidence path
5. A real-time event is emitted to the dashboard
6. The frontend serves and displays the evidence image

```mermaid
sequenceDiagram
participant Client as "Dashboard Client"
participant App as "src/app.py"
participant Tracker as "src/tracker.py"
participant FS as "Filesystem"
participant DB as "src/database.py"
participant SQLite as "logs/nexus_logs.db"
participant FE as "templates/index.html"
Client->>App : "start_tracking({target_plate})"
App->>Tracker : "scan_for_target(target_plate)"
Tracker->>FS : "scan input_stations/"
Tracker->>Tracker : "match detection"
Tracker->>FS : "copy to evidence/ (timestamped filename)"
Tracker->>DB : "log_detection(image_path=web_evidence_path)"
DB->>SQLite : "INSERT detection record"
Tracker->>App : "emit new_detection"
App-->>Client : "new_detection event"
Client->>FE : "render detection card"
FE->>App : "GET /evidence/<filename>"
App-->>FE : "serve evidence image"
```

**Diagram sources**
- [src/app.py](file://src/app.py#L163-L200)
- [src/tracker.py](file://src/tracker.py#L30-L106)
- [src/database.py](file://src/database.py#L77-L116)
- [templates/index.html](file://templates/index.html#L390-L422)

## Detailed Component Analysis

### Evidence Collection Workflow
Evidence collection occurs during the forensic scan:
- Scanning: iterate through station folders and images
- Matching: detect a match based on the target plate string in the filename
- Filename generation: create a timestamped filename using the convention:
  - Timestamp (YYYYMMDD_HHMMSS)
  - Target plate
  - Station name
  - Original image name
- Copying: copy the matched image to evidence/ using safe copy semantics
- Web path: construct a relative URL for web access
- Logging: insert a detection record with the evidence path into SQLite
- Real-time broadcast: emit a new_detection event containing the evidence path

```mermaid
flowchart TD
Start(["Start Forensic Scan"]) --> IterateStations["Iterate Stations"]
IterateStations --> IterateImages["Iterate Images in Station"]
IterateImages --> Match{"Match Target Plate?"}
Match --> |No| NextImage["Next Image"]
NextImage --> IterateImages
Match --> |Yes| GenName["Generate Timestamped Filename"]
GenName --> Copy["Copy to evidence/"]
Copy --> WebPath["Build Web Path (/evidence/<filename>)"]
WebPath --> LogDB["Log Detection to SQLite"]
LogDB --> Emit["Emit new_detection"]
Emit --> End(["Complete"])
```

**Diagram sources**
- [src/tracker.py](file://src/tracker.py#L59-L91)

**Section sources**
- [src/tracker.py](file://src/tracker.py#L59-L68)
- [src/tracker.py](file://src/tracker.py#L82-L91)

### Filename Formatting Convention
The evidence filename follows a strict convention:
- Prefix: timestamp in YYYYMMDD_HHMMSS format
- Middle: target plate
- Station: station folder name
- Suffix: original image name

This ensures uniqueness across runs and stations while preserving human readability and traceability.

Examples of generated filenames:
- 20250615_143022_HR30K2344_01_Miyapur_CAR1_FRAME_00.jpg
- 20250615_143105_HR30K2344_04_Kukatpally_CAR2_FRAME_03.jpg

These filenames embed:
- Temporal ordering for chronological sorting
- Plate identification for quick filtering
- Station provenance for geographic context
- Original file identity for auditability

**Section sources**
- [src/tracker.py](file://src/tracker.py#L60-L61)

### File Copying Mechanisms
The evidence copying mechanism:
- Uses a safe copy operation that preserves metadata (timestamps, permissions)
- Creates the evidence directory if it does not exist
- Restricts to supported image extensions (.jpg, .jpeg, .png)
- Produces a web-accessible path by combining a relative prefix with the new filename

Security and reliability:
- Atomic copy reduces risk of partial writes
- Directory creation with parent support prevents runtime errors
- Extension filtering avoids non-image artifacts

**Section sources**
- [src/tracker.py](file://src/tracker.py#L38)
- [src/tracker.py](file://src/tracker.py#L52-L65)

### Secure Storage Practices
Secure storage considerations:
- Relative web paths: evidence paths are relative to the server root, enabling deployment flexibility and avoiding absolute path exposure
- Controlled serving: Flask routes serve evidence and station images from dedicated directories
- Reset capability: a reset endpoint clears detection logs and removes evidence files, supporting controlled cleanup
- Index-based database: indexes on timestamp and plate improve query performance and reduce exposure windows

Chain of custody:
- Timestamped filenames provide temporal ordering
- Database records link detections to evidence paths
- Frontend rendering uses relative paths, minimizing external dependencies
- Reset flow supports controlled evidence lifecycle management

**Section sources**
- [src/app.py](file://src/app.py#L51-L63)
- [src/app.py](file://src/app.py#L85-L126)
- [src/database.py](file://src/database.py#L60-L68)

### Evidence Directory Structure and Path Management
Directory layout:
- evidence/: stores confirmed hit images with timestamped filenames
- input_stations/: contains station imagery scanned during detection
- logs/nexus_logs.db: SQLite database storing detection metadata and evidence paths

Web path management:
- Evidence images served via /evidence/<filename>
- Station images served via /stations/<filename>
- Frontend constructs image URLs using the evidence path extracted from the filename portion

Frontend integration:
- Detection cards render evidence images when an evidence path is present
- The UI extracts the filename from the evidence path and requests it from /evidence/

**Section sources**
- [src/app.py](file://src/app.py#L51-L63)
- [templates/index.html](file://templates/index.html#L396-L402)

### Integration with Database Logging System
Database integration:
- The evidence path is stored alongside detection metadata
- Columns include timestamp, detected_plate, corrected_plate, location, image_path, and confidence
- Indexes on timestamp and corrected_plate optimize frequent queries
- Retrieval functions support recent detections and plate-specific searches

Relationship to detection records:
- Each detection record references its evidence file via image_path
- The frontend uses this path to display the corresponding image

**Section sources**
- [src/database.py](file://src/database.py#L47-L58)
- [src/database.py](file://src/database.py#L77-L116)
- [src/database.py](file://src/database.py#L119-L170)

### Web Path Generation for Frontend Display
Web path generation:
- Backend constructs a relative path prefixed with "/evidence/" plus the timestamped filename
- Frontend extracts the filename from the evidence path and requests it from /evidence/<filename>
- The Flask route serves the file directly from the evidence directory

Frontend rendering:
- Detection cards conditionally render an image element when evidence_path is present
- Lazy loading improves performance for multiple images

**Section sources**
- [src/tracker.py](file://src/tracker.py#L67-L68)
- [templates/index.html](file://templates/index.html#L396-L402)
- [src/app.py](file://src/app.py#L51-L56)

### Concrete Example: Complete Evidence Capture Process
End-to-end example for a target plate:
- Input: target plate "HR30K2344"
- Station: "01_Miyapur"
- Original image: "CAR1_FRAME_00.jpg"
- Steps:
  1. Scanner detects a match in the station folder
  2. Generates timestamped filename: "20250615_143022_HR30K2344_01_Miyapur_CAR1_FRAME_00.jpg"
  3. Copies the image to evidence/
  4. Constructs web path: "/evidence/20250615_143022_HR30K2344_01_Miyapur_CAR1_FRAME_00.jpg"
  5. Logs detection to SQLite with the web path
  6. Emits new_detection event
  7. Frontend renders the detection card with the evidence image

**Section sources**
- [src/tracker.py](file://src/tracker.py#L59-L91)
- [src/database.py](file://src/database.py#L82-L91)
- [templates/index.html](file://templates/index.html#L396-L402)

### File Naming Conflicts and Storage Optimization
Naming conflicts:
- The timestamp prefix guarantees uniqueness across runs
- The combination of timestamp, plate, station, and original filename minimizes collisions
- If collisions occur, the filesystem will overwrite silently; however, the timestamped prefix makes this extremely unlikely

Storage optimization:
- Only supported image extensions are processed
- Evidence files are copied once per detection
- Reset endpoint removes evidence files to reclaim space
- Indexes in SQLite optimize retrieval performance

Chain of custody:
- Timestamped filenames provide a clear chronological order
- Database records maintain provenance and metadata
- Relative paths prevent accidental exposure of internal filesystem structure

**Section sources**
- [src/tracker.py](file://src/tracker.py#L60-L61)
- [src/tracker.py](file://src/tracker.py#L52-L65)
- [src/app.py](file://src/app.py#L85-L126)
- [src/database.py](file://src/database.py#L60-L68)

## Dependency Analysis
Evidence management depends on:
- Configuration: server host/port, database path, and fuzzy threshold
- Filesystem: evidence/ and input_stations/ directories
- Database: SQLite schema and indexes
- Web framework: Flask routes and SocketIO events
- Frontend: detection card rendering and image URL construction

```mermaid
graph TB
Config["config.yaml"]
Tracker["src/tracker.py"]
Database["src/database.py"]
App["src/app.py"]
Evidence["evidence/"]
Stations["input_stations/"]
SQLite["logs/nexus_logs.db"]
Frontend["templates/index.html"]
Config --> App
Config --> Database
App --> Evidence
App --> Stations
Tracker --> Evidence
Tracker --> Database
Database --> SQLite
Frontend --> App
```

**Diagram sources**
- [config.yaml](file://config.yaml#L11-L16)
- [src/app.py](file://src/app.py#L51-L63)
- [src/tracker.py](file://src/tracker.py#L30-L41)
- [src/database.py](file://src/database.py#L23-L41)
- [templates/index.html](file://templates/index.html#L390-L422)

**Section sources**
- [config.yaml](file://config.yaml#L11-L16)
- [src/app.py](file://src/app.py#L51-L63)
- [src/tracker.py](file://src/tracker.py#L30-L41)
- [src/database.py](file://src/database.py#L23-L41)

## Performance Considerations
- File I/O: Safe copy operations preserve metadata but add I/O overhead; consider asynchronous processing for high-volume scenarios
- Database queries: indexes on timestamp and plate improve retrieval speed
- Frontend rendering: lazy loading of images reduces initial payload
- Reset operations: batch deletion of evidence files clears storage efficiently

## Troubleshooting Guide
Common issues and resolutions:
- Evidence images not displaying in the dashboard:
  - Root cause: UI expects "evidence_path" but receives "image_path"
  - Fix: adjust the emitted field name to match the frontend expectation
- Port conflicts:
  - Symptom: server fails to bind to the configured port
  - Fix: terminate existing processes occupying the port before restarting
- Database initialization:
  - Symptom: missing table or schema errors
  - Fix: ensure database initialization runs before first write

**Section sources**
- [PROJECT.md](file://PROJECT.md#L267-L273)
- [PROJECT.md](file://PROJECT.md#L279-L282)
- [src/database.py](file://src/database.py#L23-L74)

## Conclusion
The NEXUS evidence management system integrates detection, secure storage, and web delivery with robust database logging. Timestamped filenames, safe copying, and relative web paths ensure traceability and portability. The SQLite schema and indexes support efficient querying, while the reset capability enables controlled lifecycle management. Together, these components form a reliable foundation for evidence handling in the autonomous spatial tracking network.