# Backend Services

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
This document explains the backend services architecture of NEXUS, focusing on the Flask application factory pattern, SocketIO real-time communication, and HTTP endpoint design. It documents the application lifecycle from initialization through configuration loading to server startup, and details the event-driven architecture for real-time detection broadcasting. It also covers REST API endpoints for status checks and demo reset, static file serving for evidence and station media, CORS configuration, security considerations with SECRET_KEY, and debugging capabilities. Practical examples illustrate WebSocket event handling, threading patterns for non-blocking operations, and error handling strategies. Finally, it addresses performance considerations for concurrent client connections and memory management for long-running tracking sessions.

## Project Structure
The backend is organized around a small set of focused modules:
- Application factory and server orchestration
- Database initialization and operations
- Forensic tracking engine
- Frontend dashboard template
- Configuration and supporting assets

```mermaid
graph TB
A["src/app.py<br/>Flask app factory + SocketIO + HTTP routes"] --> B["src/database.py<br/>SQLite init + logging + queries"]
A --> C["src/tracker.py<br/>Simulation-based tracking + SocketIO emits"]
A --> D["templates/index.html<br/>Dashboard UI + SocketIO client handlers"]
A --> E["config.yaml<br/>Server + DB + fuzzy threshold"]
A --> F["rto_database.json<br/>Mock RTO data"]
A --> G["logs/nexus_logs.db<br/>SQLite detection log"]
A --> H["evidence/<files><br/>Confirmed hits"]
A --> I["input_stations/<folders>/<files><br/>Station media"]
```

