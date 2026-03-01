# Workflow Overview

<cite>
**Referenced Files in This Document**
- [PROJECT.md](file://PROJECT.md)
- [config.yaml](file://config.yaml)
- [src/app.py](file://src/app.py)
- [src/tracker.py](file://src/tracker.py)
- [src/database.py](file://src/database.py)
- [templates/index.html](file://templates/index.html)
- [rto_database.json](file://rto_database.json)
</cite>

## Table of Contents
1. [Introduction](#introduction)
2. [Project Structure](#project-structure)
3. [Core Components](#core-components)
4. [Architecture Overview](#architecture-overview)
5. [Detailed Component Analysis](#detailed-component-analysis)
6. [Phase-Based Workflow Analysis](#phase-based-workflow-analysis)
7. [Real-Time Tracking Visualization](#real-time-tracking-visualization)
8. [Practical Execution Examples](#practical-execution-examples)
9. [Troubleshooting Guide](#troubleshooting-guide)
10. [Conclusion](#conclusion)

## Introduction

The NEXUS workflow represents a comprehensive vehicle tracking system designed to simulate police CCTV surveillance across 20 Hyderabad metro stations. This system implements a phased approach from detection to confirmation, utilizing both simulated detection methods and real-time processing capabilities. The workflow encompasses station folder image processing, OpenCV validation and preprocessing, LPRNet character probability processing, confidence threshold evaluation, confirmed hit logging to SQLite, evidence collection, and SocketIO real-time broadcasting.

The system operates as an offline Edge-AI Vehicle Tracking Command Center, designed to work completely independently without cloud dependencies. It simulates a police CCTV surveillance grid while maintaining the capability for future integration with real LPRNet processing in Phase 6.

## Project Structure

The NEXUS project follows a modular architecture with clear separation of concerns across four main areas:

```mermaid
graph TB
subgraph "NEXUS System Architecture"
subgraph "Web Interface Layer"
UI[Dashboard UI<br/>index.html]
SocketIO[SocketIO Events]
end
subgraph "Application Core"
App[Flask App<br/>app.py]
Tracker[Tracker Engine<br/>tracker.py]
Database[Database Layer<br/>database.py]
end
subgraph "Data Sources"
Stations[input_stations/<br/>20 Station Folders]
Evidence[evidence/<br/>Confirmed Hits]
Config[config.yaml]
RTO[rto_database.json]
end
subgraph "Storage"
SQLite[(SQLite Database<br/>nexus_logs.db)]
end
end
UI --> SocketIO
SocketIO --> App
App --> Tracker
App --> Database
Tracker --> Stations
Tracker --> Evidence
Database --> SQLite
App --> Config
App --> RTO
```

**Diagram sources**
- [PROJECT.md](file://PROJECT.md#L68-L119)
- [src/app.py](file://src/app.py#L1-L250)
- [src/tracker.py](file://src/tracker.py#L1-L106)
- [src/database.py](file://src/database.py#L1-L177)

**Section sources**
- [PROJECT.md](file://PROJECT.md#L68-L119)

## Core Components

### Flask Application Server
The central Flask application server manages HTTP routes, WebSocket connections, and coordinates between all system components. It serves as the primary interface for both the web dashboard and external client interactions.

### Tracker Engine
The tracker engine implements the core vehicle detection and tracking logic. It processes station folders, performs simulated LPRNet inference, applies sniper rule logic, and manages the complete detection workflow.

### Database Layer
The SQLite-based database layer handles all detection logging, query operations, and maintains the complete history of vehicle tracking activities with proper indexing for performance optimization.

### Web Dashboard
The interactive dashboard provides real-time visualization of detection events, status indicators, and comprehensive tracking controls for law enforcement personnel.

**Section sources**
- [src/app.py](file://src/app.py#L1-L250)
- [src/tracker.py](file://src/tracker.py#L1-L106)
- [src/database.py](file://src/database.py#L1-L177)
- [templates/index.html](file://templates/index.html#L1-L484)

## Architecture Overview

The NEXUS system implements a client-server architecture with real-time communication capabilities:

```mermaid
sequenceDiagram
participant Client as "Web Client"
participant Server as "Flask App"
participant Tracker as "Tracker Engine"
participant DB as "SQLite Database"
participant Evidence as "Evidence Storage"
participant SocketIO as "SocketIO Server"
Client->>Server : Start Tracking Request
Server->>Server : Validate Target Plate
Server->>Tracker : scan_for_target(target_plate)
Tracker->>Tracker : Iterate Through Station Folders
Tracker->>Tracker : Simulate LPRNet Inference
Tracker->>Tracker : Apply Sniper Rule Logic
Tracker->>Evidence : Copy Evidence Images
Tracker->>DB : Log Detection Records
Tracker->>SocketIO : Emit New Detection Event
SocketIO->>Client : Real-time Dashboard Update
Server->>Client : Tracking Complete Response
```

**Diagram sources**
- [src/app.py](file://src/app.py#L163-L201)
- [src/tracker.py](file://src/tracker.py#L30-L106)
- [src/database.py](file://src/database.py#L77-L117)

The architecture ensures complete isolation from external dependencies while maintaining real-time responsiveness for law enforcement operations.

## Detailed Component Analysis

### Application Server (app.py)
The Flask application server provides comprehensive HTTP and WebSocket functionality:

#### Core Features:
- **Static Media Serving**: Direct serving of evidence and station images
- **API Endpoints**: Status monitoring and demo reset capabilities  
- **WebSocket Integration**: Real-time event broadcasting for live tracking
- **Thread Management**: Background processing for non-blocking operations

#### SocketIO Event Management:
The server manages critical events including connection handling, detection broadcasting, and tracking lifecycle events.

**Section sources**
- [src/app.py](file://src/app.py#L1-L250)

### Tracker Engine (tracker.py)
The tracker engine implements sophisticated vehicle detection logic:

#### Key Functions:
- **run_lprnet_inference()**: Simulates LPRNet processing through filename pattern matching
- **scan_for_target()**: Orchestrates the complete tracking workflow across all stations

#### Sniper Rule Implementation:
The system implements a critical "sniper rule" that ensures only one confirmed hit per station, preventing duplicate entries and optimizing processing efficiency.

**Section sources**
- [src/tracker.py](file://src/tracker.py#L1-L106)

### Database Layer (database.py)
The SQLite-based persistence layer provides robust data management:

#### Database Schema:
The system maintains a comprehensive detections table with indexed columns for optimal query performance and historical tracking capabilities.

#### Query Operations:
Support for recent detections retrieval and plate-specific searches enables efficient forensic analysis and investigation workflows.

**Section sources**
- [src/database.py](file://src/database.py#L1-L177)

## Phase-Based Workflow Analysis

The NEXUS system implements a structured five-phase approach leading to Phase 6 real-time processing:

### Phase 1-5: Simulated Detection Workflow
```mermaid
flowchart TD
Start([Start Tracking]) --> ValidatePlate["Validate Target Plate"]
ValidatePlate --> InitTracker["Initialize Tracker Engine"]
InitTracker --> IterateStations["Iterate Through 20 Stations"]
IterateStations --> ProcessStation["Process Station Folder"]
ProcessStation --> ReadImage["Read Station Image"]
ReadImage --> FilenameMatch{"Filename Contains Target?"}
FilenameMatch --> |Yes| CreateEvidence["Create Timestamped Evidence"]
FilenameMatch --> |No| NextStation["Move to Next Station"]
CreateEvidence --> CopyEvidence["Copy to Evidence Directory"]
CopyEvidence --> LogDetection["Log to SQLite Database"]
LogDetection --> EmitEvent["Emit SocketIO Event"]
EmitEvent --> SniperRule["Apply Sniper Rule<br/>(Break After First Hit)"]
SniperRule --> NextStation
NextStation --> MoreStations{"More Stations?"}
MoreStations --> |Yes| ProcessStation
MoreStations --> |No| CompleteTracking["Complete Tracking"]
CompleteTracking --> End([Tracking Complete])
```

**Diagram sources**
- [src/tracker.py](file://src/tracker.py#L30-L106)
- [src/app.py](file://src/app.py#L163-L201)

### Phase 6: Real LPRNet Processing
```mermaid
flowchart TD
Start([Real LPRNet Processing]) --> OpenCVValidation["OpenCV Image Validation"]
OpenCVValidation --> PreprocessImage["Preprocess to 94×24px"]
PreprocessImage --> NormalizePixels["Pixel Normalization"]
NormalizePixels --> LPRNetInference["LPRNet Character Probabilities"]
LPRNetInference --> DecodePlate["Decode License Plate String"]
DecodePlate --> ConfidenceEval["Confidence > 0.90?"]
ConfidenceEval --> |Yes| PlateMatch{"Plate Matches Target?"}
ConfidenceEval --> |No| NextStation["Next Station"]
PlateMatch --> |Yes| LogConfirmed["Log Confirmed Hit"]
PlateMatch --> |No| NextStation
LogConfirmed --> CopyEvidence["Copy Evidence Image"]
CopyEvidence --> EmitEvent["Broadcast via SocketIO"]
EmitEvent --> NextStation
NextStation --> MoreStations{"More Stations?"}
MoreStations --> |Yes| OpenCVValidation
MoreStations --> |No| CompleteTracking["Complete Tracking"]
CompleteTracking --> End([Real-time Processing Complete])
```

**Diagram sources**
- [PROJECT.md](file://PROJECT.md#L48-L67)

**Section sources**
- [PROJECT.md](file://PROJECT.md#L48-L67)

## Real-Time Tracking Visualization

The web dashboard provides comprehensive real-time tracking capabilities:

### Dashboard Features:
- **Live Detection Feed**: Real-time display of confirmed hits with timestamp and location
- **Status Indicators**: Visual connection status and tracking progress
- **Evidence Integration**: Direct image display from evidence storage
- **Responsive Design**: Optimized for various device sizes and network conditions

### SocketIO Event Flow:
The system utilizes bidirectional communication for seamless real-time updates between server and clients.

**Section sources**
- [templates/index.html](file://templates/index.html#L322-L484)
- [src/app.py](file://src/app.py#L128-L202)

## Practical Execution Examples

### Example 1: Complete Tracking Workflow
**Scenario**: Tracking vehicle HR30K2344 across Hyderabad metro network

**Execution Steps**:
1. **Setup**: Server initializes with database and configuration
2. **Client Input**: User enters target plate number in dashboard
3. **Processing**: Server validates input and initiates tracking
4. **Station Scanning**: System iterates through 20 station folders
5. **Detection**: Simulated LPRNet identifies matching vehicle
6. **Confirmation**: Evidence collected and logged to database
7. **Broadcast**: Real-time notification sent to all connected clients

### Example 2: Evidence Collection Process
**Scenario**: Vehicle identified at Miyapur station

**Evidence Workflow**:
1. **Image Processing**: Original station image copied to evidence directory
2. **Timestamp Creation**: Unique filename with ISO timestamp
3. **Database Logging**: Complete detection record stored with metadata
4. **Web Path Generation**: Relative URL for dashboard display
5. **Real-time Notification**: Event broadcast to monitoring clients

### Example 3: Sniper Rule Application
**Scenario**: Multiple vehicles in single station frame

**Rule Implementation**:
1. **First Match**: System identifies target vehicle and breaks processing
2. **Duplicate Prevention**: Ensures single confirmed hit per station
3. **Efficiency Optimization**: Reduces processing time and resource usage
4. **Accuracy Guarantee**: Maintains precise tracking boundaries

**Section sources**
- [src/tracker.py](file://src/tracker.py#L56-L100)
- [src/database.py](file://src/database.py#L77-L117)

## Troubleshooting Guide

### Common Issues and Solutions:

#### Issue 1: UI Image Display Not Working
**Problem**: Detection cards appear but evidence images fail to display
**Root Cause**: Data field mismatch between `image_path` and `evidence_path`
**Solution**: Update tracker.py to use `evidence_path` instead of `image_path`

#### Issue 2: Port 5001 Collision
**Problem**: Server fails to start due to port occupation
**Solution**: Kill existing Flask processes before restart

#### Issue 3: Tracking Performance Issues
**Problem**: Slow processing across all 20 stations
**Solution**: Verify sniper rule implementation prevents duplicate processing

#### Issue 4: Database Connection Errors
**Problem**: SQLite operations fail during detection logging
**Solution**: Verify database initialization and file permissions

**Section sources**
- [PROJECT.md](file://PROJECT.md#L265-L283)

## Conclusion

The NEXUS workflow represents a sophisticated implementation of autonomous spatial tracking technology designed specifically for law enforcement applications. The system successfully balances simulation capabilities with real-time processing readiness, providing a comprehensive foundation for vehicle tracking operations.

The phased approach ensures gradual capability expansion from simulated detection to full LPRNet integration, while maintaining operational reliability and performance standards. The modular architecture supports easy maintenance, scalability, and future enhancements including real-time video processing and advanced analytics.

Key strengths of the implementation include the sniper rule optimization, comprehensive real-time visualization, robust database management, and complete offline operation capabilities. These features collectively establish NEXUS as a reliable platform for modern law enforcement tracking operations.