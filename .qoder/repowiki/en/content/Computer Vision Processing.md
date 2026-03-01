# Computer Vision Processing

<cite>
**Referenced Files in This Document**
- [src/app.py](file://src/app.py)
- [src/tracker.py](file://src/tracker.py)
- [src/database.py](file://src/database.py)
- [config.yaml](file://config.yaml)
- [templates/index.html](file://templates/index.html)
- [PROJECT.md](file://PROJECT.md)
- [input_stations/01_Miyapur/CAR1_FRAME_00.jpg](file://input_stations/01_Miyapur/CAR1_FRAME_00.jpg)
- [input_stations/04_Kukatpally/CAR1_FRAME_03.jpg](file://input_stations/04_Kukatpally/CAR1_FRAME_03.jpg)
- [input_stations/04_Kukatpally/CAR2_FRAME_00.jpg](file://input_stations/04_Kukatpally/CAR2_FRAME_00.jpg)
- [input_stations/10_SR_Nagar/CAR2_FRAME_06.jpg](file://input_stations/10_SR_Nagar/CAR2_FRAME_06.jpg)
- [input_stations/13_IrrumManzil/CAR4_FRAME_03.jpg](file://input_stations/13_IrrumManzil/CAR4_FRAME_03.jpg)
- [input_stations/14_Khairatabad/CAR4_FRAME_04.jpg](file://input_stations/14_Khairatabad/CAR4_FRAME_04.jpg)
- [input_stations/15_Lakdikapul/](file://input_stations/15_Lakdikapul/)
- [input_stations/16_Assembly/](file://input_stations/16_Assembly/)
- [input_stations/17_Nampally/](file://input_stations/17_Nampally/)
- [input_stations/18_GandhiBhavan/](file://input_stations/18_GandhiBhavan/)
- [input_stations/19_OsmaniaMedical/](file://input_stations/19_OsmaniaMedical/)
- [input_stations/20_LBNagar/](file://input_stations/20_LBNagar/)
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
This document explains the computer vision processing pipeline for the simulated license plate recognition (LPR) system. It focuses on:
- OpenCV integration for image validation and preprocessing
- LPRNet simulation logic using filename-based matching
- Sniper rule implementation for efficient station scanning
- Confidence scoring mechanism and detection threshold logic
- Evidence collection workflow
- Relationship with the SQLite database for detection logging
- WebSocket integration for real-time updates

The system simulates detection across 20 metro station folders. In the current phase, OpenCV is used for file validation only, and LPRNet activation occurs in later phases. The goal is to provide a clear, beginner-friendly guide while offering sufficient technical depth for developers implementing custom vision algorithms or integrating real LPRNet models.

## Project Structure
The repository organizes the LPR pipeline across several modules:
- Flask server and WebSocket hub
- Tracker module orchestrating station scanning and detection simulation
- Database module managing SQLite logging
- Configuration and UI assets

```mermaid
graph TB
subgraph "Application"
APP["src/app.py<br/>Flask + SocketIO server"]
TRK["src/tracker.py<br/>Station scanning + LPRNet simulation"]
DB["src/database.py<br/>SQLite logging"]
CFG["config.yaml<br/>Global settings"]
UI["templates/index.html<br/>Dashboard UI"]
end
subgraph "Media"
STATIONS["input_stations/<station>/*.jpg<br/>Station images"]
EVIDENCE["evidence/<timestamp>_<plate>_<station>_<file>.jpg<br/>Evidence images"]
end
APP --> TRK
APP --> DB
TRK --> DB
TRK --> STATIONS
TRK --> EVIDENCE
APP --> UI
CFG --> APP
CFG --> TRK
CFG --> DB
```

**Diagram sources**
- [src/app.py](file://src/app.py#L24-L202)
- [src/tracker.py](file://src/tracker.py#L30-L105)
- [src/database.py](file://src/database.py#L23-L74)
- [config.yaml](file://config.yaml#L1-L21)

**Section sources**
- [src/app.py](file://src/app.py#L24-L202)
- [src/tracker.py](file://src/tracker.py#L30-L105)
- [src/database.py](file://src/database.py#L23-L74)
- [config.yaml](file://config.yaml#L1-L21)

## Core Components
- Flask + SocketIO server: Exposes HTTP routes, serves static assets, and broadcasts detection events in real time.
- Tracker: Scans station folders, simulates LPRNet inference, applies sniper rule, logs detections, and emits WebSocket events.
- Database: Initializes SQLite, defines the detections table, and provides logging and querying helpers.
- Configuration: Centralizes fuzzy matching thresholds, database paths, and server settings.
- UI: Receives WebSocket events and renders detection cards with evidence images.

Key implementation references:
- Server creation and SocketIO setup: [src/app.py](file://src/app.py#L24-L49)
- WebSocket event handlers: [src/app.py](file://src/app.py#L129-L201)
- Station scanning and sniper rule: [src/tracker.py](file://src/tracker.py#L30-L105)
- SQLite initialization and logging: [src/database.py](file://src/database.py#L23-L116)
- Configuration values: [config.yaml](file://config.yaml#L4-L21)

**Section sources**
- [src/app.py](file://src/app.py#L24-L202)
- [src/tracker.py](file://src/tracker.py#L30-L105)
- [src/database.py](file://src/database.py#L23-L116)
- [config.yaml](file://config.yaml#L4-L21)

## Architecture Overview
The simulated LPR pipeline follows a straightforward flow:
- The server receives a tracking request via WebSocket.
- The tracker scans station folders, validating images and simulating LPRNet inference.
- On match, it copies the image to the evidence folder, logs to SQLite, and emits a real-time event.
- The UI updates instantly to show the detection card with the evidence image.

```mermaid
sequenceDiagram
participant Client as "Browser UI"
participant Server as "Flask + SocketIO"
participant Tracker as "Tracker"
participant FS as "Filesystem"
participant DB as "SQLite"
Client->>Server : "start_tracking({target_plate})"
Server->>Tracker : "scan_for_target(target_plate, socketio)"
Tracker->>FS : "Iterate input_stations/*"
Tracker->>FS : "Validate image files"
Tracker->>Tracker : "Simulate LPRNet inference (filename match)"
alt "Match found"
Tracker->>FS : "Copy matched image to evidence/"
Tracker->>DB : "log_detection(...)"
Tracker-->>Server : "Emit 'new_detection'"
Server-->>Client : "Broadcast 'new_detection'"
Client->>Client : "Render detection card with evidence image"
else "No match"
Tracker->>Tracker : "Continue scanning"
end
Server-->>Client : "Emit 'tracking_complete' when done"
```

**Diagram sources**
- [src/app.py](file://src/app.py#L163-L201)
- [src/tracker.py](file://src/tracker.py#L30-L105)
- [src/database.py](file://src/database.py#L77-L116)

## Detailed Component Analysis

### OpenCV Integration for Image Validation and Preprocessing
- Purpose: Validate that images are readable and usable before attempting detection simulation.
- Implementation: The tracker reads each image file using OpenCV and checks if the read operation succeeds. If the image fails to load, the file is skipped.
- Preprocessing: In the current phase, OpenCV is used for validation only. The project documentation outlines a future preprocessing pipeline that would resize images to 94×24 pixels and normalize pixel values for LPRNet input.

```mermaid
flowchart TD
Start(["Start image validation"]) --> Read["OpenCV: imread(image_path)"]
Read --> Loaded{"Image loaded?"}
Loaded --> |No| Skip["Skip file"]
Loaded --> |Yes| Validate["Validate image shape and dtype"]
Validate --> Pass{"Valid?"}
Pass --> |No| Skip
Pass --> |Yes| Proceed["Proceed to LPRNet simulation"]
Skip --> End(["End"])
Proceed --> End
```

**Diagram sources**
- [src/tracker.py](file://src/tracker.py#L14-L17)
- [PROJECT.md](file://PROJECT.md#L48-L67)

**Section sources**
- [src/tracker.py](file://src/tracker.py#L14-L17)
- [PROJECT.md](file://PROJECT.md#L48-L67)

### LPRNet Simulation Logic Using Filename-Based Matching
- Purpose: Simulate LPRNet inference without requiring a trained model in early phases.
- Mechanism: The tracker checks whether the target plate substring is present in the image filename. If so, the file is considered a match.
- Example: Target “CAR1” matches filenames containing “CAR1”, such as “CAR1_FRAME_03.jpg”.

```mermaid
flowchart TD
A["Input: image_path, target_plate"] --> B["Lowercase target_plate"]
B --> C["Lowercase image filename"]
C --> D{"Is target substring in filename?"}
D --> |Yes| E["Return True (match)"]
D --> |No| F["Return False (no match)"]
```

**Diagram sources**
- [src/tracker.py](file://src/tracker.py#L19-L28)

**Section sources**
- [src/tracker.py](file://src/tracker.py#L19-L28)

### Sniper Rule Implementation for Efficient Station Scanning
- Purpose: Limit detection to one hit per station to optimize performance and reduce redundant entries.
- Mechanism: Upon the first match within a station folder, the tracker copies the image to evidence, logs the detection, emits a WebSocket event, and breaks out of the inner loop for that station. It then proceeds to the next station.
- Effect: Ensures a single confirmed hit per station, minimizing database writes and UI updates.

```mermaid
flowchart TD
Start(["Scan station folder"]) --> LoopFiles["Iterate files"]
LoopFiles --> IsImage{"Is image file?"}
IsImage --> |No| NextFile["Next file"]
IsImage --> |Yes| Infer["Simulate LPRNet inference"]
Infer --> Match{"Match found?"}
Match --> |No| NextFile
Match --> |Yes| Copy["Copy to evidence/"]
Copy --> Log["log_detection(...)"]
Log --> Emit["Emit 'new_detection'"]
Emit --> Break["Break inner loop (Sniper Rule)"]
Break --> NextStation["Move to next station"]
NextFile --> LoopFiles
NextStation --> End(["Done"])
```

**Diagram sources**
- [src/tracker.py](file://src/tracker.py#L52-L100)

**Section sources**
- [src/tracker.py](file://src/tracker.py#L52-L100)

### Confidence Scoring Mechanism and Detection Threshold Logic
- Confidence scoring: In the current simulation, a fixed high-confidence value is used for matched detections. This is a placeholder for later integration with a real LPRNet model that would produce a numeric confidence score.
- Threshold logic: The project documentation describes a future threshold of 0.90 for confirming hits. In the current phase, the fixed confidence value is used to drive UI feedback and database logging.
- Evidence: The UI displays confidence-related information and renders the evidence image.

```mermaid
flowchart TD
Start(["Detection result"]) --> SimConf["Simulated confidence (fixed)"]
SimConf --> Threshold{"Confidence > threshold?"}
Threshold --> |Yes| Confirm["Mark as confirmed hit"]
Threshold --> |No| Reject["Reject detection"]
Confirm --> Log["Log to SQLite"]
Confirm --> Emit["Emit WebSocket event"]
Reject --> End(["End"])
Log --> End
Emit --> End
```

**Diagram sources**
- [src/tracker.py](file://src/tracker.py#L78-L91)
- [PROJECT.md](file://PROJECT.md#L48-L67)

**Section sources**
- [src/tracker.py](file://src/tracker.py#L78-L91)
- [PROJECT.md](file://PROJECT.md#L48-L67)

### Evidence Collection Workflow
- Destination: Matched images are copied to the evidence directory with a timestamped filename that encodes the target plate, station, and original file.
- Web serving: The server exposes a route to serve evidence images, enabling the UI to embed them directly.
- Logging: The tracker logs the detection metadata (timestamp, plate, location, image path, confidence) to SQLite.

```mermaid
sequenceDiagram
participant Tracker as "Tracker"
participant FS as "Filesystem"
participant DB as "SQLite"
participant Server as "Flask Server"
participant UI as "Dashboard"
Tracker->>FS : "Copy matched image to evidence/"
Tracker->>DB : "log_detection(...)"
Tracker->>Server : "Emit 'new_detection'"
Server-->>UI : "Broadcast detection with image_path"
UI->>Server : "GET /evidence/<filename>"
Server-->>UI : "Serve evidence image"
```

**Diagram sources**
- [src/tracker.py](file://src/tracker.py#L59-L91)
- [src/app.py](file://src/app.py#L51-L63)
- [src/database.py](file://src/database.py#L77-L116)

**Section sources**
- [src/tracker.py](file://src/tracker.py#L59-L91)
- [src/app.py](file://src/app.py#L51-L63)
- [src/database.py](file://src/database.py#L77-L116)

### Relationship with SQLite Database for Detection Logging
- Schema: The detections table stores timestamps, detected and corrected plates, location, image path, and confidence.
- Indexes: Timestamp and corrected_plate indexes improve query performance.
- Operations: The tracker logs detections upon confirmation, and the UI can query recent detections or filter by plate.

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
- [src/database.py](file://src/database.py#L47-L68)

**Section sources**
- [src/database.py](file://src/database.py#L47-L68)
- [src/database.py](file://src/database.py#L77-L116)

### WebSocket Integration for Real-Time Updates
- Events: The server emits “connected”, “new_detection”, “tracking_started”, “tracking_complete”, and “tracking_error”.
- Client behavior: The UI connects to SocketIO, listens for events, and renders detection cards with embedded evidence images.

```mermaid
sequenceDiagram
participant Browser as "Browser"
participant Socket as "SocketIO"
participant Server as "Flask Server"
participant Tracker as "Tracker"
Browser->>Socket : "Connect"
Socket-->>Browser : "connected"
Browser->>Server : "start_tracking"
Server->>Tracker : "scan_for_target(...)"
Tracker-->>Server : "Emit 'new_detection'"
Server-->>Browser : "Broadcast 'new_detection'"
Browser->>Browser : "Render detection card"
Tracker-->>Server : "Emit 'tracking_complete'"
Server-->>Browser : "Broadcast 'tracking_complete'"
```

**Diagram sources**
- [src/app.py](file://src/app.py#L129-L201)
- [templates/index.html](file://templates/index.html#L322-L422)

**Section sources**
- [src/app.py](file://src/app.py#L129-L201)
- [templates/index.html](file://templates/index.html#L322-L422)

## Dependency Analysis
The modules depend on each other as follows:
- app.py depends on tracker.py for scanning and on database.py for logging.
- tracker.py depends on database.py for logging and uses OpenCV for image validation.
- database.py depends on config.yaml for paths and SQLite for persistence.
- templates/index.html depends on app.py for WebSocket events and image serving.

```mermaid
graph LR
APP["src/app.py"] --> TRK["src/tracker.py"]
APP --> DB["src/database.py"]
TRK --> DB
DB --> CFG["config.yaml"]
APP --> UI["templates/index.html"]
```

**Diagram sources**
- [src/app.py](file://src/app.py#L20-L21)
- [src/tracker.py](file://src/tracker.py#L8)
- [src/database.py](file://src/database.py#L14-L20)
- [config.yaml](file://config.yaml#L1-L21)

**Section sources**
- [src/app.py](file://src/app.py#L20-L21)
- [src/tracker.py](file://src/tracker.py#L8)
- [src/database.py](file://src/database.py#L14-L20)
- [config.yaml](file://config.yaml#L1-L21)

## Performance Considerations
- Sniper rule: Limits to one hit per station reduces redundant processing and database writes.
- File filtering: Only supported image extensions are processed, avoiding unnecessary IO.
- Artificial delay: A small sleep between stations simulates neural network processing time and prevents excessive polling.
- Fixed confidence: Using a constant confidence avoids expensive model inference in early phases.

Recommendations:
- Introduce configurable delays and batch processing for large datasets.
- Add early exit conditions (e.g., max hits) to cap runtime.
- Consider caching frequently accessed station metadata.

**Section sources**
- [src/tracker.py](file://src/tracker.py#L102-L103)
- [src/tracker.py](file://src/tracker.py#L52-L53)

## Troubleshooting Guide
Common issues and resolutions:
- Image format validation failures
  - Symptom: Files not processed or skipped.
  - Cause: Unsupported or corrupted image files.
  - Resolution: Ensure files are valid JPEG/PNG and readable by OpenCV.
  - Reference: [src/tracker.py](file://src/tracker.py#L14-L17)

- Sniper rule not enforced
  - Symptom: Multiple detections per station.
  - Cause: Missing break after first match.
  - Resolution: Verify the inner loop break after logging and emitting.
  - Reference: [src/tracker.py](file://src/tracker.py#L99-L100)

- WebSocket events not received
  - Symptom: UI does not update in real time.
  - Cause: Incorrect event names or missing server-side emission.
  - Resolution: Confirm server emits “new_detection” and UI listens for it.
  - References: [src/app.py](file://src/app.py#L151-L161), [templates/index.html](file://templates/index.html#L361-L364)

- SQLite logging errors
  - Symptom: Failures during log_detection.
  - Cause: Missing database initialization or incorrect paths.
  - Resolution: Ensure database initialization runs and paths are correct.
  - References: [src/database.py](file://src/database.py#L23-L74), [config.yaml](file://config.yaml#L11-L12)

- Evidence image not served
  - Symptom: Blank or broken image in detection card.
  - Cause: Incorrect image_path or missing file.
  - Resolution: Verify evidence directory and image_path format.
  - References: [src/tracker.py](file://src/tracker.py#L67-L68), [src/app.py](file://src/app.py#L51-L63)

**Section sources**
- [src/tracker.py](file://src/tracker.py#L14-L17)
- [src/tracker.py](file://src/tracker.py#L99-L100)
- [src/app.py](file://src/app.py#L151-L161)
- [templates/index.html](file://templates/index.html#L361-L364)
- [src/database.py](file://src/database.py#L23-L74)
- [config.yaml](file://config.yaml#L11-L12)
- [src/tracker.py](file://src/tracker.py#L67-L68)
- [src/app.py](file://src/app.py#L51-L63)

## Conclusion
The simulated LPR pipeline demonstrates a clean separation of concerns: Flask + SocketIO for orchestration and real-time updates, tracker for scanning and detection simulation, and SQLite for persistent logging. OpenCV is used for robust image validation, and the sniper rule ensures efficient station scanning. The UI consumes WebSocket events to provide immediate feedback. This foundation is ready to integrate a real LPRNet model in later phases, replacing the filename-based simulation with actual inference and confidence scoring.

## Appendices

### Example Matches Across Stations
- Station 01_Miyapur: [input_stations/01_Miyapur/CAR1_FRAME_00.jpg](file://input_stations/01_Miyapur/CAR1_FRAME_00.jpg)
- Station 04_Kukatpally: [input_stations/04_Kukatpally/CAR1_FRAME_03.jpg](file://input_stations/04_Kukatpally/CAR1_FRAME_03.jpg), [input_stations/04_Kukatpally/CAR2_FRAME_00.jpg](file://input_stations/04_Kukatpally/CAR2_FRAME_00.jpg)
- Station 10_SR_Nagar: [input_stations/10_SR_Nagar/CAR2_FRAME_06.jpg](file://input_stations/10_SR_Nagar/CAR2_FRAME_06.jpg)
- Station 13_IrrumManzil: [input_stations/13_IrrumManzil/CAR4_FRAME_03.jpg](file://input_stations/13_IrrumManzil/CAR4_FRAME_03.jpg)
- Station 14_Khairatabad: [input_stations/14_Khairatabad/CAR4_FRAME_04.jpg](file://input_stations/14_Khairatabad/CAR4_FRAME_04.jpg)

These examples illustrate how the filename-based matching works across stations.

**Section sources**
- [input_stations/01_Miyapur/CAR1_FRAME_00.jpg](file://input_stations/01_Miyapur/CAR1_FRAME_00.jpg)
- [input_stations/04_Kukatpally/CAR1_FRAME_03.jpg](file://input_stations/04_Kukatpally/CAR1_FRAME_03.jpg)
- [input_stations/04_Kukatpally/CAR2_FRAME_00.jpg](file://input_stations/04_Kukatpally/CAR2_FRAME_00.jpg)
- [input_stations/10_SR_Nagar/CAR2_FRAME_06.jpg](file://input_stations/10_SR_Nagar/CAR2_FRAME_06.jpg)
- [input_stations/13_IrrumManzil/CAR4_FRAME_03.jpg](file://input_stations/13_IrrumManzil/CAR4_FRAME_03.jpg)
- [input_stations/14_Khairatabad/CAR4_FRAME_04.jpg](file://input_stations/14_Khairatabad/CAR4_FRAME_04.jpg)