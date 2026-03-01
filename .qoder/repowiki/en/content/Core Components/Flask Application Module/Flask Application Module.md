# Flask Application Module

<cite>
**Referenced Files in This Document**
- [src/app.py](file://src/app.py)
- [src/tracker.py](file://src/tracker.py)
- [src/database.py](file://src/database.py)
- [config.yaml](file://config.yaml)
- [templates/index.html](file://templates/index.html)
- [PROJECT.md](file://PROJECT.md)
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
This document explains the Flask application module for the NEXUS autonomous spatial tracking system. It covers the application factory pattern, configuration management via environment variables and YAML, HTTP route definitions for status and reset, static file serving for evidence and station images, SocketIO integration for real-time communication, WebSocket event handlers, background thread management for forensic tracking, CORS configuration, error handling strategies, and server startup procedures. It also includes practical guidance for debugging and production deployment considerations.

## Project Structure
The Flask application is organized around a single-file application factory that initializes Flask, SocketIO, and CORS, and wires up routes and event handlers. Supporting modules provide database initialization and operations, and a tracking engine that performs simulated license plate detection across station imagery.

```mermaid
graph TB
A["src/app.py<br/>Application Factory + Routes + SocketIO Events"] --> B["src/database.py<br/>SQLite Init + Logging + Queries"]
A --> C["src/tracker.py<br/>Forensic Scan Engine"]
A --> D["templates/index.html<br/>Dashboard UI + SocketIO Client"]
E["config.yaml<br/>Server Config"] --> A
E --> B
```

**Diagram sources**
- [src/app.py](file://src/app.py#L24-L202)
- [src/database.py](file://src/database.py#L14-L74)
- [src/tracker.py](file://src/tracker.py#L30-L106)
- [templates/index.html](file://templates/index.html#L322-L481)
- [config.yaml](file://config.yaml#L1-L21)

**Section sources**
- [src/app.py](file://src/app.py#L24-L202)
- [src/database.py](file://src/database.py#L14-L74)
- [src/tracker.py](file://src/tracker.py#L30-L106)
- [templates/index.html](file://templates/index.html#L322-L481)
- [config.yaml](file://config.yaml#L1-L21)

## Core Components
- Application Factory: Creates Flask app, configures SocketIO with CORS, registers routes, and returns app and SocketIO instances.
- Configuration Management: Loads YAML configuration and reads environment variables for secret key and debug mode.
- HTTP Routes: Serve the dashboard, expose system status, and provide a reset endpoint.
- Static File Serving: Exposes evidence and station media via dedicated routes.
- SocketIO Integration: Handles client connections, pings, detection broadcasts, and tracking lifecycle events.
- Forensic Tracking Engine: Scans station images, logs detections, and emits real-time updates.
- Database Layer: Initializes SQLite schema, logs detections, and provides queries.

**Section sources**
- [src/app.py](file://src/app.py#L24-L202)
- [src/database.py](file://src/database.py#L14-L171)
- [src/tracker.py](file://src/tracker.py#L30-L106)
- [config.yaml](file://config.yaml#L1-L21)

## Architecture Overview
The system runs a single Flask process with integrated SocketIO for real-time updates. The server exposes:
- HTTP endpoints for the dashboard and administrative actions
- Static routes for evidence and station media
- WebSocket events for live detection and tracking control

```mermaid
graph TB
subgraph "Client"
UI["Browser UI<br/>templates/index.html"]
end
subgraph "Server"
FA["Flask App<br/>src/app.py"]
SO["SocketIO<br/>src/app.py"]
DB["SQLite DB<br/>src/database.py"]
TK["Tracker Engine<br/>src/tracker.py"]
CFG["Config<br/>config.yaml"]
end
UI --> |HTTP GET| FA
UI --> |HTTP POST /api/reset| FA
UI --> |WS Events| SO
SO --> |Emit| UI
FA --> |Static Routes| UI
FA --> |Init DB| DB
FA --> |Call| TK
TK --> |Log| DB
FA --> |Config| CFG
```

**Diagram sources**
- [src/app.py](file://src/app.py#L24-L202)
- [src/database.py](file://src/database.py#L23-L74)
- [src/tracker.py](file://src/tracker.py#L30-L106)
- [templates/index.html](file://templates/index.html#L322-L481)
- [config.yaml](file://config.yaml#L1-L21)

## Detailed Component Analysis

### Application Factory Pattern
The application factory encapsulates creation and configuration of the Flask app and SocketIO instance. It centralizes:
- Template folder resolution at project root
- Environment-driven configuration (secret key, debug)
- CORS enabling for cross-device access
- SocketIO initialization with threading async mode and verbose logging in debug mode

Key behaviors:
- Returns both app and socketio instances for server startup
- Uses project root to resolve templates and static assets
- Enables broad CORS for local network access

**Section sources**
- [src/app.py](file://src/app.py#L24-L49)

### Configuration Management
Configuration is loaded from YAML and supplemented by environment variables:
- YAML keys define server host/port, SQLite path, RTO database path, fuzzy threshold, and device identifiers
- Environment variables override secret key and debug mode
- The factory reads these values to configure Flask and SocketIO

Operational impact:
- Host/port selection enables remote access
- Debug toggles SocketIO logging verbosity
- Secret key ensures session security

**Section sources**
- [src/app.py](file://src/app.py#L33-L38)
- [config.yaml](file://config.yaml#L14-L21)

### Route Definitions and Static File Serving
The application defines several HTTP routes:
- Root route renders the dashboard template
- Static routes serve evidence images and station media from dedicated folders
- API route returns system status
- API route resets the demo by clearing detections and evidence files

Static serving:
- Evidence route resolves files under the evidence directory
- Station route resolves files under the input_stations directory

Reset endpoint:
- Clears the detections table
- Removes supported image files from the evidence directory
- Returns structured success/error responses

**Section sources**
- [src/app.py](file://src/app.py#L51-L127)

### SocketIO Integration and WebSocket Event Handlers
SocketIO is configured with threading async mode and broad CORS allowance. The server implements:
- Connection and disconnect handlers
- Ping/pong for latency measurement
- Detection broadcast to all clients
- Tracking lifecycle events: start, complete, error

Real-time flow:
- Clients connect via the UI and receive a connection acknowledgment
- Clients emit tracking requests with a target plate
- The server starts a background thread to scan for the target
- Matches are logged, copied to evidence, and emitted to all clients
- Completion and error events inform the UI

Background thread management:
- Tracking runs in a daemon thread to avoid blocking the main server
- Exceptions are caught and reported via a tracking error event

**Section sources**
- [src/app.py](file://src/app.py#L128-L202)
- [src/tracker.py](file://src/tracker.py#L30-L106)

### Forensic Tracking Engine
The tracking engine:
- Iterates through station folders and images
- Simulates LPRNet inference by checking if the target plate appears in the filename
- On match:
  - Copies the image to the evidence directory with a timestamped filename
  - Emits a new detection event to clients
  - Logs the detection to SQLite
- Implements a “sniper rule” to stop scanning after the first match per station
- Introduces a small delay between stations to simulate processing time

Integration with SocketIO:
- Receives a SocketIO instance and emits detection events during scanning

**Section sources**
- [src/tracker.py](file://src/tracker.py#L30-L106)

### Database Layer
The database module:
- Loads configuration and initializes SQLite with a detections table
- Creates indexes on timestamp and corrected plate for efficient queries
- Provides functions to log detections, retrieve recent detections, and query by plate

Operational notes:
- The schema includes fields for timestamp, detected and corrected plates, location, image path, confidence, and creation timestamp
- Indexes improve query performance for frequent operations

**Section sources**
- [src/database.py](file://src/database.py#L23-L116)

### Frontend Integration (Dashboard)
The dashboard:
- Establishes a SocketIO connection and listens for connection/disconnection events
- Displays tracking status and controls
- Renders detection cards with timestamp, plate, station, owner, and vehicle model
- Attempts to show evidence images by constructing URLs from the server’s evidence route

Known UI mismatch:
- The tracker emits an image path field named image_path
- The UI expects evidence_path
- This causes detection cards to appear without images until the field name is aligned

**Section sources**
- [templates/index.html](file://templates/index.html#L322-L481)
- [src/tracker.py](file://src/tracker.py#L79-L79)

### Server Startup Procedure
The main entrypoint:
- Initializes the database
- Loads configuration
- Creates the Flask app and SocketIO instance
- Prints server configuration and access URL
- Runs the server with explicit host, port, debug, and unsafe Werkzeug settings

Production considerations:
- Disables reloader to prevent double initialization
- Allows unsafe Werkzeug for production deployments
- Uses debug flag to control logging verbosity

**Section sources**
- [src/app.py](file://src/app.py#L205-L245)

## Architecture Overview

```mermaid
sequenceDiagram
participant Client as "Browser Client"
participant App as "Flask App (src/app.py)"
participant Tracker as "Tracker (src/tracker.py)"
participant DB as "SQLite (src/database.py)"
Client->>App : "GET /"
App-->>Client : "Render index.html"
Client->>App : "POST /api/reset"
App->>DB : "DELETE FROM detections"
App-->>Client : "JSON {status, message}"
Client->>App : "GET /evidence/<filename>"
App-->>Client : "File from evidence/"
Client->>App : "GET /stations/<filename>"
App-->>Client : "File from input_stations/"
Client->>App : "GET /api/status"
App-->>Client : "JSON {system, status, host, port, ...}"
Client->>App : "WS : start_tracking {target_plate}"
App->>App : "Spawn background thread"
App->>Tracker : "scan_for_target(...)"
Tracker->>DB : "INSERT INTO detections"
Tracker-->>App : "Emit new_detection"
App-->>Client : "WS : new_detection {...}"
App-->>Client : "WS : tracking_complete or tracking_error"
```

**Diagram sources**
- [src/app.py](file://src/app.py#L51-L127)
- [src/app.py](file://src/app.py#L163-L202)
- [src/tracker.py](file://src/tracker.py#L30-L106)
- [src/database.py](file://src/database.py#L77-L116)

## Detailed Component Analysis

### Application Factory and Configuration
- The factory sets template folder at project root and loads YAML configuration
- Environment variables override secret key and debug mode
- CORS is enabled globally for cross-device access
- SocketIO is initialized with threading mode and debug logging

```mermaid
flowchart TD
Start(["create_app()"]) --> InitFlask["Initialize Flask with template folder"]
InitFlask --> LoadCfg["Load YAML config"]
LoadCfg --> EnvOverride["Apply env overrides (SECRET_KEY, DEBUG)"]
EnvOverride --> EnableCORS["Enable CORS"]
EnableCORS --> InitSocketIO["Initialize SocketIO (async_mode=threading)"]
InitSocketIO --> RegisterRoutes["Register routes and handlers"]
RegisterRoutes --> ReturnApp["Return app, socketio"]
```

**Diagram sources**
- [src/app.py](file://src/app.py#L24-L49)

**Section sources**
- [src/app.py](file://src/app.py#L24-L49)
- [config.yaml](file://config.yaml#L14-L21)

### HTTP Endpoints: Status and Reset
- Status endpoint returns system metadata including host, port, database path, and fuzzy threshold
- Reset endpoint clears detections and removes evidence images, returning counts and messages

```mermaid
sequenceDiagram
participant Client as "Client"
participant App as "Flask App"
participant DB as "SQLite"
Client->>App : "GET /api/status"
App-->>Client : "JSON status payload"
Client->>App : "POST /api/reset"
App->>DB : "DELETE FROM detections"
App->>App : "Remove evidence images"
App-->>Client : "JSON {status, message, records_cleared, files_removed}"
```

**Diagram sources**
- [src/app.py](file://src/app.py#L71-L127)
- [src/database.py](file://src/database.py#L77-L116)

**Section sources**
- [src/app.py](file://src/app.py#L71-L127)

### Static File Serving for Evidence and Stations
- Evidence route serves files from the evidence directory
- Station route serves files from the input_stations directory
- Both routes accept arbitrary filenames and resolve them safely under their respective directories

```mermaid
flowchart TD
Req["HTTP Request"] --> PathCheck{"Route?"}
PathCheck --> |/evidence/<path>| ServeEvidence["send_from_directory(evidence)"]
PathCheck --> |/stations/<path>| ServeStations["send_from_directory(stations)"]
PathCheck --> |Other| Next["Next handler"]
```

**Diagram sources**
- [src/app.py](file://src/app.py#L51-L63)

**Section sources**
- [src/app.py](file://src/app.py#L51-L63)

### SocketIO Event Handling Patterns
- Connection and disconnect handlers update UI status indicators
- Ping/pong events support latency measurement
- Detection events broadcast new hits to all clients
- Tracking lifecycle events coordinate UI state and button states

```mermaid
sequenceDiagram
participant Client as "Client"
participant App as "Flask App"
participant Tracker as "Tracker"
participant DB as "SQLite"
Client->>App : "WS : connect"
App-->>Client : "WS : connected"
Client->>App : "WS : start_tracking {target_plate}"
App->>App : "Spawn background thread"
App-->>Client : "WS : tracking_started"
App->>Tracker : "scan_for_target(...)"
Tracker->>DB : "INSERT detections"
Tracker-->>App : "Emit new_detection"
App-->>Client : "WS : new_detection"
App-->>Client : "WS : tracking_complete or tracking_error"
```

**Diagram sources**
- [src/app.py](file://src/app.py#L128-L202)
- [src/tracker.py](file://src/tracker.py#L30-L106)
- [src/database.py](file://src/database.py#L77-L116)

**Section sources**
- [src/app.py](file://src/app.py#L128-L202)

### Background Thread Management for Forensic Tracking
- The tracking command spawns a daemon thread to avoid blocking the main server
- The thread executes the scanning routine and emits completion or error events
- Exceptions are caught and surfaced to clients via error events

```mermaid
flowchart TD
Start(["WS: start_tracking"]) --> Validate["Validate target_plate"]
Validate --> Spawn["Spawn daemon thread"]
Spawn --> RunScan["Run scan_for_target(...)"]
RunScan --> Success{"Success?"}
Success --> |Yes| EmitComplete["Emit tracking_complete"]
Success --> |No| EmitError["Emit tracking_error"]
EmitComplete --> End(["Done"])
EmitError --> End
```

**Diagram sources**
- [src/app.py](file://src/app.py#L163-L202)
- [src/tracker.py](file://src/tracker.py#L30-L106)

**Section sources**
- [src/app.py](file://src/app.py#L163-L202)

### CORS Configuration for Cross-Device Access
- CORS is enabled globally on the Flask app
- SocketIO is configured with broad origin allowance for local network access
- This enables clients on different devices to connect securely

**Section sources**
- [src/app.py](file://src/app.py#L39-L49)

### Error Handling Strategies
- HTTP endpoints return structured JSON responses with status and messages
- Reset endpoint wraps database operations in try/catch and returns errors with HTTP 500
- SocketIO event handlers catch exceptions and emit error events to clients
- Background threads emit error events on failure

**Section sources**
- [src/app.py](file://src/app.py#L121-L126)
- [src/app.py](file://src/app.py#L191-L196)

### Server Startup Procedures
- Database initialization occurs before server start
- Configuration is loaded and host/port are printed
- The server runs with explicit host, port, debug, and unsafe Werkzeug settings

**Section sources**
- [src/app.py](file://src/app.py#L205-L245)

## Dependency Analysis

```mermaid
graph LR
APP["src/app.py"] --> DBMOD["src/database.py"]
APP --> TKMOD["src/tracker.py"]
APP --> CFG["config.yaml"]
APP --> UI["templates/index.html"]
TKMOD --> DBMOD
```

**Diagram sources**
- [src/app.py](file://src/app.py#L20-L21)
- [src/database.py](file://src/database.py#L8-L8)
- [src/tracker.py](file://src/tracker.py#L8-L8)

**Section sources**
- [src/app.py](file://src/app.py#L20-L21)
- [src/database.py](file://src/database.py#L8-L8)
- [src/tracker.py](file://src/tracker.py#L8-L8)

## Performance Considerations
- Async mode: SocketIO uses threading mode, which is suitable for I/O-bound tasks and avoids heavy CPU work on the main thread.
- Background scanning: Forensic scans run in daemon threads to keep the server responsive.
- SQLite indexing: Indexes on timestamp and corrected plate improve query performance for recent detections and plate lookups.
- Static serving: Serving evidence and station images directly from disk reduces application overhead.
- Logging: Debug mode enables verbose SocketIO logging; disable for production to reduce overhead.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Port collision: A lingering process may occupy the configured port. Kill the process before restarting.
- UI image display: The tracker emits image_path while the UI expects evidence_path. Align field names to display images.
- CORS errors: Ensure CORS is enabled and origins are allowed for cross-device access.
- Reset failures: Verify database connectivity and permissions; inspect error responses for details.
- Tracking hangs: Confirm background thread is started and that exceptions are handled and emitted.

**Section sources**
- [PROJECT.md](file://PROJECT.md#L279-L282)
- [PROJECT.md](file://PROJECT.md#L267-L273)
- [src/app.py](file://src/app.py#L121-L126)
- [src/app.py](file://src/app.py#L191-L196)

## Conclusion
The Flask application module implements a cohesive foundation for the NEXUS system. The application factory pattern cleanly initializes configuration, routes, and SocketIO. Real-time communication is achieved through SocketIO event handlers and background threads. Static file serving simplifies access to evidence and station media. With careful attention to CORS, error handling, and UI field alignment, the system delivers a robust, production-ready interface for forensic tracking across a simulated metro network.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### API Reference
- GET /: Serve the main dashboard
- GET /api/status: Return system status JSON
- POST /api/reset: Reset demo by clearing detections and evidence
- GET /evidence/<path:filename>: Serve evidence images
- GET /stations/<path:filename>: Serve station images/videos

**Section sources**
- [src/app.py](file://src/app.py#L51-L127)

### Configuration Reference
- YAML keys: fuzzy_match_threshold, rto_database_path, sqlite_db_path, server_host, server_port, device_id, log_level
- Environment variables: NEXUS_SECRET_KEY, NEXUS_DEBUG

**Section sources**
- [config.yaml](file://config.yaml#L1-L21)
- [src/app.py](file://src/app.py#L36-L37)