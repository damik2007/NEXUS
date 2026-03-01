# Computer Vision Pipeline

<cite>
**Referenced Files in This Document**
- [app.py](file://src/app.py)
- [tracker.py](file://src/tracker.py)
- [database.py](file://src/database.py)
- [config.yaml](file://config.yaml)
- [rto_database.json](file://rto_database.json)
- [PROJECT.md](file://PROJECT.md)
- [index.html](file://templates/index.html)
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
This document explains the computer vision pipeline used by the NEXUS system to track a target vehicle across 20 Hyderabad metro stations. The implementation simulates LPRNet inference using filename-based matching instead of actual neural network processing. It covers the image loading process, preprocessing steps, the target plate matching logic, confidence scoring, supported image formats, error handling, and performance considerations for batch processing and memory management.

## Project Structure
The NEXUS system organizes station imagery under input_stations with one image per station folder. The evidence folder stores confirmed hits. The tracker module scans these folders, performs filename-based matching, logs detections, and emits real-time updates via SocketIO.

```mermaid
graph TB
subgraph "NEXUS Server"
APP["src/app.py<br/>Flask + SocketIO"]
DB["src/database.py<br/>SQLite + Logging"]
CFG["config.yaml<br/>Server Config"]
RTO["rto_database.json<br/>Mock RTO Data"]
end
subgraph "Station Media"
STN["input_stations/<station>/*.jpg/.jpeg/.png"]
EVID["evidence/<timestamped_files>"]
end
APP --> DB
APP --> STN
DB --> EVID
APP --> CFG
APP --> RTO
```

**Diagram sources**
- [app.py](file://src/app.py#L1-L250)
- [database.py](file://src/database.py#L1-L177)
- [config.yaml](file://config.yaml#L1-L21)
- [rto_database.json](file://rto_database.json#L1-L215)

**Section sources**
- [PROJECT.md](file://PROJECT.md#L68-L119)
- [app.py](file://src/app.py#L51-L64)

## Core Components
- Image loader and simulator: Uses OpenCV to validate images and applies a filename-based matching algorithm to simulate LPRNet inference.
- Target plate matcher: Checks whether the target plate string exists within the filename pattern.
- Confidence scoring: Assigns a fixed high-confidence score for simulated detections.
- Evidence capture: Copies matched images to the evidence folder and logs metadata to SQLite.
- Real-time updates: Emits detection events via SocketIO for the dashboard.

**Section sources**
- [tracker.py](file://src/tracker.py#L10-L29)
- [tracker.py](file://src/tracker.py#L30-L106)
- [database.py](file://src/database.py#L77-L117)
- [app.py](file://src/app.py#L163-L201)

## Architecture Overview
The pipeline runs as follows:
- The Flask server receives a tracking request and spawns a background thread.
- The tracker scans station folders, validating images and applying filename-based matching.
- On a match, the system logs the detection, copies the image to evidence, and emits a real-time event.
- The UI listens for events and renders detection cards.

```mermaid
sequenceDiagram
participant Client as "Dashboard Client"
participant App as "src/app.py"
participant Tracker as "src/tracker.py"
participant DB as "src/database.py"
participant FS as "Filesystem"
Client->>App : "start_tracking({target_plate})"
App->>App : "spawn background thread"
App->>Tracker : "scan_for_target(target_plate)"
Tracker->>FS : "iterate input_stations/*"
Tracker->>Tracker : "run_lprnet_inference(image_path, target_plate)"
alt "Match Found"
Tracker->>FS : "copy to evidence/"
Tracker->>DB : "log_detection(..., confidence=0.98)"
Tracker-->>App : "hit dictionary"
App-->>Client : "new_detection event"
else "No Match"
Tracker-->>App : "no hit"
end
App-->>Client : "tracking_complete event"
```

**Diagram sources**
- [app.py](file://src/app.py#L163-L201)
- [tracker.py](file://src/tracker.py#L30-L106)
- [database.py](file://src/database.py#L77-L117)

## Detailed Component Analysis

### Image Loading and Validation
- The tracker uses OpenCV to read each image file and validates that the image was loaded successfully. If loading fails, the function returns early, avoiding unnecessary processing.
- Supported formats: .jpg, .jpeg, .png. The scanner filters files by extension before attempting to load.

Key behaviors:
- Early exit on invalid image data.
- Filename-based matching replaces traditional preprocessing and neural network inference.

**Section sources**
- [tracker.py](file://src/tracker.py#L10-L29)
- [tracker.py](file://src/tracker.py#L52-L56)

### Preprocessing Steps
- The simulation does not perform pixel normalization or resizing typical of LPRNet preprocessing. Instead, it relies on filename patterns to infer matches.
- The filename is converted to lowercase for case-insensitive matching.

**Section sources**
- [tracker.py](file://src/tracker.py#L15-L28)

### Target Plate Matching Logic
- The matching algorithm checks whether the target plate string exists as a substring within the filename. Matching is case-insensitive.
- The algorithm uses the station folder name to infer the vehicle identifier and frame index, enabling deterministic matching for demo purposes.

Examples of matching behavior:
- Target plate "CAR1" matches filenames containing "car1", "Car1", or "CAR1".
- Target plate "HR30K2344" matches filenames containing "hr30k2344" regardless of case.
- Partial matches are not considered; the target plate must be present as a substring.

```mermaid
flowchart TD
Start(["Start Matching"]) --> LoadImg["Load Image via OpenCV"]
LoadImg --> ImgValid{"Image Loaded?"}
ImgValid --> |No| ReturnFalse["Return False"]
ImgValid --> |Yes| Normalize["Normalize Target + Filename to Lowercase"]
Normalize --> CheckSubstr{"Is Target Substring in Filename?"}
CheckSubstr --> |Yes| ReturnTrue["Return True"]
CheckSubstr --> |No| ReturnFalse
```

**Diagram sources**
- [tracker.py](file://src/tracker.py#L10-L29)

**Section sources**
- [tracker.py](file://src/tracker.py#L10-L29)

### Confidence Scoring Mechanism
- The system assigns a fixed confidence score of 0.98 for simulated detections. This high score reflects the deterministic nature of filename-based matching in the demo environment.
- In a real LPRNet implementation, confidence would be derived from model outputs.

**Section sources**
- [tracker.py](file://src/tracker.py#L78-L79)

### Evidence Capture and Logging
- On a match, the system:
  - Generates a timestamped filename combining timestamp, target plate, station name, and original filename.
  - Copies the matched image to the evidence directory.
  - Emits a real-time event with detection metadata.
  - Logs the detection to SQLite with timestamp, plate, location, image path, and confidence.

```mermaid
sequenceDiagram
participant Tracker as "src/tracker.py"
participant FS as "Filesystem"
participant DB as "src/database.py"
Tracker->>FS : "generate timestamped filename"
Tracker->>FS : "copy image to evidence/"
Tracker->>DB : "log_detection(timestamp, detected_plate, location, image_path, confidence)"
Tracker-->>Tracker : "build hit dictionary"
```

**Diagram sources**
- [tracker.py](file://src/tracker.py#L59-L94)
- [database.py](file://src/database.py#L77-L117)

**Section sources**
- [tracker.py](file://src/tracker.py#L59-L94)
- [database.py](file://src/database.py#L77-L117)

### Real-Time Broadcasting
- The Flask server emits SocketIO events for new detections and tracking lifecycle events. The UI listens for these events to update the dashboard in real time.

**Section sources**
- [app.py](file://src/app.py#L145-L201)
- [index.html](file://templates/index.html#L220-L242)

### Sniper Rule and Batch Processing
- The tracker implements a “sniper rule”: upon the first valid match within a station, it stops scanning that station’s images and proceeds to the next station. This reduces processing overhead and aligns with the demo’s single-image-per-station structure.
- A small delay is introduced between stations to simulate processing time.

**Section sources**
- [tracker.py](file://src/tracker.py#L99-L104)

## Dependency Analysis
The pipeline depends on:
- OpenCV for image validation.
- SQLite for persistent logging.
- SocketIO for real-time updates.
- Configuration and mock RTO data for runtime settings and demonstration context.

```mermaid
graph LR
Tracker["src/tracker.py"] --> OpenCV["OpenCV (cv2)"]
Tracker --> DB["src/database.py"]
App["src/app.py"] --> Tracker
App --> DB
App --> Config["config.yaml"]
App --> RTO["rto_database.json"]
```

**Diagram sources**
- [tracker.py](file://src/tracker.py#L1-L106)
- [database.py](file://src/database.py#L1-L177)
- [app.py](file://src/app.py#L1-L250)
- [config.yaml](file://config.yaml#L1-L21)
- [rto_database.json](file://rto_database.json#L1-L215)

**Section sources**
- [app.py](file://src/app.py#L16-L21)
- [database.py](file://src/database.py#L14-L21)
- [config.yaml](file://config.yaml#L1-L21)

## Performance Considerations
- Image loading cost: Each iteration loads an image via OpenCV. For large batches, consider preloading metadata (e.g., file sizes) to skip corrupted images early.
- Memory management: Images are loaded and validated; avoid holding multiple frames in memory simultaneously. The sniper rule limits per-station scans to one match.
- Disk I/O: Evidence copying occurs only on matches. Minimizing write operations reduces I/O overhead.
- Concurrency: Background threads prevent blocking the main server loop. Ensure thread-safe access to shared resources.
- Network throughput: SocketIO broadcasts are lightweight; keep payloads minimal to reduce bandwidth usage.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Corrupted or unsupported images:
  - Symptom: Matching fails silently.
  - Cause: OpenCV cannot load the image.
  - Resolution: Verify file integrity and supported extensions (.jpg, .jpeg, .png).
- Missing evidence images in the UI:
  - Symptom: Detection cards appear but images do not load.
  - Cause: Data field mismatch between backend and frontend.
  - Resolution: Ensure the backend emits the correct field name expected by the UI.
- Port conflicts:
  - Symptom: Server fails to start on port 5001.
  - Cause: Another process holds the port.
  - Resolution: Kill the conflicting process before restarting the server.
- Sniping behavior:
  - Behavior: Only the first matching image per station is processed.
  - Intent: Demonstrates efficient single-frame targeting; adjust if multi-frame analysis is required.

**Section sources**
- [tracker.py](file://src/tracker.py#L15-L17)
- [app.py](file://src/app.py#L92-L127)
- [PROJECT.md](file://PROJECT.md#L265-L283)

## Conclusion
The NEXUS computer vision pipeline simulates LPRNet inference using filename-based matching to demonstrate vehicle tracking across metro stations. It validates images, applies a deterministic matching algorithm, logs detections, and streams results in real time. While the simulation avoids neural network processing, it preserves the core data flow and UI integration, preparing the system for future live feed integration with actual LPRNet models.