**Diagram sources**
- [src/app.py](file://src/app.py#L24-L202)
- [src/database.py](file://src/database.py#L23-L74)
- [src/tracker.py](file://src/tracker.py#L30-L105)
- [templates/index.html](file://templates/index.html#L390-L484)
- [config.yaml](file://config.yaml#L1-L21)

**Section sources**
- [src/app.py](file://src/app.py#L1-L250)
- [src/database.py](file://src/database.py#L1-L177)
- [src/tracker.py](file://src/tracker.py#L1-L106)
- [templates/index.html](file://templates/index.html#L1-L484)
- [config.yaml](file://config.yaml#L1-L21)
- [PROJECT.md](file://PROJECT.md#L68-L119)

## Core Components
- Flask application factory: encapsulates app creation, configuration loading, CORS, SocketIO instantiation, and route registration.
- SocketIO event handlers: manage connection lifecycle, ping/pong, detection broadcasts, and background tracking initiation.
- Database module: initializes SQLite, defines schema, and exposes logging and retrieval helpers.
- Tracker module: simulates license plate detection across station media and emits real-time events.
- Frontend template: renders the dashboard, subscribes to SocketIO events, and triggers tracking actions.

Key responsibilities:
- src/app.py: application lifecycle, HTTP endpoints, SocketIO wiring, CORS, and server startup.
- src/database.py: database initialization, schema creation, and CRUD-like helpers.
- src/tracker.py: scanning logic, evidence copying, database logging, and real-time emits.
- templates/index.html: UI rendering, event subscriptions, and user interactions.

**Section sources**
- [src/app.py](file://src/app.py#L24-L202)
- [src/database.py](file://src/database.py#L23-L171)
- [src/tracker.py](file://src/tracker.py#L10-L105)
- [templates/index.html](file://templates/index.html#L390-L484)

## Architecture Overview
The backend follows a cohesive, single-process architecture:
- Initialization: database is created, configuration is loaded, and the app factory constructs the Flask app and SocketIO instance.
- Runtime: HTTP routes serve the dashboard and static assets; SocketIO manages persistent connections and real-time events.
- Data persistence: SQLite stores detection logs with indexing for performance.
- Forensics: a background thread runs the tracking scan without blocking the main server.

```mermaid
graph TB
subgraph "HTTP Layer"
R1["GET /"] --> TPL["templates/index.html"]
R2["GET /api/status"] --> APP["src/app.py"]
R3["POST /api/reset"] --> APP
R4["GET /evidence/<filename>"] --> APP
R5["GET /stations/<filename>"] --> APP
end
subgraph "Realtime Layer"
WS["SocketIO Events"] --> APP
APP --> |emits| WS
APP --> |background thread| TRK["src/tracker.py"]
end
subgraph "Persistence"
DB["SQLite: detections table"] <- --> DBMOD["src/database.py"]
TRK --> DBMOD
APP --> DBMOD
end
CFG["config.yaml"] --> APP
CFG --> DBMOD
RTO["rto_database.json"] --> TRK
```

**Diagram sources**
- [src/app.py](file://src/app.py#L51-L202)
- [src/database.py](file://src/database.py#L23-L116)
- [src/tracker.py](file://src/tracker.py#L30-L105)
- [templates/index.html](file://templates/index.html#L390-L484)
- [config.yaml](file://config.yaml#L1-L21)
- [rto_database.json](file://rto_database.json#L1-L215)

## Detailed Component Analysis

### Flask Application Factory Pattern
The application factory centralizes app construction and configuration:
- Template folder resolution at project root.
- Configuration loading via YAML.
- Security and debugging controlled by environment variables.
- CORS enabled for cross-device access.
- SocketIO configured with threading mode and verbose logging in debug mode.
- Static routes for evidence and station media served directly from filesystem.
- Main dashboard route renders the frontend template.
- REST endpoints for status and demo reset.
- SocketIO event handlers for connection, ping/pong, detection broadcast, and tracking initiation.

```mermaid
flowchart TD
Start(["create_app()"]) --> InitApp["Initialize Flask app"]
InitApp --> LoadCfg["Load YAML config"]
LoadCfg --> SetSecret["Set SECRET_KEY from env"]
SetSecret --> SetDebug["Set DEBUG from env"]
SetDebug --> EnableCORS["Enable CORS for all origins"]
EnableCORS --> InitSocketIO["Create SocketIO with threading"]
InitSocketIO --> RegisterRoutes["Register HTTP routes"]
RegisterRoutes --> RegisterEvents["Register SocketIO event handlers"]
RegisterEvents --> ReturnApp["Return (app, socketio)"]
```

**Diagram sources**
- [src/app.py](file://src/app.py#L24-L49)
- [src/app.py](file://src/app.py#L51-L202)

**Section sources**
- [src/app.py](file://src/app.py#L24-L202)
- [config.yaml](file://config.yaml#L14-L16)

### SocketIO Real-Time Communication Setup
SocketIO is configured with:
- Threading async mode for simplicity and compatibility.
- Logger toggled by debug setting.
- CORS allowed for all origins to support cross-device access.
- Event handlers:
  - connect/disconnect: lifecycle notifications.
  - ping/pong: latency testing.
  - detection_event: receives detection payloads and broadcasts new_detection to clients.
  - start_tracking: validates target plate, emits tracking_started, and launches a background thread to run the tracker.

```mermaid
sequenceDiagram
participant Client as "Browser Client"
participant Server as "src/app.py"
participant Thread as "Background Thread"
participant Tracker as "src/tracker.py"
participant DB as "src/database.py"
Client->>Server : "connect"
Server-->>Client : "connected"
Client->>Server : "start_tracking({target_plate})"
Server-->>Client : "tracking_started({target_plate})"
Server->>Thread : "spawn run_scan()"
Thread->>Tracker : "scan_for_target(..., socketio)"
Tracker->>DB : "log_detection(...)"
DB-->>Tracker : "insert ok"
Tracker-->>Server : "results"
Server-->>Client : "tracking_complete({target_plate, hits_found})"
Client->>Server : "ping({timestamp})"
Server-->>Client : "pong({timestamp, server})"
```

**Diagram sources**
- [src/app.py](file://src/app.py#L129-L201)
- [src/tracker.py](file://src/tracker.py#L30-L105)
- [src/database.py](file://src/database.py#L77-L116)

**Section sources**
- [src/app.py](file://src/app.py#L42-L49)
- [src/app.py](file://src/app.py#L129-L201)
- [src/tracker.py](file://src/tracker.py#L30-L105)

### HTTP Endpoint Design
Endpoints:
- GET /: serves the main dashboard.
- GET /api/status: returns system status including host, port, database path, RTO database path, and fuzzy threshold.
- POST /api/reset: clears the detections table and removes evidence images, returning counts and status.
- GET /evidence/<filename>: serves evidence images directly from the evidence directory.
- GET /stations/<filename>: serves station media from input_stations.

```mermaid
flowchart TD
A["GET /api/reset"] --> B["Connect to SQLite"]
B --> C["DELETE FROM detections"]
C --> D["Iterate evidence dir"]
D --> E{"Is file .jpg/.jpeg/.png?"}
E --> |Yes| F["Unlink file"]
E --> |No| G["Skip"]
F --> H["Aggregate counts"]
G --> H
H --> I["Return JSON {status, message, records_cleared, files_removed}"]
```

**Diagram sources**
- [src/app.py](file://src/app.py#L85-L127)

**Section sources**
- [src/app.py](file://src/app.py#L66-L127)

### Application Lifecycle: Initialization to Startup
Lifecycle stages:
- Database initialization: ensures logs directory and creates the detections table with indices.
- Configuration loading: reads YAML for server host/port, DB path, fuzzy threshold, and RTO path.
- App factory: constructs Flask app, sets SECRET_KEY and DEBUG, enables CORS, initializes SocketIO, registers routes and events.
- Server startup: prints configuration summary, then runs SocketIO with host/port from config and debug flag.

```mermaid
sequenceDiagram
participant Main as "src/app.py main()"
participant DB as "src/database.py"
participant CFG as "config.yaml"
participant App as "src/app.py create_app()"
participant Srv as "SocketIO.run(...)"
Main->>DB : "init_database()"
DB-->>Main : "db_path"
Main->>CFG : "load_config()"
CFG-->>Main : "config dict"
Main->>App : "create_app()"
App-->>Main : "(app, socketio)"
Main->>Srv : "socketio.run(host, port, debug, ...)"
Srv-->>Main : "server online"
```

**Diagram sources**
- [src/app.py](file://src/app.py#L205-L245)
- [src/database.py](file://src/database.py#L23-L74)
- [config.yaml](file://config.yaml#L11-L16)

**Section sources**
- [src/app.py](file://src/app.py#L205-L245)
- [src/database.py](file://src/database.py#L23-L74)
- [config.yaml](file://config.yaml#L11-L16)
- [server.log](file://server.log#L10-L21)

### Event-Driven Architecture: Real-Time Detection Broadcasting
- Clients connect via SocketIO and receive a connected message.
- Clients can ping for latency testing; server responds with pong.
- Detection events are broadcast to all clients as new_detection.
- Forensic tracking is initiated by clients; the server starts a background thread to run the tracker and emits tracking_started, then tracking_complete or tracking_error upon completion.

```mermaid
sequenceDiagram
participant Client as "Browser Client"
participant Server as "src/app.py"
participant Tracker as "src/tracker.py"
Client->>Server : "connect"
Server-->>Client : "connected"
Client->>Server : "detection_event({...})"
Server-->>Client : "new_detection({...})"
Client->>Server : "ping({timestamp})"
Server-->>Client : "pong({timestamp, server})"
```

**Diagram sources**
- [src/app.py](file://src/app.py#L129-L161)
- [src/tracker.py](file://src/tracker.py#L95-L97)

**Section sources**
- [src/app.py](file://src/app.py#L129-L161)

### REST API Endpoints
- Status endpoint: returns operational status, host, port, database path, RTO database path, and fuzzy threshold.
- Reset endpoint: clears detections and deletes evidence images, returning counts and status.

```mermaid
flowchart TD
S["GET /api/status"] --> J["JSON {system,status,host,port,database,rto,fuzzy_threshold}"]
R["POST /api/reset"] --> D["DELETE detections"]
D --> E["Remove .jpg/.jpeg/.png from evidence"]
E --> K["Return {status,message,records_cleared,files_removed}"]
```

**Diagram sources**
- [src/app.py](file://src/app.py#L71-L127)

**Section sources**
- [src/app.py](file://src/app.py#L71-L127)

### Static File Serving for Evidence and Station Media
- Evidence images: served from the evidence directory under /evidence/<filename>.
- Station media: served from input_stations under /stations/<filename>.

```mermaid
flowchart TD
A["GET /evidence/<filename>"] --> B["send_from_directory(evidence)"]
C["GET /stations/<filename>"] --> D["send_from_directory(input_stations)"]
```

**Diagram sources**
- [src/app.py](file://src/app.py#L51-L63)

**Section sources**
- [src/app.py](file://src/app.py#L51-L63)

### CORS Configuration and Cross-Device Access
- CORS is enabled for all origins to support access from various devices and networks.
- SocketIO is initialized with cors_allowed_origins="*" to permit cross-origin WebSocket connections.

**Section sources**
- [src/app.py](file://src/app.py#L39-L49)

### Security Considerations and SECRET_KEY
- SECRET_KEY is loaded from the NEXUS_SECRET_KEY environment variable with a development fallback.
- DEBUG is controlled by the NEXUS_DEBUG environment variable.
- Production deployment notes indicate using a production WSGI server and allowing unsafe Werkzeug in production contexts.

**Section sources**
- [src/app.py](file://src/app.py#L35-L38)
- [src/app.py](file://src/app.py#L242-L244)
- [server.log](file://server.log#L1-L1)

### Debugging Capabilities
- Debug mode toggles SocketIO and Engine.IO logging.
- Console prints are used for connection events, detection receipts, and errors.
- Server logs summarize configuration and runtime status.

**Section sources**
- [src/app.py](file://src/app.py#L37-L49)
- [src/app.py](file://src/app.py#L130-L139)
- [src/app.py](file://src/app.py#L145-L200)
- [server.log](file://server.log#L10-L21)

### Practical Examples

#### WebSocket Event Handling
- Client connects: server emits a connected message.
- Client pings: server responds with pong containing the timestamp and server identity.
- Detection events: server broadcasts new_detection to all clients.
- Tracking: server emits tracking_started, then tracking_complete or tracking_error asynchronously.

**Section sources**
- [src/app.py](file://src/app.py#L129-L201)
- [templates/index.html](file://templates/index.html#L390-L484)

#### Threading Patterns for Non-Blocking Operations
- Forensic tracking runs in a background thread to avoid blocking the main server.
- The thread executes the tracker and emits completion or error events back to clients.

**Section sources**
- [src/app.py](file://src/app.py#L163-L201)
- [src/tracker.py](file://src/tracker.py#L30-L105)

#### Error Handling Strategies
- Demo reset catches exceptions and returns structured error responses.
- Tracking errors are caught and emitted as tracking_error events.
- Database operations wrap connections and return appropriate results.

**Section sources**
- [src/app.py](file://src/app.py#L121-L126)
- [src/app.py](file://src/app.py#L191-L196)
- [src/database.py](file://src/database.py#L104-L116)

## Dependency Analysis
Module-level dependencies:
- src/app.py depends on src/database.py and src/tracker.py.
- src/tracker.py depends on src/database.py and rto_database.json.
- templates/index.html consumes SocketIO events emitted by src/app.py.

```mermaid
graph LR
APP["src/app.py"] --> DB["src/database.py"]
APP --> TRK["src/tracker.py"]
TRK --> DB
UI["templates/index.html"] --> APP
CFG["config.yaml"] --> APP
CFG --> DB
RTO["rto_database.json"] --> TRK
```

**Diagram sources**
- [src/app.py](file://src/app.py#L20-L21)
- [src/tracker.py](file://src/tracker.py#L8-L8)
- [templates/index.html](file://templates/index.html#L390-L484)
- [config.yaml](file://config.yaml#L1-L21)
- [rto_database.json](file://rto_database.json#L1-L215)

**Section sources**
- [src/app.py](file://src/app.py#L20-L21)
- [src/tracker.py](file://src/tracker.py#L8-L8)
- [PROJECT.md](file://PROJECT.md#L125-L157)

## Performance Considerations
- Concurrency: SocketIO threading mode supports multiple clients; ensure background tasks remain lightweight to avoid contention.
- Memory: Long-running tracking sessions should periodically flush or limit retained detection lists to prevent growth.
- Database: Indexes on timestamp and corrected_plate improve query performance; keep SQLite compact by periodic maintenance.
- Static serving: Direct filesystem serving avoids buffering overhead for large images; ensure directory permissions are correct.
- Network: Ping/pong events help monitor latency; consider rate-limiting if clients send frequent pings.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and remedies:
- Port conflicts: Address "Address already in use" by stopping the occupying process or changing the port in config.yaml.
- CORS issues: Verify CORS is enabled and origins are permitted; SocketIO is configured for all origins.
- SECRET_KEY and DEBUG: Ensure environment variables are set appropriately; missing keys fall back to development defaults.
- Demo reset failures: Check filesystem permissions for evidence directory and database connectivity.
- Tracking errors: Inspect background thread logs and ensure tracker inputs are valid.

**Section sources**
- [server.log](file://server.log#L25-L26)
- [src/app.py](file://src/app.py#L35-L38)
- [src/app.py](file://src/app.py#L85-L127)
- [src/app.py](file://src/app.py#L191-L196)

## Conclusion
NEXUS employs a clean, single-process backend built around Flask and SocketIO. The application factory pattern centralizes configuration and initialization, while SocketIO enables real-time detection broadcasting and responsive UI updates. REST endpoints provide operational visibility and environment reset capabilities. With SQLite-backed logging, static asset serving, and threading for non-blocking operations, the system balances simplicity and scalability for demonstration and potential future enhancements.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### API Definitions
- GET /api/status
  - Purpose: System status and configuration summary.
  - Response: JSON with system, status, host, port, database path, RTO database path, and fuzzy threshold.

- POST /api/reset
  - Purpose: Purge detection logs and evidence images.
  - Response: JSON with status, message, records cleared, and files removed.

- GET /evidence/<filename>
  - Purpose: Serve evidence images.
  - Response: File stream from evidence directory.

- GET /stations/<filename>
  - Purpose: Serve station media.
  - Response: File stream from input_stations directory.

- GET /
  - Purpose: Serve the main dashboard.
  - Response: HTML template.

**Section sources**
- [src/app.py](file://src/app.py#L71-L127)
- [src/app.py](file://src/app.py#L51-L63)
- [src/app.py](file://src/app.py#L66-L69)

### SocketIO Events Emitted by Server
- connected: On client connect.
- pong: On ping request.
- new_detection: On detection events.
- tracking_started: On start_tracking.
- tracking_complete: On successful tracking completion.
- tracking_error: On tracking failure.

**Section sources**
- [src/app.py](file://src/app.py#L129-L201)

### Database Schema
- Table: detections
  - Columns: id (PK), timestamp, detected_plate, corrected_plate, location, image_path, confidence, created_at.
  - Indices: timestamp, corrected_plate.

**Section sources**
- [src/database.py](file://src/database.py#L47-L68)