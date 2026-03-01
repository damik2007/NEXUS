# API Reference

<cite>
**Referenced Files in This Document**
- [src/app.py](file://src/app.py)
- [src/tracker.py](file://src/tracker.py)
- [src/database.py](file://src/database.py)
- [templates/index.html](file://templates/index.html)
- [config.yaml](file://config.yaml)
- [PROJECT.md](file://PROJECT.md)
- [rto_database.json](file://rto_database.json)
- [start_nexus.sh](file://start_nexus.sh)
</cite>

## Update Summary
**Changes Made**
- Added comprehensive documentation for the new `/health` endpoint
- Updated HTTP Endpoints section with health check details
- Enhanced troubleshooting guide with health check validation
- Added monitoring use cases and automated deployment verification examples
- Updated project structure diagrams to reflect health endpoint integration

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
This document provides a comprehensive API reference for the NEXUS HTTP and WebSocket interfaces. It covers Flask routes for system status, demo reset, health monitoring, and static file serving for evidence and station images. The system includes SocketIO event handling for real-time detection tracking, with essential monitoring capabilities for automated deployment verification and system health validation.

## Project Structure
The NEXUS system consists of:
- A Flask application with SocketIO for HTTP and WebSocket communication
- A SQLite database for detection logs
- Static file serving for evidence and station media
- A dashboard UI that consumes WebSocket events and performs HTTP requests
- Health monitoring endpoint for automated deployment verification

```mermaid
graph TB
subgraph "NEXUS Server"
Flask["Flask App<br/>src/app.py"]
Tracker["Tracker Engine<br/>src/tracker.py"]
DB["SQLite Database<br/>src/database.py"]
Config["Configuration<br/>config.yaml"]
Health["Health Endpoint<br/>/health"]
end
subgraph "Static Assets"
Evidence["Evidence Images<br/>/evidence/<filename>"]
Stations["Station Media<br/>/stations/<filename>"]
end
subgraph "Client"
Browser["Dashboard UI<br/>templates/index.html"]
Monitoring["Monitoring Tools<br/>Health Checks"]
end
Browser --> |"HTTP GET /api/status"| Flask
Browser --> |"HTTP POST /api/reset"| Flask
Browser --> |"WS connect"| Flask
Browser --> |"WS emit start_tracking"| Flask
Monitoring --> |"HTTP GET /health"| Health
Flask --> |"WS emit new_detection"| Browser
Flask --> |"WS emit tracking_started / tracking_complete / tracking_error"| Browser
Flask --> |"HTTP GET /evidence/<filename>"| Evidence
Flask --> |"HTTP GET /stations/<filename>"| Stations
Flask --> |"Database ops"| DB
Flask --> |"Config load"| Config
Flask --> |"Tracker call"| Tracker
```

**Diagram sources**
- [src/app.py](file://src/app.py#L51-L245)
- [src/tracker.py](file://src/tracker.py#L30-L105)
- [src/database.py](file://src/database.py#L23-L176)
- [templates/index.html](file://templates/index.html#L322-L481)
- [config.yaml](file://config.yaml#L1-L21)
- [start_nexus.sh](file://start_nexus.sh#L21-L28)

**Section sources**
- [src/app.py](file://src/app.py#L24-L245)
- [config.yaml](file://config.yaml#L1-L21)

## Core Components
- HTTP Routes
  - GET /health: Health check endpoint for system monitoring and automated deployment verification
  - GET /api/status: Returns system status and configuration
  - POST /api/reset: Resets demo environment by clearing detections and evidence images
  - GET /evidence/<filename>: Serves evidence images
  - GET /stations/<filename>: Serves station images/videos
  - GET /: Serves the main dashboard
- WebSocket Events
  - Client emits: start_tracking, ping, detection_event
  - Server emits: connected, tracking_started, new_detection, tracking_complete, tracking_error, pong

**Section sources**
- [src/app.py](file://src/app.py#L51-L202)
- [templates/index.html](file://templates/index.html#L322-L481)

## Architecture Overview
The server initializes the database, loads configuration, and exposes HTTP endpoints and WebSocket channels. The health endpoint provides essential monitoring capabilities for automated deployment verification. The tracker engine scans station images and logs detections to the database while emitting real-time events to connected clients. The dashboard UI connects via WebSocket and performs HTTP requests for status and reset operations.

```mermaid
sequenceDiagram
participant Client as "Browser"
participant Monitoring as "Monitoring Tool"
participant Flask as "Flask App"
participant Tracker as "Tracker Engine"
participant DB as "SQLite Database"
Client->>Flask : GET /api/status
Flask-->>Client : 200 JSON {system,status,host,port,...}
Client->>Flask : POST /api/reset
Flask->>DB : DELETE detections
Flask-->>Client : 200 JSON {status,message,records_cleared,files_removed}
Monitoring->>Flask : GET /health
Flask-->>Monitoring : 200 JSON {status,server,version}
Client->>Flask : WS connect
Flask-->>Client : WS emit connected
Client->>Flask : WS emit start_tracking {target_plate}
Flask->>Tracker : scan_for_target(target_plate, simulate_detection=true)
Tracker->>DB : log_detection(...)
Tracker-->>Flask : results
Flask-->>Client : WS emit tracking_started {target_plate}
Flask-->>Client : WS emit new_detection {timestamp, detected_plate, corrected_plate, location, confidence, image_path}
Flask-->>Client : WS emit tracking_complete {target_plate, hits_found}
```

**Diagram sources**
- [src/app.py](file://src/app.py#L71-L127)
- [src/app.py](file://src/app.py#L163-L201)
- [src/tracker.py](file://src/tracker.py#L30-L105)
- [src/database.py](file://src/database.py#L77-L116)

## Detailed Component Analysis

### HTTP Endpoints

#### GET /health
- Purpose: Provides essential system monitoring capabilities for automated deployment verification
- Authentication: None
- Request headers: None
- Response body: JSON object containing health status information
- Status codes: 200 OK, 500 Internal Server Error (when server fails)

Response schema:
- status: string (always "NEXUS ONLINE" for healthy systems)
- server: string (identifies the server location)
- version: string (application version identifier)

Example response:
{
  "status": "NEXUS ONLINE",
  "server": "Hyderabad Police HQ",
  "version": "1.0"
}

**Section sources**
- [src/app.py](file://src/app.py#L71-L79)
- [start_nexus.sh](file://start_nexus.sh#L21-L28)

#### GET /api/status
- Purpose: Provide system status and configuration details
- Authentication: None
- Request headers: None
- Response body: JSON object containing system metadata and configuration
- Status codes: 200 OK

Response schema:
- system: string
- status: string
- host: string
- port: integer
- database: string
- rto_database: string
- fuzzy_threshold: number

Example response:
{
  "system": "NEXUS",
  "status": "operational",
  "host": "0.0.0.0",
  "port": 5001,
  "database": "logs/nexus_logs.db",
  "rto_database": "rto_database.json",
  "fuzzy_threshold": 0.6
}

**Section sources**
- [src/app.py](file://src/app.py#L81-L93)
- [config.yaml](file://config.yaml#L14-L21)

#### POST /api/reset
- Purpose: Reset the demo environment by clearing detection logs and evidence images
- Authentication: None
- Request body: JSON object (no body required)
- Response body: JSON object with operation result
- Status codes: 200 OK, 500 Internal Server Error

Success response schema:
- status: string
- message: string
- records_cleared: integer
- files_removed: integer

Error response schema:
- status: string
- message: string

Example success response:
{
  "status": "success",
  "message": "Demo environment purged.",
  "records_cleared": 0,
  "files_removed": 2
}

Example error response:
{
  "status": "error",
  "message": "Database connection failed"
}

**Section sources**
- [src/app.py](file://src/app.py#L95-L136)

#### GET /evidence/<filename>
- Purpose: Serve evidence images stored under the evidence directory
- Authentication: None
- URL parameters:
  - filename: path segment for the image file
- Response: Binary image data or 404 if not found
- Status codes: 200 OK, 404 Not Found

Notes:
- Supports common image formats (e.g., jpg, jpeg, png)
- Used by WebSocket clients to display detection evidence

**Section sources**
- [src/app.py](file://src/app.py#L51-L56)

#### GET /stations/<filename>
- Purpose: Serve station images/videos stored under the input_stations directory
- Authentication: None
- URL parameters:
  - filename: path segment for the media file
- Response: Binary media data or 404 if not found
- Status codes: 200 OK, 404 Not Found

Notes:
- Used by the dashboard to render station media previews
- Supports common image/video formats

**Section sources**
- [src/app.py](file://src/app.py#L58-L63)

#### GET /
- Purpose: Serve the main NEXUS dashboard
- Authentication: None
- Response: HTML page
- Status codes: 200 OK

Notes:
- The dashboard connects to the server via SocketIO and performs HTTP requests for status and reset

**Section sources**
- [src/app.py](file://src/app.py#L65-L69)

### WebSocket API

#### Connection Handling
- Client connects to the server via SocketIO
- Server responds with a connected event
- Disconnection is handled gracefully

Events:
- connect: Emitted when a client connects
- disconnect: Emitted when a client disconnects

**Section sources**
- [src/app.py](file://src/app.py#L138-L149)
- [templates/index.html](file://templates/index.html#L331-L340)

#### Message Formats

##### Client to Server

- Event: start_tracking
  - Payload schema:
    - target_plate: string (required)
  - Behavior:
    - Validates target_plate
    - Emits tracking_started
    - Starts background tracking scan
    - Emits tracking_complete or tracking_error upon completion

- Event: ping
  - Payload schema:
    - timestamp: number/string (required)
  - Behavior:
    - Responds with pong event containing the same timestamp and server marker

- Event: detection_event
  - Payload schema:
    - timestamp: string (required)
    - detected_plate: string (required)
    - corrected_plate: string (required)
    - location: string (required)
    - confidence: number (required)
    - image_path: string (required)
  - Behavior:
    - Handles real-time detection events from edge devices
    - Broadcasts detection to all connected clients

**Section sources**
- [src/app.py](file://src/app.py#L173-L210)
- [src/app.py](file://src/app.py#L150-L154)
- [src/app.py](file://src/app.py#L155-L172)
- [templates/index.html](file://templates/index.html#L424-L438)

##### Server to Client

- Event: connected
  - Payload schema:
    - message: string

- Event: tracking_started
  - Payload schema:
    - target_plate: string

- Event: new_detection
  - Payload schema:
    - timestamp: string (ISO format)
    - detected_plate: string
    - corrected_plate: string
    - location: string
    - confidence: number
    - image_path: string (relative path)

- Event: tracking_complete
  - Payload schema:
    - target_plate: string
    - hits_found: integer

- Event: tracking_error
  - Payload schema:
    - target_plate: string
    - error: string
    - message: string (alternative)

- Event: pong
  - Payload schema:
    - timestamp: number/string
    - server: string

**Section sources**
- [src/app.py](file://src/app.py#L138-L154)
- [src/app.py](file://src/app.py#L155-L210)
- [src/tracker.py](file://src/tracker.py#L72-L97)

#### Real-time Interaction Patterns

```mermaid
sequenceDiagram
participant Client as "Client"
participant Server as "Flask App"
participant Tracker as "Tracker Engine"
participant DB as "SQLite Database"
Client->>Server : WS emit start_tracking {target_plate}
Server->>Server : Validate target_plate
Server-->>Client : WS emit tracking_started {target_plate}
Server->>Tracker : scan_for_target(target_plate, simulate_detection=true)
loop For each station
Tracker->>DB : log_detection(...)
Tracker-->>Server : Emit new_detection {timestamp, detected_plate, corrected_plate, location, confidence, image_path}
Server-->>Client : WS emit new_detection
end
Server-->>Client : WS emit tracking_complete {target_plate, hits_found}
```

**Diagram sources**
- [src/app.py](file://src/app.py#L173-L210)
- [src/tracker.py](file://src/tracker.py#L30-L105)
- [src/database.py](file://src/database.py#L77-L116)

### Database Operations

#### Initialization
- Initializes SQLite database with detections table
- Creates indexes on timestamp and corrected_plate for performance

#### Logging Detections
- log_detection: Inserts a detection record with timestamp, plate numbers, location, image path, and confidence
- get_recent_detections: Retrieves recent detections ordered by timestamp
- get_detections_by_plate: Retrieves detections by corrected or detected plate number

**Section sources**
- [src/database.py](file://src/database.py#L23-L176)

### Client Implementation Guidelines

#### JavaScript (Browser)
- Use Socket.IO client library to connect and listen for events
- Use fetch API for HTTP requests to /api/status, /api/reset, and /health
- Example patterns:
  - Connect: io()
  - Listen: socket.on('new_detection', handler)
  - Send: socket.emit('start_tracking', {target_plate})
  - Health check: fetch('/health')

**Section sources**
- [templates/index.html](file://templates/index.html#L322-L481)

#### Python
- Use python-socketio client for WebSocket communication
- Use requests library for HTTP endpoints
- Example patterns:
  - Connect: sio = socketio.Client(); sio.connect(url)
  - Listen: @sio.event; def new_detection(data): ...
  - Send: sio.emit('start_tracking', {'target_plate': plate})
  - HTTP: requests.post(url, json={})
  - Health check: requests.get(url + '/health')

#### Node.js
- Use socket.io-client for WebSocket
- Use fetch or axios for HTTP
- Example patterns:
  - Connect: io('http://localhost:5001')
  - Listen: socket.on('tracking_started', handler)
  - Send: socket.emit('ping', {timestamp: Date.now()})
  - Health check: fetch('http://localhost:5001/health')

#### Android (Java/Kotlin)
- Use SocketIO Android client
- Use OkHttp or Retrofit for HTTP
- Example patterns:
  - Connect: IO.Options options = new IO.Options(); SocketIO socket = new SocketIO(url, options)
  - Listen: socket.on('tracking_complete', listener)
  - Send: socket.emit('start_tracking', payload)
  - Health check: OkHttpClient().newCall(Request.Builder().url(url + "/health").build())

#### iOS (Swift)
- Use SocketIO Swift client
- Use URLSession or Alamofire for HTTP
- Example patterns:
  - Connect: manager = SocketManager(socketURL: URL(string: "http://localhost:5001")!)
  - Listen: socket.on("new_detection") { data, ack in ... }
  - Send: socket.emit("start_tracking", ["target_plate": plate])
  - Health check: URLSession.shared.dataTask(with: URL(string: url + "/health")!)

## Dependency Analysis

```mermaid
graph LR
App["src/app.py"] --> Tracker["src/tracker.py"]
App --> DB["src/database.py"]
App --> Config["config.yaml"]
App --> Templates["templates/index.html"]
App --> Health["Health Endpoint"]
Tracker --> DB
Templates --> App
Health --> App
```

**Diagram sources**
- [src/app.py](file://src/app.py#L20-L21)
- [src/tracker.py](file://src/tracker.py#L8)
- [src/database.py](file://src/database.py#L14-L20)
- [templates/index.html](file://templates/index.html#L7)
- [start_nexus.sh](file://start_nexus.sh#L21-L28)

**Section sources**
- [src/app.py](file://src/app.py#L20-L21)
- [src/tracker.py](file://src/tracker.py#L8)
- [src/database.py](file://src/database.py#L14-L20)

## Performance Considerations
- Background processing: Tracking runs in a separate thread to avoid blocking the server
- Database indexing: Indexes on timestamp and corrected_plate improve query performance
- Evidence storage: Static file serving reduces server memory usage
- Rate limiting: No built-in rate limiting; consider adding throttling for start_tracking and reset endpoints in production deployments
- Health monitoring: The /health endpoint provides lightweight system status for monitoring without impacting performance

## Troubleshooting Guide
- Connection issues:
  - Verify server is running and accessible at configured host/port
  - Check CORS configuration allows connections from client origin
- Tracking errors:
  - Ensure target_plate is provided and non-empty
  - Check server logs for exceptions during tracking
- Reset failures:
  - Verify database path in config.yaml
  - Ensure evidence directory permissions allow file deletion
- WebSocket events not received:
  - Confirm client is listening for correct event names
  - Check browser console for SocketIO connection errors
- Health check failures:
  - Verify server is running and accessible at configured host/port
  - Check that /health endpoint responds with 200 status code
  - Monitor server logs for startup errors
  - Use curl or browser to test: `curl -s http://localhost:5001/health`

**Section sources**
- [src/app.py](file://src/app.py#L173-L210)
- [src/app.py](file://src/app.py#L95-L136)
- [templates/index.html](file://templates/index.html#L342-L364)
- [start_nexus.sh](file://start_nexus.sh#L21-L28)

## Conclusion
The NEXUS API provides a robust foundation for real-time vehicle tracking with clear HTTP endpoints, comprehensive SocketIO event system, and essential health monitoring capabilities. The addition of the /health endpoint enhances system observability and enables automated deployment verification. The design emphasizes offline operation, static asset serving, and asynchronous processing. For production use, consider adding authentication, rate limiting, and enhanced error handling.

## Appendices

### Versioning and Backwards Compatibility
- Current version: 1.0.0
- Backwards compatibility: Maintained for existing event names and payload structures
- Breaking changes: None anticipated for current feature set
- Health endpoint: New addition with stable response format

**Section sources**
- [rto_database.json](file://rto_database.json#L9-L10)

### Configuration Reference
- server_host: Host address for the Flask server
- server_port: Port number for the Flask server
- sqlite_db_path: Path to the SQLite database file
- rto_database_path: Path to the mock RTO database JSON
- fuzzy_match_threshold: Threshold for fuzzy license plate matching

**Section sources**
- [config.yaml](file://config.yaml#L14-L21)

### Health Monitoring Best Practices
- Automated deployment verification: Use curl or browser to validate server startup
- Load balancer health checks: Configure periodic /health endpoint polling
- Container orchestration: Integrate /health endpoint with Kubernetes readiness probes
- Monitoring dashboards: Track response time and status field for system health
- Alerting: Trigger alerts when /health endpoint becomes unavailable or returns non-200 status

**Section sources**
- [start_nexus.sh](file://start_nexus.sh#L21-L28)
- [src/app.py](file://src/app.py#L71-L79)