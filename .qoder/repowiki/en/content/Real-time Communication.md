# Real-time Communication

<cite>
**Referenced Files in This Document**
- [src/app.py](file://src/app.py)
- [src/tracker.py](file://src/tracker.py)
- [src/database.py](file://src/database.py)
- [templates/index.html](file://templates/index.html)
- [config.yaml](file://config.yaml)
- [PROJECT.md](file://PROJECT.md)
- [server.log](file://server.log)
</cite>

## Update Summary
**Changes Made**
- Enhanced SocketIO integration with separate event handlers for successful detections and miss events
- Improved timestamp management with ISO format timestamps throughout the system
- Comprehensive event broadcasting for all tracking outcomes including detection misses
- Updated client-side handling for both detection and miss events in the dashboard interface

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
This document describes the WebSocket-based real-time communication system powering the NEXUS autonomous spatial tracking network. It focuses on the SocketIO connection lifecycle, event-driven architecture for live detection updates, bidirectional message formats, and integration with the Flask application factory pattern. The system now features enhanced SocketIO integration with separate event handlers for successful detections and miss events, improved timestamp management with ISO format timestamps, and comprehensive event broadcasting for all tracking outcomes. It also covers how WebSocket events trigger database logging and evidence collection, connection reliability, error handling, performance optimization for high-frequency detection updates, and practical client implementation guidelines for browser and mobile environments.

## Project Structure
The system is organized around a Flask application factory that initializes SocketIO, exposes static routes for evidence and station media, and defines both HTTP and WebSocket endpoints. The client dashboard is served from a Jinja template and connects to the server via SocketIO to receive live detection updates and control tracking. The enhanced system now includes comprehensive event broadcasting for both successful detections and miss events.

```mermaid
graph TB
subgraph "Server"
A["Flask App Factory<br/>src/app.py"]
B["SocketIO Instance<br/>src/app.py"]
C["Tracker Engine<br/>src/tracker.py"]
D["Database Layer<br/>src/database.py"]
E["Static Media Routes<br/>src/app.py"]
end
subgraph "Client"
F["Dashboard Template<br/>templates/index.html"]
G["Browser SocketIO Client<br/>templates/index.html"]
end
subgraph "Config"
H["Application Config<br/>config.yaml"]
end
F --> G
A --> B
A --> E
B --> C
C --> D
A --> H
```

**Diagram sources**
- [src/app.py](file://src/app.py#L24-L202)
- [src/tracker.py](file://src/tracker.py#L30-L132)
- [src/database.py](file://src/database.py#L23-L177)
- [templates/index.html](file://templates/index.html#L322-L525)
- [config.yaml](file://config.yaml#L1-L21)

**Section sources**
- [src/app.py](file://src/app.py#L24-L202)
- [templates/index.html](file://templates/index.html#L1-L525)
- [config.yaml](file://config.yaml#L1-L21)

## Core Components
- Flask application factory initializes the app, loads configuration, enables CORS, and creates a SocketIO instance with threading async mode.
- SocketIO event handlers manage connection lifecycle, latency testing, and tracking orchestration with comprehensive event broadcasting.
- The tracker engine performs simulated license plate recognition scans across station images, logs detections, and emits real-time updates including both successful detections and miss events.
- The database module initializes SQLite, creates indexes, and provides logging and querying helpers with ISO format timestamp support.
- The client dashboard template integrates SocketIO to subscribe to both detection and miss events, rendering live detection cards and miss notifications.

Key responsibilities:
- Event-driven architecture: server emits real-time events for both detections and misses; clients react to all tracking outcomes.
- Bidirectional protocol: clients send control events (e.g., start tracking); server responds with status and comprehensive tracking updates.
- Persistence: detections are logged to SQLite with ISO timestamps and served as static assets for evidence.
- Comprehensive coverage: all tracking outcomes are broadcast to ensure complete visibility of the tracking process.

**Section sources**
- [src/app.py](file://src/app.py#L24-L202)
- [src/tracker.py](file://src/tracker.py#L30-L132)
- [src/database.py](file://src/database.py#L23-L177)
- [templates/index.html](file://templates/index.html#L322-L525)

## Architecture Overview
The system follows an event-driven model with comprehensive event broadcasting:
- Clients connect via SocketIO and receive status updates.
- Clients request tracking by emitting a control event.
- The server starts a background scan, emitting both detection and miss events for each station.
- Successful detections trigger database logging and evidence image creation, which clients can fetch via static routes.
- Miss events provide visibility into stations with no footage or detection, ensuring complete tracking transparency.

```mermaid
sequenceDiagram
participant Client as "Browser Client<br/>templates/index.html"
participant Server as "Flask App + SocketIO<br/>src/app.py"
participant Tracker as "Tracker Engine<br/>src/tracker.py"
participant DB as "SQLite Database<br/>src/database.py"
Client->>Server : "connect"
Server-->>Client : "connected"
Client->>Server : "emit 'start_tracking' {target_plate}"
Server->>Server : "validate and emit 'tracking_started'"
loop For each station
Server->>Tracker : "start background scan()"
alt Detection found
Tracker->>DB : "log_detection(...)"
Tracker-->>Server : "emit 'new_detection' {hit}"
Server-->>Client : "emit 'new_detection' {hit}"
else No detection found
Tracker-->>Server : "emit 'detection_miss' {miss}"
Server-->>Client : "emit 'detection_miss' {miss}"
end
end
Server-->>Client : "emit 'tracking_complete'"
```

**Diagram sources**
- [src/app.py](file://src/app.py#L129-L201)
- [src/tracker.py](file://src/tracker.py#L33-L132)
- [src/database.py](file://src/database.py#L77-L177)
- [templates/index.html](file://templates/index.html#L342-L472)

## Detailed Component Analysis

### SocketIO Connection Handling
- Connection lifecycle:
  - On connect: server emits a confirmation event to the client.
  - On disconnect: server logs disconnection.
  - Ping/Pong: server responds to latency probes.
- Client-side:
  - Establishes connection automatically.
  - Updates UI status indicators based on connection events.
  - Handles tracking status and both detection and miss notifications.

Message formats:
- Server emits:
  - "connected": { message }
  - "pong": { timestamp, server }
- Client emits:
  - "connect", "disconnect", "ping" (implicit via SocketIO)
  - "start_tracking": { target_plate }

```mermaid
sequenceDiagram
participant Client as "Browser Client"
participant Server as "Flask App"
Client->>Server : "connect"
Server-->>Client : "emit 'connected' {message}"
Client->>Server : "emit 'ping' {timestamp}"
Server-->>Client : "emit 'pong' {timestamp, server}"
Client->>Server : "disconnect"
Server-->>Server : "log disconnect"
```

**Diagram sources**
- [src/app.py](file://src/app.py#L129-L144)
- [templates/index.html](file://templates/index.html#L332-L340)

**Section sources**
- [src/app.py](file://src/app.py#L129-L144)
- [templates/index.html](file://templates/index.html#L332-L340)

### Event Types and Message Formats

#### Control Events
- Client emits:
  - "start_tracking": { target_plate }
- Server responds:
  - "tracking_started": { target_plate }
  - "tracking_complete": { target_plate, hits_found }
  - "tracking_error": { target_plate, error }

#### Detection Events
- Server emits:
  - "new_detection": { timestamp, detected_plate, corrected_plate, location, confidence, evidence_path }
  - "detection_miss": { timestamp, location, reason }
- Client renders:
  - Adds detection cards to the feed for successful hits.
  - Displays miss notifications for stations with no footage.
  - Shows evidence images via static route "/evidence/<filename>".

**Updated** Enhanced with comprehensive miss event handling for complete tracking visibility.

```mermaid
sequenceDiagram
participant Client as "Browser Client"
participant Server as "Flask App"
participant Tracker as "Tracker Engine"
Client->>Server : "emit 'start_tracking' {target_plate}"
Server-->>Client : "emit 'tracking_started' {target_plate}"
loop For each station
Tracker->>Tracker : "scan station images"
alt Detection found
Tracker-->>Server : "emit 'new_detection' {hit}"
Server-->>Client : "emit 'new_detection' {hit}"
else No detection found
Tracker-->>Server : "emit 'detection_miss' {miss}"
Server-->>Client : "emit 'detection_miss' {miss}"
end
end
Server-->>Client : "emit 'tracking_complete'"
```

**Diagram sources**
- [src/app.py](file://src/app.py#L163-L201)
- [src/tracker.py](file://src/tracker.py#L117-L132)
- [templates/index.html](file://templates/index.html#L361-L472)

**Section sources**
- [src/app.py](file://src/app.py#L163-L201)
- [src/tracker.py](file://src/tracker.py#L117-L132)
- [templates/index.html](file://templates/index.html#L361-L472)

### Bidirectional Communication Protocol
- Request:
  - Client: "start_tracking" with target plate.
- Response:
  - Server: "tracking_started" to acknowledge.
  - Server: "new_detection" for each confirmed hit.
  - Server: "detection_miss" for each station with no footage.
  - Server: "tracking_complete" on completion.
- Client actions:
  - Emits "start_tracking".
  - Subscribes to "tracking_started", "tracking_complete", "tracking_error", "new_detection", "detection_miss".
  - Renders detection cards for hits and miss notifications for empty stations.

**Updated** Enhanced with comprehensive miss event handling for complete tracking transparency.

```mermaid
flowchart TD
Start(["Client Action"]) --> EmitStart["Emit 'start_tracking' {target_plate}"]
EmitStart --> Ack["Receive 'tracking_started'"]
Ack --> Loop{"More stations?"}
Loop --> |Yes| CheckHit{"Hit found?"}
CheckHit --> |Yes| NewDet["Receive 'new_detection' {hit}"]
NewDet --> RenderHit["Render detection card"]
RenderHit --> Loop
CheckHit --> |No| Miss["Receive 'detection_miss' {miss}"]
Miss --> RenderMiss["Render miss notification"]
RenderMiss --> Loop
Loop --> |No| Complete["Receive 'tracking_complete'"]
Complete --> End(["Done"])
```

**Diagram sources**
- [src/app.py](file://src/app.py#L163-L201)
- [templates/index.html](file://templates/index.html#L361-L472)

**Section sources**
- [src/app.py](file://src/app.py#L163-L201)
- [templates/index.html](file://templates/index.html#L361-L472)

### Database Logging and Evidence Collection
- When a detection is confirmed:
  - The tracker engine logs the event to SQLite using the database module with ISO format timestamps.
  - An evidence image is copied to the evidence directory and served via "/evidence/<filename>".
  - The server emits "new_detection" to all clients.
- For stations with no detection:
  - The tracker engine emits "detection_miss" events with ISO format timestamps.
  - These miss events provide complete visibility of the tracking process.
- The database schema includes indexes for efficient queries by timestamp and corrected plate.

**Updated** Enhanced with comprehensive miss event logging and ISO timestamp management.

```mermaid
sequenceDiagram
participant Tracker as "Tracker Engine"
participant DB as "Database Module"
participant Server as "Flask App"
participant Client as "Client"
Tracker->>DB : "log_detection(db_path, detected_plate, location, ...)"
Tracker->>Tracker : "copy evidence image to 'evidence/'"
Tracker-->>Server : "emit 'new_detection' {hit}"
Server-->>Client : "emit 'new_detection' {hit}"
alt No detection found
Tracker-->>Server : "emit 'detection_miss' {miss}"
Server-->>Client : "emit 'detection_miss' {miss}"
end
```

**Diagram sources**
- [src/tracker.py](file://src/tracker.py#L82-L132)
- [src/database.py](file://src/database.py#L77-L177)
- [src/app.py](file://src/app.py#L153-L161)

**Section sources**
- [src/tracker.py](file://src/tracker.py#L82-L132)
- [src/database.py](file://src/database.py#L77-L177)
- [src/app.py](file://src/app.py#L153-L161)

### Integration with Flask Application Factory Pattern
- The Flask app is created via a factory function that:
  - Loads configuration from YAML.
  - Enables CORS.
  - Initializes SocketIO with threading async mode and logging toggled by debug flag.
  - Defines static routes for evidence and station media.
  - Exposes HTTP endpoints for status and demo reset.
  - Registers SocketIO event handlers for connection, ping, detection events, and tracking orchestration.
- Enhanced event broadcasting ensures comprehensive tracking outcome coverage.

**Updated** Enhanced with comprehensive event broadcasting for all tracking outcomes.

```mermaid
classDiagram
class FlaskAppFactory {
+create_app() Flask, SocketIO
+main() void
}
class SocketIOHandlers {
+on_connect()
+on_disconnect()
+on_ping(data)
+on_detection(data)
+on_start_tracking(data)
}
class TrackerEngine {
+scan_for_target(target_plate, socketio, ...)
}
class DatabaseModule {
+init_database()
+log_detection(...)
+get_recent_detections(...)
+get_detections_by_plate(...)
}
FlaskAppFactory --> SocketIOHandlers : "registers"
SocketIOHandlers --> TrackerEngine : "invokes"
TrackerEngine --> DatabaseModule : "logs detections"
```

**Diagram sources**
- [src/app.py](file://src/app.py#L24-L202)
- [src/tracker.py](file://src/tracker.py#L30-L132)
- [src/database.py](file://src/database.py#L23-L177)

**Section sources**
- [src/app.py](file://src/app.py#L24-L202)
- [config.yaml](file://config.yaml#L14-L16)

### Client Implementation Guidelines
- Browser integration:
  - Include the SocketIO client library and connect to the server.
  - Subscribe to "connected", "tracking_started", "tracking_complete", "tracking_error", "new_detection", and "detection_miss".
  - Render detection cards with timestamp, plate, location, and evidence image for successful hits.
  - Display miss notifications with reason for stations with no footage.
- Mobile compatibility:
  - Use the same SocketIO client; ensure CORS is enabled for cross-origin access.
  - Handle connection status UI updates and retry logic gracefully.
  - Both detection and miss events should be handled for comprehensive tracking visibility.
- Static asset serving:
  - Evidence images are served under "/evidence/<filename>".
  - Station media is served under "/stations/<filename>".

**Updated** Enhanced with comprehensive miss event handling for complete tracking transparency.

**Section sources**
- [templates/index.html](file://templates/index.html#L322-L525)
- [src/app.py](file://src/app.py#L51-L63)

## Dependency Analysis
- The Flask app depends on:
  - Configuration loader for runtime settings.
  - Tracker engine for detection orchestration.
  - Database module for persistence.
- The tracker engine depends on:
  - Database module for logging.
  - Configuration for database path resolution.
- The client depends on:
  - SocketIO client library.
  - Static routes for evidence and station media.

```mermaid
graph LR
App["src/app.py"] --> Tracker["src/tracker.py"]
App --> DB["src/database.py"]
App --> Config["config.yaml"]
Tracker --> DB
Client["templates/index.html"] --> App
```

**Diagram sources**
- [src/app.py](file://src/app.py#L20-L21)
- [src/tracker.py](file://src/tracker.py#L8-L41)
- [src/database.py](file://src/database.py#L14-L20)
- [templates/index.html](file://templates/index.html#L7-L324)

**Section sources**
- [src/app.py](file://src/app.py#L20-L21)
- [src/tracker.py](file://src/tracker.py#L8-L41)
- [src/database.py](file://src/database.py#L14-L20)
- [templates/index.html](file://templates/index.html#L7-L324)

## Performance Considerations
- Threading model:
  - SocketIO configured with threading async mode to handle concurrent clients and background scans.
- Background scanning:
  - Tracking runs in a dedicated thread to avoid blocking the main event loop.
- Rate limiting:
  - Simulated processing delay between stations to emulate realistic throughput.
- Client-side rendering:
  - Limits the number of displayed detection cards and miss notifications to keep UI responsive.
- Database indexing:
  - Indexes on timestamp and corrected plate improve query performance for analytics.
- Comprehensive event broadcasting:
  - Both detection and miss events are efficiently broadcast to maintain system responsiveness.

**Updated** Enhanced with comprehensive event broadcasting considerations.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and remedies:
- Port conflicts:
  - The server runs on port 5001; ensure no other process occupies it.
- CORS errors:
  - CORS is enabled for all origins; verify client origin policies.
- Connection drops:
  - Monitor "disconnect" events and implement reconnection logic in the client.
- Tracking failures:
  - Inspect "tracking_error" events emitted by the server.
- Database initialization:
  - Verify SQLite schema and indexes are created during startup.
- Event handling issues:
  - Ensure client subscribes to both "new_detection" and "detection_miss" events.
  - Verify ISO timestamp format compatibility across all components.

**Updated** Enhanced with comprehensive event handling troubleshooting.

**Section sources**
- [server.log](file://server.log#L25-L26)
- [src/app.py](file://src/app.py#L39-L49)
- [src/app.py](file://src/app.py#L135-L138)
- [src/database.py](file://src/database.py#L47-L68)

## Conclusion
The NEXUS real-time communication system leverages Flask and SocketIO to deliver an event-driven, asynchronous pipeline for license plate tracking across a simulated metro network. The enhanced system now provides comprehensive event broadcasting covering both successful detections and miss events, ensuring complete tracking transparency. Clients receive live updates for all tracking outcomes, control tracking, and access evidence images, while the server orchestrates background scans, persists detections with ISO timestamps, and manages connection state. The architecture is designed for reliability, scalability via threading, and straightforward client integration across browsers and mobile devices with comprehensive event coverage.

**Updated** Enhanced with comprehensive event broadcasting and ISO timestamp management.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Appendix A: Configuration Reference
- Server host and port are configurable.
- SQLite database path and RTO database path are configurable.
- Fuzzy matching threshold influences detection sensitivity.
- ISO format timestamp support ensures consistent time representation across all components.

**Updated** Enhanced with ISO timestamp configuration considerations.

**Section sources**
- [config.yaml](file://config.yaml#L14-L20)

### Appendix B: Event Reference
- Control events:
  - "start_tracking": { target_plate }
- Status events:
  - "tracking_started": { target_plate }
  - "tracking_complete": { target_plate, hits_found }
  - "tracking_error": { target_plate, error }
- Data events:
  - "new_detection": { timestamp, detected_plate, corrected_plate, location, confidence, evidence_path }
  - "detection_miss": { timestamp, location, reason }

**Updated** Enhanced with comprehensive miss event coverage.

**Section sources**
- [src/app.py](file://src/app.py#L163-L201)
- [src/tracker.py](file://src/tracker.py#L117-L132)

### Appendix C: Client Integration Checklist
- Include SocketIO client library.
- Subscribe to connection and tracking events including both detection and miss events.
- Render detection cards with evidence images for successful hits.
- Display miss notifications with reasons for empty stations.
- Implement reset/demo cleanup via HTTP endpoint.
- Test across browsers and mobile networks with comprehensive event handling.

**Updated** Enhanced with comprehensive event handling requirements.

**Section sources**
- [templates/index.html](file://templates/index.html#L322-L525)
- [src/app.py](file://src/app.py#L85-L127)