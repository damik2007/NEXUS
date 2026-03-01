# Deployment Topology

<cite>
**Referenced Files in This Document**
- [PROJECT.md](file://PROJECT.md)
- [config.yaml](file://config.yaml)
- [src/app.py](file://src/app.py)
- [src/database.py](file://src/database.py)
- [src/tracker.py](file://src/tracker.py)
- [templates/index.html](file://templates/index.html)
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
This document explains the NEXUS deployment topology for the offline Edge-AI system. It covers the end-to-end connectivity model where the server machine (Mac Mini M4) operates as the Police Server Room and the demo machine (Friend's MacBook Air M1) accesses the system remotely via a secure HTTPS tunnel. The system runs a local Flask server on Port 5001, which is exposed publicly through Ngrok to enable officers to access the dashboard from anywhere in the city using a stable HTTPS URL.

Key terminology aligned with the codebase:
- Police Control Room: The server machine hosting the NEXUS system
- Remote access: Access to the system from external devices using the public URL
- Secure HTTPS tunnel: Ngrok tunneling service that exposes the local server securely

## Project Structure
The NEXUS project organizes the system into a compact set of modules and assets:
- Configuration: Centralized server and database settings
- Application server: Flask + SocketIO backend
- Data layer: SQLite database for detection logs
- Tracking engine: Vehicle scanning logic
- Frontend: Real-time dashboard built with HTML/CSS/JavaScript and SocketIO
- Media assets: Station images and evidence images
- Supporting data: Mock RTO database for vehicle metadata

```mermaid
graph TB
subgraph "NEXUS Server Machine<br/>Mac Mini M4 (Police Server Room)"
A["Flask App<br/>src/app.py"]
B["SQLite Database<br/>src/database.py"]
C["Tracker Engine<br/>src/tracker.py"]
D["Static Media<br/>input_stations/, evidence/"]
E["Config<br/>config.yaml"]
end
subgraph "Remote Device<br/>Friend's MacBook Air M1"
F["Browser Dashboard<br/>templates/index.html"]
end
subgraph "External Service"
G["Ngrok Tunnel<br/>Secure HTTPS URL"]
end
F --> G
G --> A
A --> B
A --> C
A --> D
A --> E
```

**Diagram sources**
- [src/app.py](file://src/app.py#L24-L202)
- [src/database.py](file://src/database.py#L23-L74)
- [src/tracker.py](file://src/tracker.py#L30-L105)
- [templates/index.html](file://templates/index.html#L1-L484)
- [config.yaml](file://config.yaml#L14-L16)

**Section sources**
- [PROJECT.md](file://PROJECT.md#L68-L119)
- [config.yaml](file://config.yaml#L14-L16)
- [src/app.py](file://src/app.py#L24-L202)
- [src/database.py](file://src/database.py#L23-L74)
- [src/tracker.py](file://src/tracker.py#L30-L105)
- [templates/index.html](file://templates/index.html#L1-L484)

## Core Components
- Flask application factory initializes the server, routes, and SocketIO integration
- SQLite database module manages schema creation, logging, and retrieval of detection events
- Tracker module orchestrates simulated license plate detection across station folders
- Frontend dashboard renders real-time detection cards and controls
- Configuration file defines server host, port, and database paths

Operational highlights:
- Server binds to 0.0.0.0:5001 for remote accessibility
- CORS enabled for cross-origin access from remote devices
- SocketIO emits real-time events to connected browsers
- Static routes serve evidence and station media for image display

**Section sources**
- [src/app.py](file://src/app.py#L24-L202)
- [src/database.py](file://src/database.py#L23-L171)
- [src/tracker.py](file://src/tracker.py#L30-L105)
- [templates/index.html](file://templates/index.html#L322-L481)
- [config.yaml](file://config.yaml#L14-L16)

## Architecture Overview
The deployment topology follows a simple, offline-first pattern:
- Local Flask server runs on Port 5001 and serves the dashboard and APIs
- Ngrok creates a secure HTTPS tunnel from the internet to the local Port 5001
- Officers open the provided public URL on any device to access the Police Control Room dashboard
- The dashboard connects via SocketIO to receive live detection updates

```mermaid
sequenceDiagram
participant Officer as "Officer Device<br/>Browser"
participant Ngrok as "Ngrok Tunnel<br/>HTTPS URL"
participant Server as "Flask App<br/>Port 5001"
participant DB as "SQLite DB"
participant Tracker as "Tracker Engine"
Officer->>Ngrok : "GET / (Dashboard)"
Ngrok->>Server : "Forward to localhost : 5001"
Server-->>Officer : "HTML + JS (index.html)"
Officer->>Server : "POST /api/reset"
Server->>DB : "DELETE detections + remove evidence files"
DB-->>Server : "OK"
Server-->>Officer : "Reset confirmation"
Officer->>Server : "SocketIO connect"
Server-->>Officer : "Connected event"
Officer->>Server : "emit start_tracking({target_plate})"
Server->>Tracker : "scan_for_target(...)"
Tracker->>DB : "log_detection(...)"
DB-->>Tracker : "OK"
Tracker-->>Server : "Detection event"
Server-->>Officer : "emit new_detection"
```

**Diagram sources**
- [src/app.py](file://src/app.py#L51-L201)
- [src/database.py](file://src/database.py#L77-L116)
- [src/tracker.py](file://src/tracker.py#L30-L105)
- [templates/index.html](file://templates/index.html#L322-L481)

## Detailed Component Analysis

### Connectivity Model: Local Server to Public HTTPS URL
- Local server: Flask app configured to listen on 0.0.0.0:5001
- Remote access: Ngrok tunnel forwards incoming HTTPS traffic to the local port
- Public URL: Officers use the generated HTTPS URL to access the dashboard from anywhere

```mermaid
flowchart TD
Start(["Start Ngrok"]) --> Bind["Bind to Local Port 5001"]
Bind --> Expose["Expose via Secure HTTPS Tunnel"]
Expose --> Distribute["Distribute Public URL to Officers"]
Distribute --> Access["Officers Open URL in Browser"]
Access --> Connect["SocketIO Connect to Server"]
Connect --> Interact["Interactive Dashboard"]
```

[No sources needed since this diagram shows conceptual workflow, not actual code structure]

### Server Machine (Police Server Room)
- Responsibilities:
  - Host Flask + SocketIO server
  - Serve static media and API endpoints
  - Manage SQLite database for detection logs
  - Run tracker engine for simulated license plate scans
- Security posture:
  - CORS enabled for controlled access
  - No cloud dependencies; all processing is local

```mermaid
graph TB
App["Flask App<br/>src/app.py"]
DB["SQLite DB<br/>src/database.py"]
Track["Tracker<br/>src/tracker.py"]
Cfg["Config<br/>config.yaml"]
App --> DB
App --> Track
App --> Cfg
```

**Diagram sources**
- [src/app.py](file://src/app.py#L24-L202)
- [src/database.py](file://src/database.py#L23-L74)
- [src/tracker.py](file://src/tracker.py#L30-L105)
- [config.yaml](file://config.yaml#L14-L16)

**Section sources**
- [src/app.py](file://src/app.py#L24-L202)
- [src/database.py](file://src/database.py#L23-L74)
- [src/tracker.py](file://src/tracker.py#L30-L105)
- [config.yaml](file://config.yaml#L14-L16)

### Demo Machine (Officer Device)
- Responsibilities:
  - Open the public HTTPS URL provided by Ngrok
  - Interact with the dashboard to start tracking and reset the demo
  - Receive real-time detection updates via SocketIO
- Data handling:
  - Evidence images are served via relative paths under /evidence/

```mermaid
sequenceDiagram
participant Officer as "Officer Browser"
participant Dashboard as "index.html"
participant Server as "Flask App"
Officer->>Dashboard : "Load page"
Dashboard->>Server : "SocketIO connect()"
Server-->>Dashboard : "connected event"
Officer->>Dashboard : "Enter plate + click Start Tracking"
Dashboard->>Server : "emit start_tracking"
Server-->>Dashboard : "tracking_started"
Server-->>Dashboard : "new_detection events"
Officer->>Dashboard : "Click Reset Demo"
Dashboard->>Server : "POST /api/reset"
Server-->>Dashboard : "Reset confirmation"
```

**Diagram sources**
- [templates/index.html](file://templates/index.html#L322-L481)
- [src/app.py](file://src/app.py#L163-L201)

**Section sources**
- [templates/index.html](file://templates/index.html#L322-L481)
- [src/app.py](file://src/app.py#L85-L127)

### Data Flow: Detection Logging and Real-Time Updates
- Detection pipeline:
  - Tracker scans station images and logs matches to SQLite
  - App emits SocketIO events to connected dashboards
  - Frontend renders detection cards with optional evidence images

```mermaid
flowchart TD
Scan["scan_for_target()<br/>src/tracker.py"] --> Log["log_detection()<br/>src/database.py"]
Log --> Emit["emit new_detection()<br/>src/app.py"]
Emit --> Render["addDetectionToFeed()<br/>templates/index.html"]
```

**Diagram sources**
- [src/tracker.py](file://src/tracker.py#L30-L105)
- [src/database.py](file://src/database.py#L77-L116)
- [src/app.py](file://src/app.py#L153-L161)
- [templates/index.html](file://templates/index.html#L380-L422)

**Section sources**
- [src/tracker.py](file://src/tracker.py#L30-L105)
- [src/database.py](file://src/database.py#L77-L116)
- [src/app.py](file://src/app.py#L153-L161)
- [templates/index.html](file://templates/index.html#L380-L422)

## Dependency Analysis
- Flask app depends on:
  - Configuration loader for server settings
  - Database module for schema initialization and logging
  - Tracker module for detection orchestration
- Frontend depends on:
  - SocketIO client for real-time communication
  - Relative static routes for evidence and station media

```mermaid
graph LR
Config["config.yaml"] --> App["src/app.py"]
App --> DBMod["src/database.py"]
App --> Tracker["src/tracker.py"]
App --> Templates["templates/index.html"]
DBMod --> SQLite["SQLite DB"]
Tracker --> SQLite
```

**Diagram sources**
- [config.yaml](file://config.yaml#L14-L16)
- [src/app.py](file://src/app.py#L20-L21)
- [src/database.py](file://src/database.py#L14-L21)
- [src/tracker.py](file://src/tracker.py#L8)
- [templates/index.html](file://templates/index.html#L7)

**Section sources**
- [src/app.py](file://src/app.py#L20-L21)
- [src/database.py](file://src/database.py#L14-L21)
- [src/tracker.py](file://src/tracker.py#L8)
- [config.yaml](file://config.yaml#L14-L16)

## Performance Considerations
- Offline processing ensures predictable performance without network latency
- SQLite indexing on timestamp and corrected plate improves query performance
- Simulated detection reduces computational overhead during demos
- SocketIO threading mode avoids blocking the main server loop

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Port 5001 collision:
  - Symptom: Address already in use error
  - Resolution: Kill the existing process before restarting the server
- CORS and remote access:
  - Ensure server host is 0.0.0.0 and CORS is enabled for all origins
- Ngrok tunnel stability:
  - Verify the public HTTPS URL resolves and the dashboard loads
- Evidence image display:
  - Confirm the frontend expects evidence_path and the backend emits image_path

**Section sources**
- [server.log](file://server.log#L25-L26)
- [src/app.py](file://src/app.py#L39-L49)
- [src/app.py](file://src/app.py#L218-L229)
- [templates/index.html](file://templates/index.html#L398-L402)
- [src/tracker.py](file://src/tracker.py#L79-L79)

## Conclusion
The NEXUS deployment topology enables a secure, offline Edge-AI system where the Police Server Room (Mac Mini M4) hosts a Flask + SocketIO server on Port 5001. Ngrok creates a secure HTTPS tunnel to expose the system publicly, allowing officers to access the dashboard from anywhere in the city. The architecture emphasizes simplicity, offline-first processing, and real-time updates through SocketIO, while maintaining a clean separation between the server, database, and frontend.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Practical Setup Examples
- Start the server locally:
  - Run the Flask application; confirm it binds to 0.0.0.0:5001
- Configure Ngrok:
  - Launch Ngrok to forward HTTPS traffic to localhost:5001
  - Share the generated public URL with the demo machine
- Verify connectivity:
  - Open the public URL on the demo machine
  - Confirm the dashboard loads and WebSocket connects
  - Test the reset endpoint to clear logs and evidence

**Section sources**
- [src/app.py](file://src/app.py#L224-L235)
- [PROJECT.md](file://PROJECT.md#L288-L308)

### Data Model Overview
- SQLite table: detections
  - Columns: id, timestamp, detected_plate, corrected_plate, location, image_path, confidence, created_at
  - Indexes: timestamp, corrected_plate

**Section sources**
- [src/database.py](file://src/database.py#L46-L68)
- [src/database.py](file://src/database.py#L119-L170)

### Supporting Data
- Mock RTO database provides vehicle metadata for demonstration purposes

**Section sources**
- [rto_database.json](file://rto_database.json#L1-L215)