# Core Components

<cite>
**Referenced Files in This Document**
- [src/app.py](file://src/app.py)
- [src/database.py](file://src/database.py)
- [src/tracker.py](file://src/tracker.py)
- [config.yaml](file://config.yaml)
- [templates/index.html](file://templates/index.html)
- [PROJECT.md](file://PROJECT.md)
- [rto_database.json](file://rto_database.json)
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

## Introduction

NEXUS is an offline Edge-AI Vehicle Tracking Command Center designed to simulate a police CCTV surveillance grid across 20 Hyderabad metro stations. The system operates entirely offline with zero cloud dependencies, making it suitable for deployment in controlled environments where privacy and security are paramount.

The core system consists of three main Python modules that work together to provide real-time license plate recognition, forensic tracking, and evidence management. These components are orchestrated through a Flask application server with WebSocket support, managing both HTTP routes and real-time communication with the frontend dashboard.

## Project Structure

The NEXUS project follows a modular architecture with clear separation of concerns:

```mermaid
graph TB
subgraph "NEXUS System"
subgraph "Application Layer"
APP[src/app.py<br/>Flask Application]
UI[templates/index.html<br/>Dashboard UI]
end
subgraph "Data Layer"
DB[src/database.py<br/>SQLite Operations]
LOGS[logs/nexus_logs.db<br/>Detection Database]
end
subgraph "Processing Layer"
TRK[src/tracker.py<br/>Computer Vision Pipeline]
EVID[evidence/<br/>Evidence Storage]
end
subgraph "Configuration"
CFG[config.yaml<br/>System Settings]
RTO[rto_database.json<br/>Vehicle Registry]
end
subgraph "Media Assets"
STN[input_stations/<br/>Station Media]
end
end
APP --> DB
APP --> TRK
TRK --> DB
TRK --> EVID
APP --> UI
APP --> CFG
DB --> LOGS
TRK --> STN
APP --> RTO
```

**Diagram sources**
- [src/app.py](file://src/app.py#L1-L250)
- [src/database.py](file://src/database.py#L1-L177)
- [src/tracker.py](file://src/tracker.py#L1-L106)
- [config.yaml](file://config.yaml#L1-L21)

**Section sources**
- [src/app.py](file://src/app.py#L1-L250)
- [src/database.py](file://src/database.py#L1-L177)
- [src/tracker.py](file://src/tracker.py#L1-L106)
- [config.yaml](file://config.yaml#L1-L21)

## Core Components

### Flask Application Module

The Flask application module serves as the central orchestrator of the NEXUS system, handling HTTP routes, WebSocket events, and system management operations. It provides a comprehensive web interface for operators to monitor and control the tracking system.

**Key Responsibilities:**
- HTTP routing for API endpoints and static file serving
- WebSocket event handling for real-time communication
- System status reporting and configuration management
- Evidence file serving and media asset management
- Forensic tracking orchestration through background threads

**Core Features:**

#### HTTP Routing System
The application defines several essential routes for system operation:

- **Main Dashboard**: Serves the primary operator interface
- **Static Media Serving**: Provides access to evidence images and station media
- **System API**: Exposes health status and configuration information
- **Demo Reset**: Clears detection logs and removes evidence files

#### WebSocket Event Management
Real-time communication is handled through SocketIO events:

- **Connection Events**: Client connect/disconnect notifications
- **Ping/Pong**: Latency testing and keep-alive functionality
- **Detection Broadcasting**: Live updates of tracking results
- **Tracking Control**: Start/stop tracking operations

#### Background Processing
Long-running tracking operations execute in separate threads to prevent blocking the main server:

```mermaid
sequenceDiagram
participant Client as "Operator Browser"
participant Flask as "Flask App"
participant Tracker as "Tracker Module"
participant DB as "Database"
participant Evidence as "Evidence Storage"
Client->>Flask : "start_tracking" event
Flask->>Flask : Validate target plate
Flask->>Flask : Start background thread
Flask->>Client : "tracking_started" notification
Flask->>Tracker : scan_for_target(target_plate)
Tracker->>Tracker : Scan station folders
Tracker->>Tracker : Run LPR simulation
Tracker->>Evidence : Copy evidence image
Tracker->>DB : Log detection record
Tracker->>Flask : Emit "new_detection"
Flask->>Client : Real-time detection update
Note over Tracker,Flask : Sniper Rule : Break after first hit per station
Tracker->>Flask : Emit "tracking_complete"
Flask->>Client : Final completion notification
```

**Diagram sources**
- [src/app.py](file://src/app.py#L163-L201)
- [src/tracker.py](file://src/tracker.py#L30-L106)

**Section sources**
- [src/app.py](file://src/app.py#L24-L202)
- [templates/index.html](file://templates/index.html#L322-L481)

### Database Module

The database module manages SQLite operations for detection logging and query optimization. It provides a robust foundation for storing and retrieving tracking information with efficient indexing strategies.

**Database Schema Design:**

The SQLite database uses a single `detections` table with the following structure:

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
INDEXES {
idx_timestamp
idx_plate
}
DETECTIONS ||--o{ INDEXES : "indexed_by"
```

**Diagram sources**
- [src/database.py](file://src/database.py#L47-L68)

**Key Features:**

#### Detection Logging Operations
The module provides comprehensive logging capabilities:

- **Timestamp Management**: Automatic timestamp recording with ISO format
- **Confidence Scoring**: Stores detection confidence levels
- **Evidence Integration**: Links detection records to stored evidence images
- **Location Tracking**: Records the metro station where detections occurred

#### Query Optimization Strategies
Efficient database access is achieved through strategic indexing:

- **Timestamp Index**: Optimizes chronological queries and recent detection retrieval
- **Plate Number Index**: Accelerates searches by license plate numbers
- **Composite Queries**: Supports both exact and fuzzy matching operations

#### Data Retrieval Functions
Multiple query patterns are supported for different operational needs:

- **Recent Detections**: Fetch latest entries for dashboard display
- **Plate-Specific Queries**: Find all occurrences of a target vehicle
- **Range-Based Searches**: Filter by time periods or confidence thresholds

**Section sources**
- [src/database.py](file://src/database.py#L23-L171)
- [config.yaml](file://config.yaml#L11-L12)

### Tracker Module

The tracker module implements the computer vision pipeline for license plate recognition, featuring simulated detection logic and sniper rule enforcement. It processes station media to identify target vehicles and integrates with the evidence collection system.

**Core Processing Pipeline:**

```mermaid
flowchart TD
Start([Start Tracking]) --> ValidateInput["Validate Target Plate"]
ValidateInput --> InputValid{"Valid Plate?"}
InputValid --> |No| ReturnError["Return Error"]
InputValid --> |Yes| SetupDirs["Setup Directories"]
SetupDirs --> IterateStations["Iterate Station Folders"]
IterateStations --> CheckFolder{"Is Directory?"}
CheckFolder --> |No| NextStation["Next Station"]
CheckFolder --> |Yes| IterateImages["Iterate Images"]
IterateImages --> CheckImage{"Valid Image?"}
CheckImage --> |No| NextImage["Next Image"]
CheckImage --> |Yes| RunInference["Run LPR Simulation"]
RunInference --> CheckMatch{"Match Found?"}
CheckMatch --> |No| NextImage
CheckMatch --> |Yes| SniperRule["Apply Sniper Rule"]
SniperRule --> CopyEvidence["Copy to Evidence"]
CopyEvidence --> LogDetection["Log to Database"]
LogDetection --> EmitEvent["Emit Socket Event"]
EmitEvent --> BreakInner["Break Inner Loop"]
BreakInner --> NextStation
NextStation --> MoreStations{"More Stations?"}
MoreStations --> |Yes| IterateStations
MoreStations --> |No| CompleteScan["Complete Scan"]
CompleteScan --> ReturnResults["Return Results"]
ReturnError --> End([End])
ReturnResults --> End
```

**Diagram sources**
- [src/tracker.py](file://src/tracker.py#L30-L106)

**Key Implementation Details:**

#### Simulated License Plate Recognition
The LPR simulation uses filename-based matching rather than actual AI inference:

- **Filename Pattern Matching**: Targets are identified by matching plate numbers in filenames
- **Case-Insensitive Comparison**: Handles various naming conventions
- **File Validation**: Ensures images are readable before processing

#### Sniper Rule Logic
The system enforces a strict "one hit per station" policy:

- **Early Termination**: Stops searching additional images once a match is found
- **Station-Level Enforcement**: Prevents multiple detections from the same location
- **Evidence Collection**: Copies only the first matching image per station

#### Evidence Collection Integration
Evidence management ensures proper preservation of detection data:

- **Timestamped Filenames**: Creates unique identifiers for each evidence item
- **Web-Accessible Paths**: Generates URLs compatible with the Flask serving layer
- **Directory Organization**: Maintains structured evidence storage

**Section sources**
- [src/tracker.py](file://src/tracker.py#L10-L106)

## Architecture Overview

The NEXUS system employs a layered architecture that separates concerns while maintaining tight integration between components:

```mermaid
graph TB
subgraph "Presentation Layer"
UI[Dashboard Interface]
WS[WebSocket Communication]
end
subgraph "Application Layer"
FA[Flask Application]
CTRL[Route Controllers]
EVT[Event Handlers]
end
subgraph "Business Logic Layer"
TRK[Tracker Engine]
PROC[Processing Pipeline]
RULE[Sniper Rules]
end
subgraph "Data Access Layer"
DB[SQLite Database]
IDX[Index Management]
FS[File System]
end
subgraph "External Systems"
STN[Station Media]
RTO[RTO Database]
NET[Network Layer]
end
UI --> WS
WS --> FA
FA --> CTRL
CTRL --> EVT
EVT --> TRK
TRK --> PROC
PROC --> RULE
RULE --> DB
RULE --> FS
TRK --> STN
DB --> IDX
FA --> RTO
FA --> NET
```

**Diagram sources**
- [src/app.py](file://src/app.py#L12-L202)
- [src/database.py](file://src/database.py#L14-L74)
- [src/tracker.py](file://src/tracker.py#L30-L106)

**Section sources**
- [src/app.py](file://src/app.py#L24-L202)
- [src/database.py](file://src/database.py#L23-L74)
- [src/tracker.py](file://src/tracker.py#L30-L106)

## Detailed Component Analysis

### Flask Application Architecture

The Flask application demonstrates several advanced patterns for building scalable web applications:

#### Application Factory Pattern
The `create_app()` function encapsulates application configuration and dependency injection:

```mermaid
classDiagram
class FlaskApp {
+create_app() FlaskApp
+configure_routes() void
+setup_socketio() SocketIO
+load_configuration() dict
}
class RouteHandlers {
+serve_dashboard() Response
+serve_evidence() Response
+api_status() JSON
+reset_demo() JSON
}
class SocketHandlers {
+handle_connect() void
+handle_disconnect() void
+handle_detection() void
+handle_start_tracking() void
}
FlaskApp --> RouteHandlers : "manages"
FlaskApp --> SocketHandlers : "manages"
```

**Diagram sources**
- [src/app.py](file://src/app.py#L24-L202)

#### Configuration Management
The application loads settings from multiple sources with sensible defaults:

- **Environment Variables**: Runtime configuration overrides
- **YAML Configuration**: Persistent system settings
- **Default Values**: Safe fallbacks for development

#### Security Considerations
The implementation includes several security measures:

- **CORS Configuration**: Controlled cross-origin access
- **Secure Secret Keys**: Environment-based key management
- **Safe File Serving**: Restricted access to evidence directories

**Section sources**
- [src/app.py](file://src/app.py#L24-L202)
- [config.yaml](file://config.yaml#L4-L21)

### Database Operations Analysis

The database module implements a comprehensive data access layer with strong typing and error handling:

#### Connection Management
Each database operation follows a consistent pattern:

```mermaid
sequenceDiagram
participant Client as "Caller"
participant DB as "Database Module"
participant SQLite as "SQLite Engine"
Client->>DB : log_detection(parameters)
DB->>DB : Validate parameters
DB->>SQLite : Connect to database
SQLite-->>DB : Connection established
DB->>SQLite : Execute INSERT statement
SQLite-->>DB : Insert successful
DB->>SQLite : Commit transaction
SQLite-->>DB : Transaction committed
DB->>SQLite : Close connection
DB-->>Client : Return record ID
```

**Diagram sources**
- [src/database.py](file://src/database.py#L77-L117)

#### Query Optimization
The module implements strategic indexing for optimal performance:

- **Timestamp Index**: Enables fast chronological queries
- **Plate Index**: Optimizes license plate lookups
- **Composite Queries**: Supports complex filtering scenarios

#### Error Handling Strategy
Robust error handling ensures system stability:

- **Connection Management**: Proper resource cleanup
- **Transaction Safety**: Atomic operations
- **Type Validation**: Parameter sanitization

**Section sources**
- [src/database.py](file://src/database.py#L23-L171)

### Computer Vision Pipeline

The tracker module implements a sophisticated processing pipeline with multiple stages:

#### Processing Pipeline Stages

```mermaid
flowchart LR
subgraph "Input Stage"
IMG[Image Input]
VAL[Validation]
end
subgraph "Processing Stage"
SIM[LPR Simulation]
CMP[Comparison Logic]
end
subgraph "Output Stage"
EVID[Evidence Collection]
LOG[Database Logging]
WS[WebSocket Notification]
end
IMG --> VAL
VAL --> SIM
SIM --> CMP
CMP --> |Match| EVID
CMP --> |Match| LOG
CMP --> |Match| WS
CMP --> |No Match| NEXT[Next Image]
```

**Diagram sources**
- [src/tracker.py](file://src/tracker.py#L10-L106)

#### Sniper Rule Implementation
The sniper rule prevents redundant processing:

- **Early Termination**: Stops processing remaining images in a station
- **Resource Efficiency**: Reduces computational overhead
- **Evidence Integrity**: Ensures single representative image per station

#### Evidence Management
The system maintains organized evidence storage:

- **File Naming Convention**: Timestamped, descriptive filenames
- **Directory Structure**: Logical organization by date and station
- **URL Generation**: Web-accessible paths for dashboard integration

**Section sources**
- [src/tracker.py](file://src/tracker.py#L30-L106)

## Dependency Analysis

The NEXUS system exhibits clear dependency relationships between components:

```mermaid
graph TB
subgraph "External Dependencies"
FLASK[Flask Framework]
SOCKETIO[SocketIO Library]
OPENCV[OpenCV]
SQLITE[SQLite]
YAML[YAML Parser]
end
subgraph "Internal Dependencies"
APP[app.py]
DB[database.py]
TRK[tracker.py]
CFG[config.yaml]
UI[index.html]
end
APP --> FLASK
APP --> SOCKETIO
APP --> DB
APP --> TRK
APP --> CFG
APP --> UI
TRK --> DB
TRK --> OPENCV
DB --> SQLITE
DB --> YAML
UI --> SOCKETIO
```

**Diagram sources**
- [src/app.py](file://src/app.py#L12-L21)
- [src/database.py](file://src/database.py#L6-L21)
- [src/tracker.py](file://src/tracker.py#L1-L8)

**Section sources**
- [src/app.py](file://src/app.py#L12-L21)
- [src/database.py](file://src/database.py#L6-L21)
- [src/tracker.py](file://src/tracker.py#L1-L8)

### Component Interactions

The three core components interact through well-defined interfaces:

#### Data Flow Patterns
1. **Real-time Updates**: WebSocket events propagate detection results instantly
2. **Background Processing**: Long-running operations execute independently
3. **Evidence Integration**: Detection records link to preserved media files
4. **Configuration Propagation**: Settings influence all component behavior

#### Shared Dependencies
- **Configuration Loading**: All components depend on YAML configuration
- **Database Connectivity**: Both tracker and database modules share SQLite operations
- **File System Access**: Evidence management requires coordinated directory handling
- **Logging Infrastructure**: Consistent error handling across all modules

**Section sources**
- [src/app.py](file://src/app.py#L20-L21)
- [src/database.py](file://src/database.py#L14-L21)
- [src/tracker.py](file://src/tracker.py#L8)

## Performance Considerations

The NEXUS system incorporates several performance optimization strategies:

### Database Performance
- **Index Strategy**: Strategic indexing reduces query times for common operations
- **Connection Pooling**: Efficient database connection management
- **Batch Operations**: Minimizes database round trips during bulk operations

### Processing Efficiency
- **Early Termination**: Sniper rule prevents unnecessary computation
- **Background Threading**: Non-blocking operations improve responsiveness
- **Memory Management**: Proper resource cleanup prevents memory leaks

### Network Optimization
- **WebSocket Efficiency**: Real-time updates eliminate polling overhead
- **Static Asset Serving**: Direct file serving reduces server load
- **Caching Strategy**: Evidence files leverage browser caching

## Troubleshooting Guide

### Common Integration Issues

#### Flask Application Problems
- **Port Conflicts**: Verify server port availability before startup
- **CORS Issues**: Check origin restrictions for cross-device access
- **Template Rendering**: Ensure template directory path is correct

#### Database Connection Issues
- **File Permissions**: Verify write access to database directory
- **Schema Migration**: Check for missing indexes or tables
- **Connection Limits**: Monitor concurrent database connections

#### Tracker Module Problems
- **File Path Issues**: Validate station media directory structure
- **Image Processing**: Check OpenCV installation and image format support
- **Evidence Storage**: Ensure sufficient disk space for evidence collection

#### WebSocket Communication
- **Connection Drops**: Monitor network stability and firewall settings
- **Event Handling**: Verify event names match between frontend and backend
- **Message Serialization**: Ensure data format compatibility

**Section sources**
- [src/app.py](file://src/app.py#L205-L245)
- [src/database.py](file://src/database.py#L23-L74)
- [src/tracker.py](file://src/tracker.py#L30-L106)

## Conclusion

The NEXUS system demonstrates a well-architected solution for offline license plate recognition and forensic tracking. The three core components work together seamlessly to provide real-time monitoring capabilities while maintaining system reliability and performance.

The modular design allows for easy extension and customization, while the comprehensive error handling ensures robust operation in production environments. The system's emphasis on offline processing makes it suitable for deployment in sensitive environments where data privacy is paramount.

Future enhancements could include integration with actual LPRNet models, expansion to additional vehicle types, and advanced analytics capabilities for pattern recognition and predictive tracking.