# System Architecture

<cite>
**Referenced Files in This Document**
- [src/app.py](file://src/app.py)
- [src/database.py](file://src/database.py)
- [src/tracker.py](file://src/tracker.py)
- [templates/index.html](file://templates/index.html)
- [config.yaml](file://config.yaml)
- [PROJECT.md](file://PROJECT.md)
- [server.log](file://server.log)
- [rto_database.json](file://rto_database.json)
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
This document describes the NEXUS system architecture for a police surveillance use case. The system combines a Flask web server, SocketIO real-time communication, SQLite database, and computer vision processing to track a target vehicle across 20 Hyderabad metro stations. It emphasizes offline processing, event-driven updates, and a centralized dashboard for monitoring detections in near-real time.

Key goals:
- Offline AI processing with no cloud dependencies
- Event-driven real-time updates via SocketIO
- Centralized SQLite logging for forensic auditability
- Scalable station scanning with simulated detection logic
- Secure remote access via Ngrok tunneling

## Project Structure
The repository organizes code and assets into clear layers:
- src/: Application modules (Flask app, database layer, tracker)
- templates/: Frontend dashboard built with HTML/CSS/JS and SocketIO client
- input_stations/: Source images for each station (simulated CCTV frames)
- evidence/: Persisted evidence images upon confirmed detections
- logs/: SQLite database for detection logs
- config.yaml: Centralized configuration for server, database, and fuzzy matching thresholds
- rto_database.json: Mock RTO database for vehicle owner and registration metadata
- PROJECT.md: Architectural rationale, technology choices, and phase status

```mermaid
graph TB
subgraph "Application"
A["src/app.py<br/>Flask + SocketIO server"]
B["src/database.py<br/>SQLite schema + helpers"]
C["src/tracker.py<br/>Station scanning + detection"]
end
subgraph "Frontend"
D["templates/index.html<br/>Dashboard + SocketIO client"]
end
subgraph "Data"
E["input_stations/<station>/<frame>.jpg<br/>Simulated CCTV frames"]
F["evidence/<timestamp>_<plate>_<station>_<frame>.jpg<br/>Persisted hits"]
G["logs/nexus_logs.db<br/>SQLite detections table"]
H["rto_database.json<br/>Owner/vehicle metadata"]
end
A --> B
A --> C
C --> B
C --> F
A --> D
A --> E
A --> G
A --> H
```

**Diagram sources**
- [src/app.py](file://src/app.py#L24-L202)
- [src/database.py](file://src/database.py#L23-L74)
- [src/tracker.py](file://src/tracker.py#L30-L105)
- [templates/index.html](file://templates/index.html#L322-L481)
- [config.yaml](file://config.yaml#L1-L21)

**Section sources**
- [src/app.py](file://src/app.py#L1-L250)
- [src/database.py](file://src/database.py#L1-L177)
- [src/tracker.py](file://src/tracker.py#L1-L106)
- [templates/index.html](file://templates/index.html#L1-L484)
- [config.yaml](file://config.yaml#L1-L21)
- [PROJECT.md](file://PROJECT.md#L68-L94)

## Core Components
- Flask application factory: Creates and configures the Flask app with SocketIO and CORS, defines routes for the dashboard, status, and reset, and registers SocketIO event handlers.
- Database module: Initializes SQLite schema, indexes, and provides helpers to log detections, fetch recent detections, and query by plate.
- Tracker module: Scans station folders, simulates AI inference against filenames, applies “sniper rule” to limit one hit per station, persists evidence, logs to SQLite, and emits real-time events.
- Frontend dashboard: Renders the control panel, detection feed, and WebSocket status; listens for SocketIO events and displays detection cards with evidence images.
- Configuration: Centralized YAML configuration for fuzzy matching threshold, database path, server host/port, and device identifiers.
- RTO database: JSON dataset containing vehicle metadata for demonstration and potential integration with downstream analytics.

**Section sources**
- [src/app.py](file://src/app.py#L24-L202)
- [src/database.py](file://src/database.py#L23-L171)
- [src/tracker.py](file://src/tracker.py#L30-L105)
- [templates/index.html](file://templates/index.html#L322-L481)
- [config.yaml](file://config.yaml#L4-L21)
- [rto_database.json](file://rto_database.json#L1-L215)

## Architecture Overview
NEXUS follows a cohesive, single-server architecture:
- Flask + SocketIO server exposes HTTP routes and real-time events
- SQLite stores detection logs with indexes for efficient queries
- Computer vision pipeline (simulated) scans station images and emits events
- Frontend dashboard consumes events and renders a live detection feed

```mermaid
graph TB
Client["Browser Client<br/>SocketIO + HTTP"] --> Server["Flask + SocketIO<br/>src/app.py"]
Server --> DB["SQLite<br/>src/database.py"]
Server --> Tracker["Station Scanner<br/>src/tracker.py"]
Tracker --> DB
Tracker --> Evidence["Evidence Images<br/>/evidence"]
Server --> Templates["Dashboard Template<br/>templates/index.html"]
Server --> Stations["Station Media<br/>/stations"]
Config["Config YAML<br/>config.yaml"] --> Server
RTO["RTO JSON<br/>rto_database.json"] --> Server
```

**Diagram sources**
- [src/app.py](file://src/app.py#L24-L202)
- [src/database.py](file://src/database.py#L23-L74)
- [src/tracker.py](file://src/tracker.py#L30-L105)
- [templates/index.html](file://templates/index.html#L322-L481)
- [config.yaml](file://config.yaml#L1-L21)
- [rto_database.json](file://rto_database.json#L1-L215)

## Detailed Component Analysis

### Flask Application Factory and SocketIO Integration
The application factory pattern centralizes server creation and configuration:
- Creates Flask app with template folder at project root
- Loads configuration from YAML and sets SECRET_KEY and DEBUG
- Enables CORS and initializes SocketIO with threading async mode
- Registers routes for dashboard, status, and reset
- Implements SocketIO event handlers for connect/disconnect/ping and detection broadcasting
- Starts a background thread to run forensic tracking scans without blocking

```mermaid
sequenceDiagram
participant Browser as "Browser"
participant Flask as "Flask App"
participant SocketIO as "SocketIO"
participant Tracker as "Tracker"
participant DB as "SQLite"
Browser->>Flask : GET /
Flask-->>Browser : index.html
Browser->>SocketIO : connect
SocketIO-->>Browser : connected
Browser->>SocketIO : start_tracking({target_plate})
SocketIO->>Tracker : scan_for_target(target_plate)
Tracker->>DB : log_detection(...)
Tracker-->>SocketIO : emit new_detection(...)
SocketIO-->>Browser : new_detection(card)
```

**Diagram sources**
- [src/app.py](file://src/app.py#L66-L202)
- [src/tracker.py](file://src/tracker.py#L30-L105)
- [src/database.py](file://src/database.py#L77-L116)

**Section sources**
- [src/app.py](file://src/app.py#L24-L202)

### Database Abstraction and Repository Pattern
The database module encapsulates SQLite operations and provides a repository-like interface:
- Initializes schema with detections table and indexes on timestamp and corrected_plate
- Provides log_detection to persist detection events
- Offers get_recent_detections and get_detections_by_plate for querying
- Uses load_config to resolve database path from YAML

```mermaid
flowchart TD
Start(["Call log_detection"]) --> Connect["Connect to SQLite"]
Connect --> Insert["INSERT INTO detections"]
Insert --> Commit["Commit transaction"]
Commit --> Close["Close connection"]
Close --> End(["Return record ID"])
```

**Diagram sources**
- [src/database.py](file://src/database.py#L77-L116)

**Section sources**
- [src/database.py](file://src/database.py#L23-L171)
- [config.yaml](file://config.yaml#L11-L12)

### Computer Vision Processing and Forensic Tracking
The tracker module orchestrates station scanning and simulated detection:
- Iterates over input_stations directories and image files
- Simulates LPRNet inference by checking if target plate appears in filename
- Applies “sniper rule”: stops scanning within a station after first match
- Copies matched frame to evidence with timestamped filename
- Emits new_detection events and logs to SQLite
- Sleeps between stations to simulate processing time

```mermaid
flowchart TD
Entry(["scan_for_target(target_plate)"]) --> Init["Resolve paths + config"]
Init --> IterateStations["Iterate station folders"]
IterateStations --> IterateImages["Iterate images in folder"]
IterateImages --> Infer["Simulate LPRNet match"]
Infer --> |Match| Copy["Copy to evidence/<timestamp>"]
Copy --> Log["log_detection(...)"]
Log --> Emit["emit new_detection(...)"]
Emit --> Sniper{"First match?"}
Sniper --> |Yes| BreakInner["Break inner loop"]
Sniper --> |No| NextImage["Next image"]
BreakInner --> NextStation["Next station"]
NextImage --> IterateImages
NextStation --> IterateStations
IterateStations --> Done(["Return detections"])
```

**Diagram sources**
- [src/tracker.py](file://src/tracker.py#L30-L105)
- [src/database.py](file://src/database.py#L77-L116)

**Section sources**
- [src/tracker.py](file://src/tracker.py#L10-L105)

### Frontend Dashboard and Real-Time Updates
The dashboard implements a real-time detection feed:
- Connects to SocketIO server and displays WebSocket status
- Emits start_tracking on user input
- Receives new_detection events and appends detection cards
- Supports demo reset via HTTP POST to /api/reset
- Renders evidence images served from /evidence

```mermaid
sequenceDiagram
participant UI as "Dashboard UI"
participant WS as "SocketIO Client"
participant Server as "Flask Server"
UI->>WS : connect
WS-->>UI : connect
UI->>Server : start_tracking({target_plate})
Server-->>WS : tracking_started
Server-->>WS : new_detection({card})
WS->>UI : render detection card
UI->>Server : /api/reset (POST)
Server-->>UI : reset response
```

**Diagram sources**
- [templates/index.html](file://templates/index.html#L322-L481)
- [src/app.py](file://src/app.py#L163-L201)

**Section sources**
- [templates/index.html](file://templates/index.html#L322-L481)
- [src/app.py](file://src/app.py#L85-L127)

### Configuration and Environment
Centralized configuration controls:
- fuzzy_match_threshold for fuzzy matching logic
- rto_database_path for vehicle metadata
- sqlite_db_path for detection logs
- server_host and server_port for service exposure
- Additional device_id and log_level for operational context

**Section sources**
- [config.yaml](file://config.yaml#L4-L21)
- [PROJECT.md](file://PROJECT.md#L168-L183)

## Dependency Analysis
High-level dependencies:
- src/app.py depends on src/database.py and src/tracker.py
- src/tracker.py depends on src/database.py and OpenCV (cv2)
- templates/index.html depends on SocketIO client and emits SocketIO events
- All modules depend on config.yaml for runtime configuration

```mermaid
graph LR
App["src/app.py"] --> DB["src/database.py"]
App --> Tracker["src/tracker.py"]
Tracker --> DB
UI["templates/index.html"] --> App
App --> Cfg["config.yaml"]
Tracker --> Cfg
App --> RTO["rto_database.json"]
```

**Diagram sources**
- [src/app.py](file://src/app.py#L20-L21)
- [src/tracker.py](file://src/tracker.py#L8)
- [templates/index.html](file://templates/index.html#L7)
- [config.yaml](file://config.yaml#L1-L21)
- [rto_database.json](file://rto_database.json#L1-L215)

**Section sources**
- [src/app.py](file://src/app.py#L20-L21)
- [src/tracker.py](file://src/tracker.py#L8)
- [templates/index.html](file://templates/index.html#L7)

## Performance Considerations
- Indexes on timestamp and corrected_plate optimize frequent queries for recent detections and plate lookups.
- Background thread for tracking prevents blocking the main server loop.
- Sniper rule limits station scanning to one hit per station, reducing redundant processing.
- SQLite’s lightweight nature suits local, offline deployments without external dependencies.
- Frontend caps the number of displayed detection cards to maintain responsiveness.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Port conflict: Address “Port 5001 is in use” by stopping the conflicting process or changing server_port in config.yaml.
- CORS and remote access: Ensure server_host is set to 0.0.0.0 and CORS is enabled for all origins.
- Demo reset: Use /api/reset to clear detections and evidence for clean re-runs.
- WebSocket connectivity: Verify SocketIO client connects and receives tracking events.

**Section sources**
- [server.log](file://server.log#L25-L26)
- [src/app.py](file://src/app.py#L36-L49)
- [src/app.py](file://src/app.py#L85-L127)
- [templates/index.html](file://templates/index.html#L322-L340)

## Conclusion
NEXUS demonstrates a pragmatic, offline-first architecture for police surveillance tracking. By combining Flask, SocketIO, SQLite, and a simulated computer vision pipeline, it delivers a responsive, auditable system suitable for demonstration and future expansion. The application factory, repository-like database abstraction, and event-driven updates form a cohesive foundation for further development, including real-time video integration, advanced analytics, and secure remote access.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Technology Stack Integration Points
- Flask: HTTP routing, static file serving, and template rendering
- Flask-SocketIO: Real-time event broadcasting and client connections
- SQLite: Local, embedded storage with indexing for performance
- OpenCV (cv2): Image reading/validation in simulation; prepared for LPRNet integration
- Leaflet.js: Interactive map rendering (planned integration)
- Ngrok: Secure tunneling for remote access (planned integration)
- Llama 3.2 via Ollama: Local AI for natural language queries over detection logs (planned integration)

**Section sources**
- [PROJECT.md](file://PROJECT.md#L32-L46)
- [PROJECT.md](file://PROJECT.md#L133-L143)

### Infrastructure Requirements
- Python 3.12+ with virtual environment
- Flask, Flask-SocketIO, Flask-CORS, PyYAML, NumPy, OpenCV (cv2)
- SQLite (built-in)
- Optional: Ngrok for remote access, Ollama for local AI chat over logs
- Local disk space for logs, evidence, and station images

**Section sources**
- [PROJECT.md](file://PROJECT.md#L32-L46)
- [server.log](file://server.log#L1-L2)

### Security, Monitoring, and Disaster Recovery
- Security: Offline processing with no cloud dependencies; CORS configured for controlled access; secret key configurable via environment variable.
- Monitoring: Real-time detection feed via SocketIO; status bar and WebSocket indicators; reset endpoint for clean state.
- Disaster Recovery: SQLite database backups can be performed by copying the database file; evidence images can be re-scanned to regenerate logs.

**Section sources**
- [src/app.py](file://src/app.py#L36-L37)
- [src/app.py](file://src/app.py#L128-L161)
- [src/database.py](file://src/database.py#L23-L74)