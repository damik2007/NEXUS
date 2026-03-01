# API Endpoints

<cite>
**Referenced Files in This Document**
- [src/app.py](file://src/app.py)
- [src/database.py](file://src/database.py)
- [src/tracker.py](file://src/tracker.py)
- [config.yaml](file://config.yaml)
- [PROJECT.md](file://PROJECT.md)
- [server.log](file://server.log)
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
This document provides comprehensive documentation for the HTTP API endpoints implemented in the NEXUS system. It focuses on two primary endpoints:
- /api/status: Provides system health monitoring and configuration retrieval.
- /api/reset: Performs demo environment cleanup by clearing detection logs and removing evidence images.

The document explains request/response schemas, HTTP status codes, error handling, usage patterns, integration with client applications, security considerations, testing strategies, and debugging techniques.

## Project Structure
The API endpoints are implemented within the Flask application factory and integrate with the database module and tracker module. Configuration is loaded from a YAML file and influences endpoint behavior.

```mermaid
graph TB
A["src/app.py<br/>Flask App Factory"] --> B["src/database.py<br/>SQLite Operations"]
A --> C["src/tracker.py<br/>Tracking Engine"]
A --> D["config.yaml<br/>Server Config"]
E["templates/index.html<br/>Dashboard UI"] --> A
F["PROJECT.md<br/>System Overview"] --> A
```

**Diagram sources**
- [src/app.py](file://src/app.py#L24-L202)
- [src/database.py](file://src/database.py#L14-L74)
- [src/tracker.py](file://src/tracker.py#L30-L105)
- [config.yaml](file://config.yaml#L1-L21)
- [PROJECT.md](file://PROJECT.md#L123-L158)

**Section sources**
- [src/app.py](file://src/app.py#L24-L202)
- [config.yaml](file://config.yaml#L1-L21)
- [PROJECT.md](file://PROJECT.md#L123-L158)

## Core Components
- Flask application factory initializes the server, loads configuration, enables CORS, and registers routes.
- Database module manages SQLite initialization, schema creation, and query operations.
- Tracker module performs simulated license plate recognition and logs detections.
- Configuration file defines server host, port, database paths, and fuzzy matching threshold.

Key endpoint behaviors:
- /api/status returns operational status and configuration values derived from config.yaml.
- /api/reset clears the detections table and removes evidence images, returning structured success/error responses.

**Section sources**
- [src/app.py](file://src/app.py#L24-L202)
- [src/database.py](file://src/database.py#L23-L74)
- [src/tracker.py](file://src/tracker.py#L30-L105)
- [config.yaml](file://config.yaml#L1-L21)

## Architecture Overview
The API endpoints are part of a larger system that includes real-time communication via SocketIO, static media serving, and a dashboard UI. The endpoints integrate with the database for status reporting and reset operations.

```mermaid
graph TB
subgraph "Client"
UI["Browser/Dashboard"]
end
subgraph "Server"
FA["Flask App Factory<br/>src/app.py"]
DB["SQLite DB<br/>src/database.py"]
CFG["Config Loader<br/>config.yaml"]
TRK["Tracker Engine<br/>src/tracker.py"]
end
UI --> FA
FA --> DB
FA --> CFG
FA --> TRK
```

**Diagram sources**
- [src/app.py](file://src/app.py#L24-L202)
- [src/database.py](file://src/database.py#L14-L74)
- [src/tracker.py](file://src/tracker.py#L30-L105)
- [config.yaml](file://config.yaml#L1-L21)

## Detailed Component Analysis

### /api/status Endpoint
Purpose:
- Provide system health monitoring and configuration retrieval for clients and operators.

Behavior:
- Responds to GET requests with a JSON payload containing system metadata and configuration values.

Response Schema (JSON):
- system: string, always "NEXUS"
- status: string, always "operational"
- host: string, server host address
- port: integer, server port number
- database: string, path to SQLite database
- rto_database: string, path to RTO database JSON
- fuzzy_threshold: number, fuzzy matching threshold

HTTP Methods and Paths:
- GET /api/status

Example Request:
- curl -X GET http://localhost:5001/api/status

Example Response:
- 200 OK with JSON body containing system and configuration fields

Notes:
- Values are sourced from the loaded configuration file.

**Section sources**
- [src/app.py](file://src/app.py#L71-L84)
- [config.yaml](file://config.yaml#L14-L21)

### /api/reset Endpoint
Purpose:
- Clean up the demo environment by clearing detection logs and removing evidence images.

Behavior:
- Responds to POST requests with a JSON payload indicating success or error.
- Clears the detections table in SQLite.
- Removes JPEG/PNG files from the evidence directory.
- Returns counts of cleared records and removed files on success.

Response Schema (Success - JSON):
- status: string, "success"
- message: string, human-readable message
- records_cleared: integer, number of rows deleted from detections table
- files_removed: integer, number of evidence files deleted

Response Schema (Error - JSON):
- status: string, "error"
- message: string, error description

HTTP Methods and Paths:
- POST /api/reset

Example Request:
- curl -X POST http://localhost:5001/api/reset

Example Responses:
- 200 OK with success payload
- 500 Internal Server Error with error payload

Processing Logic:
- Connects to SQLite database using configured path.
- Executes DELETE statement on detections table.
- Iterates evidence directory and deletes eligible files.
- Returns structured JSON response.

Error Handling:
- Catches exceptions during database operations or file deletion.
- Returns 500 with error status and message.

```mermaid
sequenceDiagram
participant Client as "Client"
participant App as "Flask App<br/>src/app.py"
participant DB as "SQLite DB<br/>src/database.py"
participant FS as "Filesystem<br/>Evidence Dir"
Client->>App : POST /api/reset
App->>DB : Connect and execute DELETE detections
DB-->>App : Rows affected
App->>FS : Iterate and delete .jpg/.jpeg/.png files
FS-->>App : Count of deleted files
App-->>Client : 200 OK with success payload
Note over App,DB : On exception, App-->>Client : 500 with error payload
```

**Diagram sources**
- [src/app.py](file://src/app.py#L85-L126)
- [src/database.py](file://src/database.py#L46-L74)

**Section sources**
- [src/app.py](file://src/app.py#L85-L126)
- [src/database.py](file://src/database.py#L46-L74)

### Supporting Components and Integrations

#### Configuration Retrieval
- The application loads configuration from config.yaml and exposes values via /api/status.
- The reset endpoint uses the configured SQLite database path to perform cleanup.

**Section sources**
- [src/app.py](file://src/app.py#L32-L33)
- [config.yaml](file://config.yaml#L11-L16)

#### Database Initialization and Schema
- The database module initializes the detections table with appropriate indices for performance.
- The reset endpoint relies on the presence of this table.

**Section sources**
- [src/database.py](file://src/database.py#L23-L74)

#### Real-Time Integration (Context)
- While not part of the two endpoints, the system uses SocketIO for real-time updates and the dashboard UI consumes these events.
- The reset endpoint complements the real-time pipeline by cleaning up persistent state.

**Section sources**
- [src/app.py](file://src/app.py#L128-L201)
- [PROJECT.md](file://PROJECT.md#L139-L148)

## Dependency Analysis
The API endpoints depend on configuration loading and database operations. The reset endpoint additionally depends on filesystem access to remove evidence images.

```mermaid
graph TB
APP["src/app.py"] --> CFG["config.yaml"]
APP --> DBMOD["src/database.py"]
APP --> TRK["src/tracker.py"]
DBMOD --> CFG
```

**Diagram sources**
- [src/app.py](file://src/app.py#L20-L21)
- [src/database.py](file://src/database.py#L14-L20)
- [config.yaml](file://config.yaml#L1-L21)

**Section sources**
- [src/app.py](file://src/app.py#L20-L21)
- [src/database.py](file://src/database.py#L14-L20)
- [config.yaml](file://config.yaml#L1-L21)

## Performance Considerations
- The reset endpoint performs a table truncate-like operation and directory traversal. For large datasets, consider batching deletions or adding progress indicators.
- SQLite operations are synchronous; ensure the database is not under heavy concurrent load during reset.
- Filesystem operations iterate through the evidence directory; ensure sufficient permissions and disk space.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Port already in use: The server log indicates port 5001 is occupied. Stop the conflicting process or change the port in config.yaml.
- Permission errors during reset: Verify write permissions for the SQLite database file and the evidence directory.
- Missing configuration values: Ensure config.yaml is present and contains required keys (server_host, server_port, sqlite_db_path).
- Database connectivity failures: Confirm the database path is correct and accessible.

Debugging techniques:
- Check server logs for startup messages and error traces.
- Test endpoints individually using curl or browser developer tools.
- Validate configuration loading by inspecting /api/status output.
- Monitor filesystem changes after reset to confirm cleanup.

**Section sources**
- [server.log](file://server.log#L25-L26)
- [config.yaml](file://config.yaml#L14-L16)

## Conclusion
The /api/status and /api/reset endpoints provide essential operational visibility and maintenance capabilities for the NEXUS system. They are implemented with clear request/response contracts, robust error handling, and straightforward integration with configuration and database modules. Proper testing and adherence to security considerations will ensure reliable operation in both development and demonstration environments.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### API Usage Patterns and Integration
- Client applications can poll /api/status periodically for health monitoring.
- The dashboard UI triggers /api/reset via a button click and displays structured feedback based on the response payload.
- Integration examples:
  - Health polling: Use GET /api/status to retrieve configuration and status.
  - Demo reset: Use POST /api/reset to clear logs and evidence, then update UI accordingly.

**Section sources**
- [src/app.py](file://src/app.py#L71-L84)
- [src/app.py](file://src/app.py#L85-L126)
- [PROJECT.md](file://PROJECT.md#L130-L137)

### Security Considerations
- CORS is enabled for all origins; evaluate whether to restrict origins in production deployments.
- The reset endpoint is a destructive operation; consider authentication and authorization mechanisms before exposing it in untrusted environments.
- Environment variables (e.g., SECRET_KEY, DEBUG) influence server behavior; manage them securely.

**Section sources**
- [src/app.py](file://src/app.py#L39-L49)
- [src/app.py](file://src/app.py#L36-L37)

### Testing Strategies
- Unit tests for configuration loading and database initialization.
- Integration tests for endpoints:
  - Verify /api/status returns expected fields and values.
  - Verify /api/reset clears detections and evidence, and returns correct counts.
  - Validate error responses for invalid configurations or permission issues.
- Load tests to assess performance under realistic conditions.

[No sources needed since this section provides general guidance]