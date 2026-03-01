# Database Layer

<cite>
**Referenced Files in This Document**
- [src/database.py](file://src/database.py)
- [src/app.py](file://src/app.py)
- [src/tracker.py](file://src/tracker.py)
- [config.yaml](file://config.yaml)
- [PROJECT.md](file://PROJECT.md)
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
This document describes the NEXUS database layer architecture focused on SQLite-backed detection logging. It explains the schema design, indexing strategies, configuration-driven initialization, connection management patterns, and repository-style abstractions for CRUD operations. It also documents the data model for detection records, integration with the tracking engine for real-time logging, and the evidence management system for forensic data persistence. Practical SQL patterns, parameterized statements, and transaction handling are covered alongside performance considerations for large-scale logging, memory usage optimization, and concurrent access patterns.

## Project Structure
The database layer is implemented in a dedicated module and integrated with the Flask application and the tracking engine. Configuration is loaded from a YAML file and consumed by both the database initializer and the application server.

```mermaid
graph TB
subgraph "Application"
APP["src/app.py"]
TRACKER["src/tracker.py"]
end
subgraph "Database Layer"
DBMOD["src/database.py"]
CFG["config.yaml"]
end
subgraph "Data"
DBFILE["logs/nexus_logs.db"]
EVIDENCE["evidence/"]
STATIONS["input_stations/"]
RTODB["rto_database.json"]
end
APP --> DBMOD
APP --> TRACKER
TRACKER --> DBMOD
DBMOD --> CFG
DBMOD --> DBFILE
TRACKER --> EVIDENCE
TRACKER --> STATIONS
APP --> EVIDENCE
APP --> STATIONS
APP --> RTODB
```

**Diagram sources**
- [src/app.py](file://src/app.py#L20-L21)
- [src/database.py](file://src/database.py#L14-L21)
- [src/tracker.py](file://src/tracker.py#L30-L41)
- [config.yaml](file://config.yaml#L11-L12)

**Section sources**
- [src/database.py](file://src/database.py#L1-L177)
- [src/app.py](file://src/app.py#L1-L250)
- [src/tracker.py](file://src/tracker.py#L1-L106)
- [config.yaml](file://config.yaml#L1-L21)
- [PROJECT.md](file://PROJECT.md#L68-L118)

## Core Components
- Database module: Provides configuration loading, database initialization, and CRUD operations for detection logging.
- Application server: Initializes the database at startup, exposes API endpoints, and integrates with the tracking engine.
- Tracking engine: Scans station media, performs simulated inference, logs detections, and emits real-time updates.

Key responsibilities:
- Schema creation and indexing for fast retrieval.
- Parameterized inserts and selects to prevent injection and ensure correctness.
- Row factory usage for structured result access.
- Demo reset functionality that clears logs and evidence.

**Section sources**
- [src/database.py](file://src/database.py#L14-L177)
- [src/app.py](file://src/app.py#L205-L245)
- [src/tracker.py](file://src/tracker.py#L30-L106)

## Architecture Overview
The database layer follows a repository-like abstraction over SQLite:
- Centralized initialization ensures the schema and indexes are created once.
- Functions encapsulate CRUD operations with explicit parameterization.
- The application server and tracking engine depend on the database module for persistence.

```mermaid
graph TB
INIT["init_database()<br/>CREATE TABLE + INDEXES"] --> DB["detections table"]
LOG["log_detection()<br/>INSERT (parameterized)"] --> DB
RECENT["get_recent_detections()<br/>SELECT ORDER BY DESC LIMIT"] --> DB
PLATE["get_detections_by_plate()<br/>WHERE corrected_plate OR detected_plate"] --> DB
APPINIT["App Startup<br/>init_database()"] --> INIT
TRACK["Tracker<br/>scan_for_target()"] --> LOG
SOCKET["SocketIO Events<br/>broadcast detection"] --> APPINIT
```

**Diagram sources**
- [src/database.py](file://src/database.py#L23-L74)
- [src/database.py](file://src/database.py#L77-L116)
- [src/database.py](file://src/database.py#L119-L143)
- [src/database.py](file://src/database.py#L146-L170)
- [src/app.py](file://src/app.py#L212-L214)
- [src/tracker.py](file://src/tracker.py#L83-L91)

## Detailed Component Analysis

### Database Module
The module centralizes SQLite operations:
- Configuration loading from YAML.
- Database initialization with table creation and indexes.
- Insertion of detection records with parameterized statements.
- Retrieval of recent and plate-specific detections using ordered queries and row factories.

```mermaid
classDiagram
class DatabaseModule {
+load_config(config_path) dict
+init_database(config_path) str
+log_detection(db_path, detected_plate, location, corrected_plate, image_path, confidence, timestamp) int
+get_recent_detections(db_path, limit) Dict[]
+get_detections_by_plate(db_path, plate_number) Dict[]
}
```

**Diagram sources**
- [src/database.py](file://src/database.py#L14-L177)

Implementation highlights:
- Configuration resolution uses project-relative paths derived from the module’s parent directory.
- Initialization creates the detections table and two indexes: one on timestamp and another on corrected_plate to accelerate common queries.
- Parameterized SQL statements protect against injection and ensure type safety.
- Row factory enables dictionary-like access to rows.

**Section sources**
- [src/database.py](file://src/database.py#L14-L21)
- [src/database.py](file://src/database.py#L23-L74)
- [src/database.py](file://src/database.py#L77-L116)
- [src/database.py](file://src/database.py#L119-L170)

### Application Server Integration
The Flask application initializes the database at startup and integrates with the tracking engine:
- Database path is resolved from configuration and passed to the tracker.
- API endpoints expose system status and a demo reset that clears the detections table and removes evidence images.
- Real-time updates are broadcast via SocketIO when detections occur.

```mermaid
sequenceDiagram
participant Client as "Browser"
participant App as "Flask App"
participant Tracker as "Tracker"
participant DB as "Database Module"
Client->>App : "GET /api/status"
App-->>Client : "System status JSON"
Client->>App : "POST /api/reset"
App->>App : "Connect to DB and DELETE FROM detections"
App->>App : "Remove evidence files"
App-->>Client : "Reset confirmation"
Client->>App : "SocketIO start_tracking(target_plate)"
App->>Tracker : "scan_for_target(...)"
Tracker->>DB : "log_detection(...)"
DB-->>Tracker : "Record ID"
Tracker-->>App : "Detections list"
App-->>Client : "tracking_complete"
```

**Diagram sources**
- [src/app.py](file://src/app.py#L72-L83)
- [src/app.py](file://src/app.py#L85-L126)
- [src/app.py](file://src/app.py#L163-L200)
- [src/tracker.py](file://src/tracker.py#L83-L91)
- [src/database.py](file://src/database.py#L77-L116)

**Section sources**
- [src/app.py](file://src/app.py#L205-L245)
- [src/app.py](file://src/app.py#L85-L126)
- [src/app.py](file://src/app.py#L163-L200)
- [src/tracker.py](file://src/tracker.py#L30-L106)

### Tracking Engine Integration
The tracker coordinates scanning, inference simulation, evidence copying, and database logging:
- Resolves database path from configuration.
- Iterates station folders and images, applies a sniper rule to limit one hit per station.
- Copies matched images to the evidence directory and stores a web-accessible path.
- Logs detection metadata and emits real-time updates.

```mermaid
flowchart TD
Start(["Start scan_for_target"]) --> ResolvePaths["Resolve paths and load config"]
ResolvePaths --> IterateStations["Iterate stations and images"]
IterateStations --> Infer["Simulate inference"]
Infer --> |Match| CopyEvidence["Copy to evidence/ and build web path"]
CopyEvidence --> LogDB["log_detection(...)"]
LogDB --> Emit["Emit 'new_detection' via SocketIO"]
Emit --> SniperRule{"Break inner loop?"}
SniperRule --> |Yes| NextStation["Next station"]
NextStation --> IterateStations
SniperRule --> |No| IterateStations
IterateStations --> Done(["Return detections"])
```

**Diagram sources**
- [src/tracker.py](file://src/tracker.py#L30-L106)
- [src/database.py](file://src/database.py#L77-L116)

**Section sources**
- [src/tracker.py](file://src/tracker.py#L30-L106)

### Data Model for Detection Records
The detections table captures essential forensic metadata:

```mermaid
erDiagram
DETECTIONS {
integer id PK
text timestamp
text detected_plate
text corrected_plate
text location
text image_path
float confidence
text created_at
}
```

- Timestamp: ISO format string representing detection time.
- Detected plate: Raw OCR result.
- Corrected plate: Fuzzy-corrected variant for matching.
- Location: Metro station identifier.
- Image path: Web-accessible path to the evidence image.
- Confidence: Detection score.
- Created at: Automatic timestamp of record insertion.

Indexes:
- idx_timestamp: Accelerates chronological queries.
- idx_plate: Accelerates plate-based lookups.

**Diagram sources**
- [src/database.py](file://src/database.py#L47-L68)

**Section sources**
- [src/database.py](file://src/database.py#L47-L68)
- [PROJECT.md](file://PROJECT.md#L200-L213)

### Configuration Loading from YAML
Configuration is loaded from a YAML file located at the project root. The database module resolves the absolute path relative to the module’s parent directory, ensuring consistent behavior regardless of working directory.

- Keys used by the database layer:
  - sqlite_db_path: Path to the SQLite database file.
- Keys used by the application:
  - server_host, server_port, rto_database_path, fuzzy_match_threshold.

**Section sources**
- [src/database.py](file://src/database.py#L14-L21)
- [config.yaml](file://config.yaml#L11-L20)

### Connection Management Patterns
- Each function opens and closes its own connection, keeping operations lightweight and avoiding global state.
- Row factory is set for retrieval functions to enable dictionary-like row access.
- Transactions are implicit per statement; commits are issued immediately after INSERT/DELETE operations.

Recommendations for future enhancements:
- Introduce connection pooling or a shared connection with explicit transaction boundaries for bulk operations.
- Wrap critical sequences (copy evidence + insert + emit) in a single transaction to maintain atomicity.

**Section sources**
- [src/database.py](file://src/database.py#L104-L114)
- [src/database.py](file://src/database.py#L130-L141)
- [src/database.py](file://src/database.py#L157-L168)

### Repository Pattern Implementation
The database module acts as a repository for detection records:
- Abstraction over SQLite: functions encapsulate schema and queries.
- CRUD operations:
  - Create: log_detection with parameterized INSERT.
  - Read: get_recent_detections and get_detections_by_plate.
- Extensibility: New queries can be added as needed while preserving existing APIs.

Bulk insertions:
- Current implementation performs single-row inserts per detection.
- For high-throughput scenarios, batch INSERT statements or executemany could reduce overhead.

**Section sources**
- [src/database.py](file://src/database.py#L77-L116)
- [src/database.py](file://src/database.py#L119-L170)

### Query Performance Optimizations
- Indexes:
  - idx_timestamp supports ORDER BY timestamp DESC queries.
  - idx_plate supports WHERE clauses on corrected_plate and detected_plate.
- Parameterized statements:
  - Prevent injection and leverage SQLite’s query plan caching.
- Limiting results:
  - get_recent_detections uses LIMIT to cap memory and CPU usage.

Future improvements:
- Composite indexes for frequent filter combinations (e.g., location + timestamp).
- Query result pagination for deep historical searches.

**Section sources**
- [src/database.py](file://src/database.py#L60-L68)
- [src/database.py](file://src/database.py#L134-L138)
- [src/database.py](file://src/database.py#L161-L165)

### SQL Query Patterns and Security
Representative patterns used in the module:
- Insertion with placeholders:
  - INSERT INTO detections (timestamp, detected_plate, corrected_plate, location, image_path, confidence) VALUES (?, ?, ?, ?, ?, ?)
- Recent detections:
  - SELECT * FROM detections ORDER BY timestamp DESC LIMIT ?
- Plate-based lookup:
  - SELECT * FROM detections WHERE corrected_plate = ? OR detected_plate = ? ORDER BY timestamp DESC

Security measures:
- All queries use parameterized bindings to prevent SQL injection.
- Timestamps are stored as ISO format strings to simplify ordering and parsing.

**Section sources**
- [src/database.py](file://src/database.py#L107-L110)
- [src/database.py](file://src/database.py#L134-L138)
- [src/database.py](file://src/database.py#L161-L165)

### Transaction Handling
Current behavior:
- Implicit transactions per statement; commit occurs immediately after INSERT/DELETE.
- No explicit BEGIN/COMMIT blocks are used.

Recommended patterns:
- For multi-step operations (copy evidence + insert + emit), wrap in a single transaction to ensure atomicity.
- Use rollback on exceptions to keep the system in a consistent state.

**Section sources**
- [src/database.py](file://src/database.py#L112-L114)
- [src/app.py](file://src/app.py#L97-L101)

### Database Maintenance Operations
- Initialization: Ensures schema and indexes exist.
- Demo reset: Clears detections and removes evidence images.
- Backup strategies:
  - Copy the database file for offline backups.
  - Use SQLite’s online backup API for live backups if needed.
- Cleanup procedures:
  - Remove old evidence images periodically.
  - Vacuum the database to reclaim space after large deletions.

**Section sources**
- [src/database.py](file://src/database.py#L23-L74)
- [src/app.py](file://src/app.py#L85-L126)

### Integration with Tracking Engine and Evidence Management
- The tracker builds a web-accessible path for evidence images and logs it to the database.
- The application serves evidence files via a static route, enabling direct browser access.
- The RTO database provides mock vehicle metadata for enrichment and reporting.

**Section sources**
- [src/tracker.py](file://src/tracker.py#L67-L89)
- [src/app.py](file://src/app.py#L51-L63)
- [rto_database.json](file://rto_database.json#L1-L215)

## Dependency Analysis
The database layer depends on configuration and is consumed by the application and tracker.

```mermaid
graph TB
CFG["config.yaml"] --> DBMOD["src/database.py"]
DBMOD --> APP["src/app.py"]
DBMOD --> TRACKER["src/tracker.py"]
APP --> TRACKER
```

**Diagram sources**
- [src/database.py](file://src/database.py#L14-L21)
- [src/app.py](file://src/app.py#L20-L21)
- [src/tracker.py](file://src/tracker.py#L8)

**Section sources**
- [src/database.py](file://src/database.py#L14-L21)
- [src/app.py](file://src/app.py#L20-L21)
- [src/tracker.py](file://src/tracker.py#L8)

## Performance Considerations
- Connection lifecycle: Opening and closing connections per operation keeps memory low but increases overhead. For high-frequency logging, consider connection reuse or batching.
- Index coverage: Ensure frequently filtered columns are indexed. Evaluate composite indexes for common WHERE patterns.
- Query limits: Always cap result sets to control memory usage.
- Disk I/O: Evidence image copying is synchronous; consider asynchronous I/O for large batches.
- Concurrency: SQLite’s default locking can serialize writes. For multi-threaded environments, ensure proper isolation and consider WAL mode for improved concurrency.
- Memory usage: Row factory enables efficient iteration; avoid loading entire result sets into memory when not necessary.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Database path misconfiguration:
  - Verify sqlite_db_path in config.yaml and ensure the logs directory exists.
- Permission errors:
  - Ensure the process has write permissions to the logs directory and evidence folder.
- Demo reset failures:
  - Confirm the database file exists and is accessible; check for locks held by other processes.
- UI image display mismatch:
  - Tracker emits image_path; ensure the frontend expects the same field name.

**Section sources**
- [config.yaml](file://config.yaml#L11-L12)
- [src/app.py](file://src/app.py#L85-L126)
- [src/tracker.py](file://src/tracker.py#L78-L89)
- [PROJECT.md](file://PROJECT.md#L265-L273)

## Conclusion
The NEXUS database layer provides a robust, configuration-driven SQLite backend for detection logging. Its schema and indexes are optimized for common queries, and parameterized statements ensure security. The repository-style module cleanly abstracts persistence, while the application and tracker integrate seamlessly for real-time logging and evidence management. Future enhancements can focus on transactional atomicity for multi-step operations, bulk insertions, and advanced indexing strategies for scale.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Appendix A: Configuration Reference
- sqlite_db_path: Path to the SQLite database file.
- server_host, server_port: Flask server binding.
- rto_database_path: Path to the mock RTO database JSON.
- fuzzy_match_threshold: Matching threshold for fuzzy corrections.

**Section sources**
- [config.yaml](file://config.yaml#L4-L20)

### Appendix B: Data Model Reference
- detections table columns and types.
- indexes created during initialization.

**Section sources**
- [src/database.py](file://src/database.py#L47-L68)
- [PROJECT.md](file://PROJECT.md#L200-L213)