# Data Management

<cite>
**Referenced Files in This Document**
- [database.py](file://src/database.py)
- [app.py](file://src/app.py)
- [tracker.py](file://src/tracker.py)
- [config.yaml](file://config.yaml)
- [index.html](file://templates/index.html)
- [rto_database.json](file://rto_database.json)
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
This document provides comprehensive data model documentation for the NEXUS data management system. It details the entity relationships among detection records, evidence images, and vehicle registration data, defines field semantics and constraints, explains the SQLite schema design with primary keys and indexes, and documents data access patterns, lifecycle management, security considerations, and migration/backup strategies.

## Project Structure
The NEXUS system organizes data across:
- SQLite database for detection logs
- Evidence image storage under a dedicated folder
- Mock RTO registration database in JSON format
- Configuration-driven paths and thresholds

```mermaid
graph TB
subgraph "Application"
APP["src/app.py"]
DBMOD["src/database.py"]
TRK["src/tracker.py"]
CFG["config.yaml"]
TPL["templates/index.html"]
end
subgraph "Data Storage"
SQLITE["logs/nexus_logs.db"]
EVIDENCE["evidence/"]
RTOJSON["rto_database.json"]
end
APP --> DBMOD
APP --> TRK
TRK --> DBMOD
TRK --> EVIDENCE
APP --> SQLITE
APP --> EVIDENCE
APP --> RTOJSON
CFG --> APP
CFG --> DBMOD
```

**Diagram sources**
- [app.py](file://src/app.py#L20-L21)
- [database.py](file://src/database.py#L23-L74)
- [tracker.py](file://src/tracker.py#L30-L105)
- [config.yaml](file://config.yaml#L4-L20)

**Section sources**
- [PROJECT.md](file://PROJECT.md#L68-L94)
- [config.yaml](file://config.yaml#L4-L20)

## Core Components
- SQLite detection log table: stores detection events with timestamps, plate identifiers, location, confidence, and evidence image path.
- Evidence image storage: organized by copying matched frames into a timestamped filename structure.
- Mock RTO registration database: JSON-based lookup for owner and vehicle details keyed by plate number.
- Configuration: centralizes paths, thresholds, and server settings.

Key responsibilities:
- Database module initializes schema, indexes, and exposes CRUD-like operations.
- Tracker module orchestrates detection simulation, evidence capture, and database logging.
- Application module exposes APIs for status, reset, and real-time streaming of detections.

**Section sources**
- [database.py](file://src/database.py#L23-L176)
- [tracker.py](file://src/tracker.py#L30-L105)
- [app.py](file://src/app.py#L24-L202)
- [config.yaml](file://config.yaml#L4-L20)

## Architecture Overview
The data flow begins at the tracker, which scans station images, identifies target plates, copies evidence, logs detections, and emits real-time updates. The application serves the dashboard, exposes REST endpoints, and streams events to clients.

```mermaid
sequenceDiagram
participant Client as "Browser Client"
participant App as "src/app.py"
participant Tracker as "src/tracker.py"
participant DB as "src/database.py"
participant FS as "Filesystem"
participant RTO as "rto_database.json"
Client->>App : "POST /api/reset"
App->>FS : "Delete evidence files"
App->>DB : "DELETE FROM detections"
App-->>Client : "Reset status"
Client->>App : "SocketIO start_tracking({target_plate})"
App->>Tracker : "scan_for_target(...)"
Tracker->>FS : "Read station images"
Tracker->>Tracker : "Match target plate"
Tracker->>FS : "Copy to evidence/"
Tracker->>DB : "INSERT INTO detections"
Tracker-->>App : "Emit new_detection"
App-->>Client : "new_detection event"
Client->>App : "GET /api/status"
App-->>Client : "System status JSON"
```

**Diagram sources**
- [app.py](file://src/app.py#L85-L127)
- [app.py](file://src/app.py#L163-L201)
- [tracker.py](file://src/tracker.py#L30-L105)
- [database.py](file://src/database.py#L77-L116)

## Detailed Component Analysis

### SQLite Schema: Detections Table
The detections table captures each detection event with the following fields:
- id: INTEGER PRIMARY KEY AUTOINCREMENT
- timestamp: TEXT NOT NULL
- detected_plate: TEXT NOT NULL
- corrected_plate: TEXT (nullable)
- location: TEXT NOT NULL
- image_path: TEXT (nullable)
- confidence: REAL (nullable)
- created_at: TEXT DEFAULT CURRENT_TIMESTAMP

Indexes:
- idx_timestamp: on timestamp for fast chronological queries
- idx_plate: on corrected_plate for efficient plate lookups

Constraints and defaults:
- NOT NULL constraints on timestamp, detected_plate, and location
- DEFAULT CURRENT_TIMESTAMP on created_at
- nullable fields allow partial data during ingestion

Data types and constraints summary:
- id: integer, primary key, autoincrement
- timestamp: text (ISO format string)
- detected_plate: text
- corrected_plate: text
- location: text
- image_path: text
- confidence: real (float)
- created_at: text (default timestamp)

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
- [database.py](file://src/database.py#L47-L57)

**Section sources**
- [database.py](file://src/database.py#L23-L74)
- [database.py](file://src/database.py#L77-L170)

### Evidence Image Storage Organization
Evidence images are copied into the evidence directory with a structured filename pattern derived from the timestamp, target plate, station name, and original filename. The application serves these images via a static route, returning the relative path to the client for rendering.

Key behaviors:
- Timestamped filenames ensure uniqueness and chronological ordering
- Relative paths are used for portability across environments
- Static route mapping allows direct image retrieval

**Section sources**
- [tracker.py](file://src/tracker.py#L59-L68)
- [tracker.py](file://src/tracker.py#L67-L68)
- [app.py](file://src/app.py#L51-L63)

### Mock RTO Registration Database
The mock RTO database is a JSON file containing:
- metadata: database name, state, RTO office, code, last updated, total records, and version
- plates: array of valid plate numbers
- vehicles: object keyed by plate number with owner and vehicle details

Data access patterns:
- Lookup by plate number for owner information
- Validation against plates array for known registrations

**Section sources**
- [rto_database.json](file://rto_database.json#L1-L215)
- [config.yaml](file://config.yaml#L8-L9)

### Data Access Patterns
- Initialization: Database creation and indexing occur on startup or demand.
- Logging: Detection insertion with optional corrected plate, confidence, and image path.
- Retrieval: Recent detections ordered by timestamp; plate-based lookups support both detected and corrected plate values.
- Reset: Clears detections and removes evidence files for demo purging.

```mermaid
flowchart TD
Start(["Access Pattern"]) --> Init["Initialize Database"]
Init --> Log["Log Detection"]
Init --> QueryRecent["Query Recent Detections"]
Init --> QueryPlate["Query by Plate Number"]
Init --> Reset["Reset Demo"]
Log --> EvidenceCopy["Copy Evidence Image"]
Log --> InsertDB["INSERT INTO detections"]
QueryRecent --> OrderByTS["ORDER BY timestamp DESC"]
QueryPlate --> MatchBoth["WHERE corrected_plate=? OR detected_plate=?"]
Reset --> DeleteRecords["DELETE FROM detections"]
Reset --> RemoveFiles["Remove evidence files"]
```

**Diagram sources**
- [database.py](file://src/database.py#L23-L74)
- [database.py](file://src/database.py#L77-L170)
- [app.py](file://src/app.py#L85-L127)

**Section sources**
- [database.py](file://src/database.py#L77-L170)
- [app.py](file://src/app.py#L85-L127)

### Entity Relationships
- Detections table: primary entity storing detection events
- Evidence images: external artifacts referenced by image_path
- RTO vehicles: external registration data referenced by plate number

Relationships:
- One-to-many: one plate number can appear in multiple detections
- One-to-one: each detection references one evidence image (when applicable)
- Zero-to-one: owner information lookup depends on plate presence in RTO database

```mermaid
erDiagram
DETECTIONS ||--o{ EVIDENCE : "image_path"
DETECTIONS ||--o{ RTO_VEHICLES : "plate_number"
```

**Diagram sources**
- [database.py](file://src/database.py#L47-L57)
- [rto_database.json](file://rto_database.json#L37-L214)

**Section sources**
- [database.py](file://src/database.py#L47-L57)
- [rto_database.json](file://rto_database.json#L37-L214)

## Dependency Analysis
- app.py depends on database.py for initialization and configuration loading, and on tracker.py for forensic scanning.
- tracker.py depends on database.py for logging and on filesystem paths for evidence storage.
- database.py depends on configuration for database path resolution.
- index.html consumes real-time events and renders detection cards.

```mermaid
graph LR
APP["app.py"] --> DBMOD["database.py"]
APP --> TRK["tracker.py"]
TRK --> DBMOD
APP --> CFG["config.yaml"]
DBMOD --> CFG
APP --> TPL["index.html"]
```

**Diagram sources**
- [app.py](file://src/app.py#L20-L21)
- [database.py](file://src/database.py#L14-L20)
- [tracker.py](file://src/tracker.py#L8)

**Section sources**
- [app.py](file://src/app.py#L20-L21)
- [database.py](file://src/database.py#L14-L20)
- [tracker.py](file://src/tracker.py#L8)

## Performance Considerations
- Indexes: timestamp and corrected_plate indexes optimize chronological queries and plate lookups.
- Query limits: recent detection retrieval uses a LIMIT clause to cap result set size.
- File I/O: Evidence copying occurs synchronously during detection; consider asynchronous processing for high throughput.
- Frontend pagination: The UI maintains a bounded number of detection items to control DOM growth.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Database path misconfiguration: Verify sqlite_db_path in config.yaml resolves to a writable location.
- Evidence path errors: Ensure evidence directory exists and is served via the static route.
- Reset failures: Confirm DELETE permissions on the detections table and file deletion rights for the evidence directory.
- SocketIO connectivity: Check CORS settings and network accessibility for WebSocket connections.

**Section sources**
- [config.yaml](file://config.yaml#L11-L12)
- [app.py](file://src/app.py#L51-L63)
- [app.py](file://src/app.py#L85-L127)

## Conclusion
The NEXUS data management system centers on a compact SQLite schema for detection logs, a straightforward evidence storage model, and a mock RTO database for owner lookups. The design emphasizes simplicity, portability, and real-time responsiveness suitable for demonstration and forensic tracking scenarios.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Field Definitions and Constraints
- detection_id: integer, primary key, autoincrement
- timestamp: text (ISO format), not null
- detected_plate: text, not null
- corrected_plate: text (nullable)
- station_location: text, not null
- confidence_score: real (nullable)
- image_path: text (nullable)
- created_at: text (default timestamp)

**Section sources**
- [database.py](file://src/database.py#L47-L57)

### Data Lifecycle Management
- Automatic cleanup: Reset endpoint clears detections and removes evidence files.
- Retention policy: Not implemented; consider adding TTL-based cleanup or periodic maintenance scripts.
- Evidence storage: Organized by timestamped filenames; ensure rotation and archival for long-running deployments.

**Section sources**
- [app.py](file://src/app.py#L85-L127)
- [tracker.py](file://src/tracker.py#L59-L68)

### Security Considerations
- Forensic evidence handling: Store evidence in a controlled directory with restricted access; serve via controlled routes.
- Access control: Implement authentication and authorization for administrative endpoints.
- Data integrity: Use transactions for logging to prevent partial writes; validate inputs before insertion.
- Transport security: Use HTTPS in production; restrict CORS appropriately.

[No sources needed since this section provides general guidance]

### Migration Strategies and Backup Procedures
- Migration: For schema changes, add ALTER TABLE statements with data preservation steps; test with a backup copy.
- Backup: Periodically archive logs/nexus_logs.db and rto_database.json; maintain offsite copies.
- Rollback: Keep previous versions of the database and evidence directories; restore from backups after failed updates.

[No sources needed since this section provides general guidance]