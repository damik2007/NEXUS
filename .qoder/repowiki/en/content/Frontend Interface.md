# Frontend Interface

<cite>
**Referenced Files in This Document**
- [index.html](file://templates/index.html)
- [app.py](file://src/app.py)
- [database.py](file://src/database.py)
- [tracker.py](file://src/tracker.py)
- [config.yaml](file://config.yaml)
- [rto_database.json](file://rto_database.json)
</cite>

## Update Summary
**Changes Made**
- Added documentation for new `addMissToFeed` function and `detection_miss` event handling
- Updated detection feed rendering section to cover both detection and miss scenarios
- Enhanced visual feedback documentation with orange warning styling
- Added structured miss event payload documentation
- Updated component states to include miss handling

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
This document describes the NEXUS frontend interface focused on the real-time dashboard architecture. The dashboard is a single-page application built around a 3-pane master layout concept: a control panel for target acquisition, a detection feed displaying live detection cards, and an interactive map area designed to visualize detections spatially. The frontend communicates with the backend via SocketIO for real-time updates and integrates with a Flask server that emits detection events and serves static assets.

Key capabilities documented:
- Real-time update mechanisms using SocketIO events
- User interaction patterns for target vehicle tracking
- Responsive design and visual presentation
- DOM manipulation patterns for dynamic card rendering
- WebSocket communication lifecycle and status reporting
- Guidelines for integrating an interactive map (Leaflet.js) and marker placement logic
- Component states including loading, error, and completion feedback
- Cross-browser compatibility and performance optimization recommendations
- Style customization options and backend event integration patterns

## Project Structure
The frontend is primarily implemented in a single HTML file with embedded JavaScript and inline styles. The backend is a Flask application with SocketIO that emits events consumed by the frontend. Supporting modules include a SQLite-backed database and a tracker module that simulates detection processing.

```mermaid
graph TB
subgraph "Frontend"
UI["templates/index.html<br/>Embedded JS + Styles"]
end
subgraph "Backend"
FLASK["src/app.py<br/>Flask + SocketIO server"]
DB["src/database.py<br/>SQLite schema + helpers"]
TRK["src/tracker.py<br/>Simulation + emission"]
CFG["config.yaml<br/>Server + DB paths"]
RTO["rto_database.json<br/>Mock RTO data"]
end
UI --> |"SocketIO connect"| FLASK
FLASK --> |"emit 'new_detection'"| UI
FLASK --> |"emit 'detection_miss'"| UI
FLASK --> |"serve '/evidence/<file>'"| UI
FLASK --> |"serve '/'"| UI
FLASK --> DB
FLASK --> TRK
TRK --> DB
FLASK --> CFG
FLASK --> RTO
```

**Diagram sources**
- [index.html](file://templates/index.html#L322-L481)
- [app.py](file://src/app.py#L128-L202)
- [database.py](file://src/database.py#L23-L74)
- [tracker.py](file://src/tracker.py#L30-L105)
- [config.yaml](file://config.yaml#L1-L21)
- [rto_database.json](file://rto_database.json#L1-L215)

**Section sources**
- [index.html](file://templates/index.html#L1-L525)
- [app.py](file://src/app.py#L1-L250)
- [database.py](file://src/database.py#L1-L177)
- [tracker.py](file://src/tracker.py#L1-L132)
- [config.yaml](file://config.yaml#L1-L21)
- [rto_database.json](file://rto_database.json#L1-L215)

## Core Components
- Control Panel: Accepts a license plate input, triggers tracking, and displays status messages.
- Detection Feed: Dynamically renders detection cards with timestamp, plate, station, owner, vehicle info, and an attached evidence image. Now includes miss notifications for stations with no available footage.
- Interactive Map Area: Conceptual integration point for Leaflet.js to plot station markers as detections arrive.
- WebSocket Layer: Establishes a persistent connection, listens for tracking and detection events, and updates UI accordingly.

Real-time update mechanism:
- The backend emits two types of SocketIO events: `new_detection` for successful detections and `detection_miss` for stations with no available footage. Both events are processed by the frontend and appended to the detection feed with appropriate visual styling.

Responsive design:
- The page uses viewport meta tags, flexible containers, and CSS animations to adapt to various screen sizes while maintaining readability and visual impact.

**Section sources**
- [index.html](file://templates/index.html#L284-L320)
- [index.html](file://templates/index.html#L322-L481)
- [app.py](file://src/app.py#L145-L161)

## Architecture Overview
The frontend and backend communicate over a persistent WebSocket connection. The backend exposes HTTP routes for serving the dashboard and static assets, and emits SocketIO events for real-time updates. The system now handles both successful detections and miss notifications.

```mermaid
sequenceDiagram
participant Browser as "Browser"
participant Socket as "SocketIO Client"
participant Server as "Flask + SocketIO (app.py)"
participant Tracker as "Tracker (tracker.py)"
participant DB as "SQLite (database.py)"
Browser->>Socket : "Connect"
Socket-->>Server : "connect"
Server-->>Socket : "connected"
Browser->>Socket : "emit 'start_tracking' {target_plate}"
Server->>Server : "tracking_started"
Server-->>Socket : "emit 'tracking_started' {target_plate}"
Server->>Tracker : "scan_for_target(target_plate, simulate_detection=true, socketio)"
loop For each station
Tracker->>DB : "log_detection(...)"
Tracker-->>Server : "hit payload"
Server-->>Socket : "emit 'new_detection' {hit}"
alt No footage available
Tracker-->>Server : "miss payload"
Server-->>Socket : "emit 'detection_miss' {miss}"
end
Socket-->>Browser : "addDetectionToFeed(hit) or addMissToFeed(miss)"
end
Server-->>Socket : "emit 'tracking_complete' {target_plate, hits_found}"
Browser->>Browser : "showStatus(complete)"
```

**Diagram sources**
- [index.html](file://templates/index.html#L322-L481)
- [app.py](file://src/app.py#L128-L202)
- [tracker.py](file://src/tracker.py#L30-L105)
- [database.py](file://src/database.py#L77-L116)

## Detailed Component Analysis

### Control Panel and Interaction Flow
- Input field for license plate with uppercase normalization and Enter-key support.
- Start Tracking button initiates a SocketIO event to the backend.
- Reset Demo button performs a POST to the backend API to purge detections and evidence, then updates the UI with feedback.

```mermaid
sequenceDiagram
participant User as "User"
participant UI as "index.html"
participant Socket as "SocketIO"
participant Server as "app.py"
User->>UI : "Type plate + click Start Tracking"
UI->>UI : "normalize input"
UI->>Socket : "emit 'start_tracking' {target_plate}"
Server-->>Socket : "emit 'tracking_started'"
UI->>UI : "disable button, show active status"
User->>UI : "Click Reset Demo"
UI->>Server : "POST /api/reset"
Server-->>UI : "{status : success, ...}"
UI->>UI : "clear detection feed + show complete status"
```

**Diagram sources**
- [index.html](file://templates/index.html#L424-L480)
- [app.py](file://src/app.py#L85-L127)

**Section sources**
- [index.html](file://templates/index.html#L297-L320)
- [index.html](file://templates/index.html#L424-L480)
- [app.py](file://src/app.py#L85-L127)

### Enhanced Detection Feed Rendering and DOM Updates
- On receiving a detection event, the frontend removes the empty state if present, constructs a new detection item, and prepends it to the feed.
- On receiving a miss event, the frontend creates a specialized miss notification with orange styling and warning icon.
- Both detection and miss items are capped at a fixed number of items and support lazy-loading of evidence images where applicable.

**Updated** Added support for `detection_miss` events with orange warning styling and structured miss payloads.

```mermaid
flowchart TD
Start(["Receive SocketIO Event"]) --> EventType{"Event Type?"}
EventType --> |"new_detection"| RemoveEmpty["Remove empty-state if present"]
EventType --> |"detection_miss"| CreateMissItem["Create miss-item element"]
RemoveEmpty --> CreateItem["Create detection-item element"]
CreateMissItem --> StyleMiss["Apply orange warning styling"]
StyleMiss --> BuildMissHTML["Build innerHTML with timestamp, NO SIGNAL, station, reason"]
CreateItem --> BuildHTML["Build innerHTML with timestamp, plate, station, owner, vehicle"]
BuildHTML --> HasImage{"Has evidence_path?"}
HasImage --> |Yes| AddImage["Insert evidence image with lazy loading"]
HasImage --> |No| SkipImage["Skip image"]
AddImage --> InsertTop["Prepend to detection-log"]
SkipImage --> InsertTop
BuildMissHTML --> InsertTop
InsertTop --> TrimItems["Trim to max 20 items"]
TrimItems --> End(["Done"])
```

**Diagram sources**
- [index.html](file://templates/index.html#L379-L422)
- [index.html](file://templates/index.html#L429-L463)

**Section sources**
- [index.html](file://templates/index.html#L154-L237)
- [index.html](file://templates/index.html#L379-L422)
- [index.html](file://templates/index.html#L429-L463)

### WebSocket Event Handling and Status Feedback
- Connection status updates the WebSocket indicator with color-coded messages.
- Tracking lifecycle events update the status banner and button state.
- Error events surface user-facing messages and restore controls.
- Miss events provide visual feedback for stations with no available footage.

**Updated** Added handling for `detection_miss` events with orange warning styling.

```mermaid
sequenceDiagram
participant Socket as "SocketIO"
participant UI as "index.html"
Socket-->>UI : "connect"
UI->>UI : "ws-status = Connected (green)"
Socket-->>UI : "disconnect"
UI->>UI : "ws-status = Disconnected (red)"
Socket-->>UI : "tracking_started"
UI->>UI : "tracking-status = active"
Socket-->>UI : "tracking_complete"
UI->>UI : "tracking-status = complete (auto-clear after delay)"
Socket-->>UI : "tracking_error"
UI->>UI : "tracking-status = error"
Socket-->>UI : "detection_miss"
UI->>UI : "addMissToFeed(miss) with orange styling"
```

**Diagram sources**
- [index.html](file://templates/index.html#L332-L377)
- [index.html](file://templates/index.html#L366-L369)

**Section sources**
- [index.html](file://templates/index.html#L284-L320)
- [index.html](file://templates/index.html#L332-L377)
- [index.html](file://templates/index.html#L366-L369)

### Backend Integration and Event Emission
- The backend listens for client events, emits tracking lifecycle events, and broadcasts both detection and miss events to all clients.
- The tracker simulates detection processing and emits structured payloads that the frontend expects, including miss events for stations with no footage.

**Updated** Added `detection_miss` event emission for stations without available footage.

```mermaid
classDiagram
class AppPy {
+route "/" -> render index.html
+route "/api/reset" -> purge DB + evidence
+socket "start_tracking" -> start background scan
+socket "detection_event" -> broadcast "new_detection"
}
class TrackerPy {
+scan_for_target(target_plate, simulate_detection, socketio)
+run_lprnet_inference(image_path, target_plate)
++Emit "detection_miss" for stations with no footage
}
class DatabasePy {
+init_database()
+log_detection(...)
+get_recent_detections(...)
+get_detections_by_plate(...)
}
AppPy --> TrackerPy : "calls"
AppPy --> DatabasePy : "uses"
TrackerPy --> DatabasePy : "writes"
```

**Diagram sources**
- [app.py](file://src/app.py#L128-L202)
- [tracker.py](file://src/tracker.py#L30-L105)
- [database.py](file://src/database.py#L23-L171)

**Section sources**
- [app.py](file://src/app.py#L128-L202)
- [tracker.py](file://src/tracker.py#L30-L105)
- [database.py](file://src/database.py#L77-L116)

### Interactive Map Integration (Leaflet.js) Guidelines
Note: The current frontend does not include an interactive map. The following guidelines describe how to integrate Leaflet.js into the existing 3-pane layout.

- Map container placement: Add a dedicated map pane in the 3-pane layout alongside the control panel and detection feed.
- Initialization: Create a Leaflet map instance centered on the city with appropriate zoom level. Use a tile layer suitable for offline/CDN caching.
- Marker placement logic:
  - On each incoming detection, extract the station name and resolve its coordinates from a station-to-coords mapping.
  - Create a marker with a pulsing animation effect to indicate live detections.
  - Use different marker styles for detections vs misses (e.g., green for detections, orange for misses).
  - Append markers to a dedicated layer group for efficient management.
- Update strategy:
  - Append new markers as detections arrive.
  - Optionally remove older markers after a configurable time window to prevent clutter.
- Styling:
  - Use Leaflet's default icons or customize with small, clear icons for metro stations.
  - Ensure contrast against the dark theme by adjusting icon colors and shadows.
  - Differentiate miss markers with orange colors and warning icons.
- Responsiveness:
  - Set minimum dimensions for the map container and enable automatic resizing on window resize.
  - Avoid heavy overlays that could degrade performance during frequent updates.

[No sources needed since this section provides integration guidelines without analyzing specific files]

### Component States and User Feedback
- Loading indicators:
  - Button disabled and text updated during tracking initiation.
  - Empty state placeholder in the detection feed until the first detection arrives.
- Error handling:
  - Validation errors for missing inputs.
  - Server-side and client-side error propagation via tracking_error events.
- Completion feedback:
  - Status banner shows summary and auto-clears after a delay.
- Miss notifications:
  - Orange-styled notifications with warning icons for stations with no available footage.
  - Structured miss events include timestamp, station location, and reason information.

**Updated** Added miss notification handling with orange warning styling and structured miss payloads.

**Section sources**
- [index.html](file://templates/index.html#L342-L377)
- [index.html](file://templates/index.html#L379-L422)
- [index.html](file://templates/index.html#L429-L463)

## Dependency Analysis
The frontend depends on:
- SocketIO client library for real-time bidirectional communication.
- Inline styles for theming and responsiveness.
- Evidence image serving via a static route.

The backend depends on:
- Flask for routing and templating.
- SocketIO for real-time event broadcasting.
- SQLite for persistence.
- Tracker module for detection simulation and emission.

```mermaid
graph LR
Index["templates/index.html"] --> SocketIO["SocketIO Client"]
SocketIO --> AppPy["src/app.py"]
AppPy --> TrackerPy["src/tracker.py"]
AppPy --> DatabasePy["src/database.py"]
AppPy --> Config["config.yaml"]
AppPy --> RTO["rto_database.json"]
```

**Diagram sources**
- [index.html](file://templates/index.html#L7-L8)
- [app.py](file://src/app.py#L12-L21)
- [config.yaml](file://config.yaml#L1-L21)
- [rto_database.json](file://rto_database.json#L1-L215)

**Section sources**
- [index.html](file://templates/index.html#L7-L8)
- [app.py](file://src/app.py#L12-L21)

## Performance Considerations
- Efficient DOM updates:
  - Prepending new items and trimming to a fixed count prevents memory bloat.
  - Lazy-loading evidence images reduces initial payload and improves perceived performance.
  - Miss notifications are lightweight and don't require image loading.
- WebSocket lifecycle:
  - Connection status indicators help diagnose connectivity issues early.
  - Graceful handling of disconnects and reconnections ensures resilience.
- Rendering optimization:
  - CSS animations are minimal and hardware-accelerated where possible.
  - Avoid unnecessary reflows by batching DOM updates (e.g., constructing innerHTML before insertion).
  - Orange styling for miss notifications uses simple CSS properties for optimal performance.
- Backend throughput:
  - Background threads for tracking scans prevent blocking the event loop.
  - Simulation delays emulate realistic processing times without impacting UX.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- WebSocket connection fails:
  - Verify backend is reachable at the configured host and port.
  - Check CORS configuration and ensure the client origin is allowed.
- No detections appear:
  - Confirm the target plate is entered correctly and matches simulated filenames.
  - Ensure the evidence directory is writable and images are served via the static route.
- Reset demo does not clear data:
  - Validate database path in configuration and permissions for deletion.
  - Confirm the reset endpoint returns success and that the UI reflects the change.
- Miss notifications not appearing:
  - Verify the `detection_miss` event handler is properly registered in the frontend.
  - Check that the backend is emitting miss events for stations without footage.
  - Ensure the `addMissToFeed` function is correctly implemented and styled.

**Updated** Added troubleshooting guidance for miss notifications.

**Section sources**
- [index.html](file://templates/index.html#L322-L481)
- [app.py](file://src/app.py#L85-L127)
- [database.py](file://src/database.py#L96-L126)

## Conclusion
The NEXUS frontend delivers a streamlined, real-time command center with a focus on immediate visual feedback and responsive interaction. The SocketIO-driven detection feed provides instant updates for both successful detections and miss notifications, while the control panel enables quick target acquisition. The enhanced visual feedback system uses distinct styling to differentiate between positive detections and stations with no available footage. The existing architecture supports straightforward extension to include an interactive map for spatial visualization. By following the integration guidelines and performance recommendations, teams can enhance the dashboard with robust, scalable real-time features.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Backend WebSocket Events and Payloads
- Client emits:
  - start_tracking: { target_plate }
- Server emits:
  - tracking_started: { target_plate }
  - tracking_complete: { target_plate, hits_found }
  - tracking_error: { target_plate, error }
  - new_detection: { timestamp, detected_plate, corrected_plate, location, confidence, image_path }
  - detection_miss: { timestamp, location, reason }

**Updated** Added `detection_miss` event with structured miss payload.

**Section sources**
- [index.html](file://templates/index.html#L342-L364)
- [app.py](file://src/app.py#L163-L200)
- [tracker.py](file://src/tracker.py#L72-L97)
- [tracker.py](file://src/tracker.py#L117-L126)

### Evidence Image Serving
- The backend serves evidence images from a dedicated route, enabling lazy-loaded previews in detection cards.

**Section sources**
- [app.py](file://src/app.py#L51-L56)
- [index.html](file://templates/index.html#L396-L402)

### Configuration Reference
- Server host/port, database path, and fuzzy threshold are defined in the configuration file.

**Section sources**
- [config.yaml](file://config.yaml#L14-L16)
- [config.yaml](file://config.yaml#L11-L12)

### Miss Notification Styling
- Miss notifications use orange (#ff9800) border-left styling and gradient background.
- Warning icon (⚠️) is displayed prominently for visual emphasis.
- Structured miss payload includes timestamp, location, and reason fields.
- Miss items are treated identically to detection items in terms of feed management and capping.

**New Section** Added documentation for miss notification styling and payload structure.

**Section sources**
- [index.html](file://templates/index.html#L429-L463)
- [tracker.py](file://src/tracker.py#L117-L126)