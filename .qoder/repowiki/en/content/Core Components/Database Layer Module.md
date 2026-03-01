# Database Layer Module

<cite>
**Referenced Files in This Document**
- [src/database.py](file://src/database.py)
- [src/app.py](file://src/app.py)
- [src/tracker.py](file://src/tracker.py)
- [config.yaml](file://config.yaml)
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
This document provides comprehensive data model documentation for the database layer module of the NEXUS system. It covers the SQLite schema design for detection logging, including table structures, field definitions, data types, primary keys, indexes, and constraints. It also documents data validation rules, business logic for detection records, query optimization strategies, database initialization procedures, connection management, transaction handling, data access patterns, caching strategies, performance considerations for large-scale detection logging, data lifecycle and retention policies, cleanup procedures, data security, backup strategies, and migration paths for schema changes.

## Project Structure
The database layer is implemented within the src/database.py module and integrates with the main application in src/app.py and the forensic tracking logic in src/tracker.py. Configuration is managed via config.yaml, while the RTO database reference is stored in rto_database.json.

```mermaid
graph TB
subgraph "Application Layer"
APP["src/app.py"]
TRK["src/tracker.py"]
end
subgraph "Database Layer"
DBMOD["src/database.py"]
CFG["config.yaml"]
RTODB["rto_database.json"]
end
subgraph "Storage"
SQLITE["SQLite Database<br/>logs/nexus_logs.db"]
end
APP --> DBMOD
TRK --> DBMOD
APP --> CFG
TRK --> CFG
DBMOD --> SQLITE
APP --> SQLITE
```

**Diagram sources**
- [src/app.py](file://src/app.py#L20-L21)
- [src/tracker.py](file://src/tracker.py#L8)
- [src/database.py](file://src/database.py#L34-L38)
- [config.yaml](file://config.yaml#L11-L12)
- [rto_database.json](file://rto_database.json#L1-L215)

**Section sources**
- [src/database.py](file://src/database.py#L1-L177)
- [src/app.py](file://src/app.py#L1-L250)
- [src/tracker.py](file://src/tracker.py#L1-L106)
- [config.yaml](file://config.yaml#L1-L21)
- [rto_database.json](file://rto_database.json#L1-L215)

## Core Components
- Database initialization and schema creation
- Detection logging and retrieval
- Indexes for performance optimization
- Configuration-driven database path resolution
- Integration with the main application and tracker

Key responsibilities:
- Initialize SQLite database and create the detections table with appropriate indexes
- Provide functions to log detections and query recent or plate-specific detections
- Manage database connections and transactions
- Support configuration-driven database path and server settings

**Section sources**
- [src/database.py](file://src/database.py#L23-L74)
- [src/database.py](file://src/database.py#L77-L116)
- [src/database.py](file://src/database.py#L119-L170)
- [src/app.py](file://src/app.py#L212-L214)
- [src/tracker.py](file://src/tracker.py#L40-L41)

## Architecture Overview
The database layer follows a straightforward architecture:
- Centralized initialization routine creates the schema and indexes
- Application and tracker modules depend on the database module for persistence
- Configuration drives database path and server behavior
- SQLite handles concurrency with per-operation connections and commits

```mermaid
sequenceDiagram
participant App as "src/app.py"
participant Tracker as "src/tracker.py"
participant DB as "src/database.py"
participant SQLite as "SQLite Engine"
App->>DB : init_database()
DB->>SQLite : CREATE TABLE detections
DB->>SQLite : CREATE INDEX idx_timestamp
DB->>SQLite : CREATE INDEX idx_plate
DB-->>App : Database path
Tracker->>DB : log_detection(...)
DB->>SQLite : INSERT INTO detections
SQLite-->>DB : lastrowid
DB-->>Tracker : record_id
App->>DB : get_recent_detections(limit)
DB->>SQLite : SELECT ... ORDER BY timestamp DESC LIMIT ?
SQLite-->>DB : Rows
DB-->>App : List[Dict]
App->>DB : get_detections_by_plate(plate)
DB->>SQLite : SELECT ... WHERE corrected_plate=? OR detected_plate=?
SQLite-->>DB : Rows
DB-->>App : List[Dict]
```

**Diagram sources**
- [src/database.py](file://src/database.py#L23-L74)
- [src/database.py](file://src/database.py#L77-L116)
- [src/database.py](file://src/database.py#L119-L170)
- [src/app.py](file://src/app.py#L212-L214)
- [src/tracker.py](file://src/tracker.py#L83-L91)

## Detailed Component Analysis

### SQLite Schema Design: detections Table
The detections table stores license plate detection events with the following structure:

- id: INTEGER PRIMARY KEY AUTOINCREMENT
  - Unique identifier for each detection record
- timestamp: TEXT NOT NULL
  - ISO format timestamp of the detection event
- detected_plate: TEXT NOT NULL
  - Raw license plate string detected by OCR
- corrected_plate: TEXT
  - Fuzzy-corrected license plate (nullable)
- location: TEXT NOT NULL
  - Metro station location identifier
- image_path: TEXT
  - Web-accessible path to the evidence image
- confidence: REAL
  - Detection confidence score (nullable)
- created_at: TEXT DEFAULT CURRENT_TIMESTAMP
  - Automatic timestamp when the record was inserted

Constraints and indexes:
- Primary key: id
- NOT NULL constraints on timestamp, detected_plate, and location
- DEFAULT CURRENT_TIMESTAMP on created_at
- Indexes:
  - idx_timestamp on timestamp for fast chronological queries
  - idx_plate on corrected_plate for efficient plate lookups

Data types:
- INTEGER: id, AUTOINCREMENT
- TEXT: timestamp, detected_plate, corrected_plate, location, image_path, created_at
- REAL: confidence

Validation rules:
- Non-empty timestamp and detected_plate
- Non-empty location
- Optional corrected_plate and confidence
- Optional image_path

Business logic for detection records:
- Timestamp defaults to current time if not provided
- Records are inserted with minimal validation
- Retrieval supports recent records and plate-based searches
- Plate search matches either corrected_plate or detected_plate

**Section sources**
- [src/database.py](file://src/database.py#L47-L58)
- [src/database.py](file://src/database.py#L60-L68)
- [src/database.py](file://src/database.py#L77-L116)
- [src/database.py](file://src/database.py#L119-L170)

### Database Initialization Procedures
Initialization ensures the database file and directory exist, creates the schema, and sets up indexes:

- Loads configuration from config.yaml
- Resolves absolute database path relative to project root
- Ensures logs directory exists
- Connects to SQLite and executes schema creation
- Creates indexes for timestamp and corrected_plate
- Commits and closes connection

Integration points:
- Called during application startup in main()
- Also callable directly for standalone usage

**Section sources**
- [src/database.py](file://src/database.py#L23-L74)
- [src/app.py](file://src/app.py#L212-L214)
- [config.yaml](file://config.yaml#L11-L12)

### Connection Management and Transaction Handling
Connection and transaction handling:
- Each function opens a connection, performs operations, commits, and closes
- Uses sqlite3.connect for each operation
- Explicit commit after insertions
- Row factory set to sqlite3.Row for dict-like access in retrievals

Concurrency considerations:
- Single-threaded usage pattern in current implementation
- No explicit transaction blocks beyond per-operation commits
- No locking mechanisms implemented

**Section sources**
- [src/database.py](file://src/database.py#L104-L114)
- [src/database.py](file://src/database.py#L130-L141)
- [src/database.py](file://src/database.py#L157-L168)

### Data Access Patterns
Common access patterns:
- Logging detections: log_detection()
- Retrieving recent detections: get_recent_detections(limit)
- Retrieving detections by plate: get_detections_by_plate(plate_number)

Query optimization strategies:
- Index on timestamp enables fast chronological sorting and limiting
- Index on corrected_plate enables efficient plate lookups
- SELECT * with ORDER BY and LIMIT for pagination-like behavior
- Plate search uses OR condition on corrected_plate and detected_plate

**Section sources**
- [src/database.py](file://src/database.py#L119-L170)
- [src/database.py](file://src/database.py#L60-L68)

### Caching Strategies
Current implementation does not implement application-level caching for detection data. SQLite provides its own page cache internally. For large-scale deployments, consider:
- Application-level in-memory caches for frequently accessed plates
- Query result caching with TTL
- Connection pooling (requires external libraries)

[No sources needed since this section provides general guidance]

### Data Lifecycle and Retention Policies
Lifecycle stages:
- Creation: Detection logged via log_detection()
- Storage: Persisted in SQLite database
- Retrieval: Accessed via get_recent_detections() and get_detections_by_plate()
- Cleanup: Demo reset endpoint clears detections and removes evidence images

Retention policy:
- No automatic retention or pruning logic in the current implementation
- Demo reset endpoint clears all detections and deletes evidence images

Cleanup procedures:
- DELETE FROM detections for full table truncation
- File system cleanup for evidence images

**Section sources**
- [src/database.py](file://src/database.py#L77-L116)
- [src/database.py](file://src/database.py#L119-L170)
- [src/app.py](file://src/app.py#L96-L101)
- [src/app.py](file://src/app.py#L103-L111)

### Security Considerations
Security measures present:
- No encryption at rest for SQLite database
- No authentication or authorization enforced at database level
- Evidence images served via controlled routes

Recommended enhancements:
- Enable SQLite encryption extensions
- Implement database user/password authentication
- Add input sanitization for SQL injection prevention
- Apply least privilege access to database files

**Section sources**
- [src/database.py](file://src/database.py#L43-L44)
- [src/app.py](file://src/app.py#L52-L63)

### Backup Strategies
Current backup approach:
- Manual file system backup of the SQLite database file
- No automated backup scheduling

Recommended strategies:
- Automated periodic backups of the database file
- Incremental backups with WAL mode enabled
- Off-site storage for disaster recovery
- Versioned backups with retention policies

**Section sources**
- [src/database.py](file://src/database.py#L34-L38)

### Migration Paths for Schema Changes
Current migration approach:
- No formal migration system implemented
- Schema changes require manual intervention

Recommended migration framework:
- Versioned migration scripts
- Alembic or similar migration tool
- Atomic schema change transactions
- Backward compatibility checks

**Section sources**
- [src/database.py](file://src/database.py#L47-L58)

## Dependency Analysis
The database module depends on:
- sqlite3 for database operations
- yaml for configuration loading
- pathlib for path resolution
- datetime for timestamp generation

Integration dependencies:
- src/app.py imports init_database and load_config
- src/tracker.py imports log_detection and load_config

```mermaid
graph TB
DB["src/database.py"]
APP["src/app.py"]
TRK["src/tracker.py"]
YAML["yaml"]
PATH["pathlib.Path"]
DT["datetime"]
SQLITE["sqlite3"]
APP --> DB
TRK --> DB
DB --> SQLITE
DB --> YAML
DB --> PATH
DB --> DT
```

**Diagram sources**
- [src/database.py](file://src/database.py#L6-L11)
- [src/app.py](file://src/app.py#L20-L21)
- [src/tracker.py](file://src/tracker.py#L8)

**Section sources**
- [src/database.py](file://src/database.py#L6-L11)
- [src/app.py](file://src/app.py#L20-L21)
- [src/tracker.py](file://src/tracker.py#L8)

## Performance Considerations
Optimization strategies implemented:
- Index on timestamp for chronological queries
- Index on corrected_plate for plate lookups
- Minimal SELECT projections with LIMIT for pagination

Scalability considerations:
- Current single-threaded usage pattern
- SQLite performance characteristics for write-heavy workloads
- Consider WAL mode for improved concurrency
- Monitor database file growth and vacuum periodically

Query performance tips:
- Use timestamp-indexed queries for recent data retrieval
- Use plate-indexed queries for targeted searches
- Limit result sets with appropriate limits

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Database path errors: Verify sqlite_db_path in config.yaml resolves correctly
- Permission errors: Ensure write permissions for logs directory
- Connection failures: Confirm database file accessibility
- Query timeouts: Review LIMIT clauses and indexes usage

Debugging steps:
- Check database initialization logs
- Validate table existence and indexes
- Test individual queries with sqlite3 CLI
- Monitor database file size growth

**Section sources**
- [src/database.py](file://src/database.py#L34-L38)
- [src/database.py](file://src/database.py#L43-L44)
- [src/database.py](file://src/database.py#L73-L74)

## Conclusion
The NEXUS database layer provides a focused, SQLite-backed solution for detection logging with a clean schema, essential indexes, and straightforward access patterns. While the current implementation emphasizes simplicity and ease of deployment, future enhancements should address scalability, security, and operational robustness through migration frameworks, encryption, caching, and automated backup strategies.

## Appendices

### Appendix A: Configuration Reference
- sqlite_db_path: Path to SQLite database file
- server_host: Server bind address
- server_port: Server port
- fuzzy_match_threshold: Matching threshold for fuzzy operations

**Section sources**
- [config.yaml](file://config.yaml#L11-L16)

### Appendix B: Data Model Diagram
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

**Diagram sources**
- [src/database.py](file://src/database.py#L47-L58)