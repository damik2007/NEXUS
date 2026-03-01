# Routing System

<cite>
**Referenced Files in This Document**
- [app.py](file://src/app.py)
- [index.html](file://templates/index.html)
- [config.yaml](file://config.yaml)
- [database.py](file://src/database.py)
- [tracker.py](file://src/tracker.py)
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

## Introduction
This document provides comprehensive coverage of the Flask routing system implementation for the NEXUS autonomous spatial tracking network. It documents all HTTP routes, static file serving, API endpoints, template rendering, and WebSocket integration. The routing system serves the main dashboard, exposes JSON APIs for status and reset operations, and provides static file access for evidence and station media. It also integrates with the frontend dashboard through SocketIO for real-time updates.

## Project Structure
The routing system is centered around a Flask application factory that configures routes, CORS, and SocketIO. Templates are served from the project root's templates directory, while static assets are served from dedicated routes for evidence and station media. Configuration is loaded from a YAML file to control server behavior and database paths.

```mermaid
graph TB
subgraph "Application"
FlaskApp["Flask App<br/>create_app()"]
TemplateFolder["Template Folder<br/>templates/index.html"]
SocketIO["SocketIO Instance"]
end
subgraph "Routes"
Dashboard["Route: '/'<br/>render_template('index.html')"]
EvidenceRoute["Route: '/evidence/<path:filename>'<br/>send_from_directory(evidence)"]
StationsRoute["Route: '/stations/<path:filename>'<br/>send_from_directory(stations)"]
StatusAPI["Route: '/api/status'<br/>jsonify(status)"]
ResetAPI["Route: '/api/reset'<br/>POST: clear DB + evidence"]
end
subgraph "Static Assets"
EvidenceDir["Directory: evidence/"]
StationsDir["Directory: input_stations/"]
end
subgraph "Configuration"
ConfigFile["config.yaml<br/>server_host, server_port,<br/>sqlite_db_path, rto_database_path"]
end
FlaskApp --> Dashboard
FlaskApp --> EvidenceRoute
FlaskApp --> StationsRoute
FlaskApp --> StatusAPI
FlaskApp --> ResetAPI
FlaskApp --> SocketIO
TemplateFolder --> Dashboard
EvidenceRoute --> EvidenceDir
StationsRoute --> StationsDir
FlaskApp --> ConfigFile
```

**Diagram sources**
- [app.py](file://src/app.py#L24-L202)
- [index.html](file://templates/index.html#L1-L484)
- [config.yaml](file://config.yaml#L1-L21)

**Section sources**
- [app.py](file://src/app.py#L24-L202)
- [index.html](file://templates/index.html#L1-L484)
- [config.yaml](file://config.yaml#L1-L21)

## Core Components
- Flask Application Factory: Creates and configures the Flask app, sets up CORS, initializes SocketIO, and defines all routes.
- Route Definitions: 
  - Main dashboard route renders the index template.
  - Static file serving routes for evidence and station media.
  - API endpoints for system status and demo reset.
- Template Rendering: The index template is rendered by the main route and contains JavaScript for SocketIO communication and UI updates.
- Configuration: YAML-based configuration controls server host/port, database paths, and fuzzy matching thresholds.

Key implementation patterns:
- Route decorators define URL patterns and HTTP methods.
- Parameter handling uses Flask's path converters for dynamic filenames.
- Response formatting uses JSON for API endpoints and HTML for template rendering.
- CORS is enabled globally for cross-origin access.

**Section sources**
- [app.py](file://src/app.py#L24-L202)
- [index.html](file://templates/index.html#L66-L481)
- [config.yaml](file://config.yaml#L14-L21)

## Architecture Overview
The routing system integrates HTTP endpoints with real-time WebSocket events. The Flask app serves the dashboard and static assets, exposes JSON APIs, and broadcasts detection events via SocketIO. The frontend dashboard connects to SocketIO to receive live updates and interacts with the reset API.

```mermaid
sequenceDiagram
participant Browser as "Browser"
participant Flask as "Flask App"
participant Template as "index.html"
participant SocketIO as "SocketIO"
participant Tracker as "scan_for_target()"
participant DB as "SQLite Database"
Browser->>Flask : GET /
Flask->>Template : render_template('index.html')
Template-->>Browser : HTML + JS
Browser->>SocketIO : connect
SocketIO-->>Browser : connected
Browser->>SocketIO : emit('start_tracking', {target_plate})
SocketIO->>Tracker : start tracking
Tracker->>DB : log_detection()
DB-->>Tracker : success
Tracker->>SocketIO : emit('new_detection', hit)
SocketIO-->>Browser : new_detection
Browser->>Flask : POST /api/reset
Flask-->>Browser : JSON {status, message, records_cleared, files_removed}
```

**Diagram sources**
- [app.py](file://src/app.py#L66-L202)
- [index.html](file://templates/index.html#L322-L481)
- [tracker.py](file://src/tracker.py#L30-L106)
- [database.py](file://src/database.py#L77-L117)

## Detailed Component Analysis

### Main Dashboard Route (/)
- Purpose: Serves the primary dashboard interface.
- Implementation: Uses Flask's render_template to serve index.html.
- Template Integration: The template includes SocketIO client library and JavaScript for real-time updates.
- Frontend Integration: The template listens for SocketIO events and updates the UI dynamically.

Response characteristics:
- Content-Type: text/html
- Template rendering: Uses the configured template folder.

**Section sources**
- [app.py](file://src/app.py#L66-L69)
- [index.html](file://templates/index.html#L1-L484)

### Static File Serving Routes

#### Evidence Route (/evidence/<path:filename>)
- Purpose: Serves evidence images stored under the evidence directory.
- Implementation: Uses Flask's send_from_directory to securely serve files from the evidence path.
- Security: Restricts access to the evidence directory only.
- URL Pattern: Dynamic filename path captured via path converter.

Response characteristics:
- Content-Type: Determined by file extension.
- Access Control: Only files within the evidence directory are accessible.

**Section sources**
- [app.py](file://src/app.py#L51-L56)

#### Station Media Route (/stations/<path:filename>)
- Purpose: Serves station images and videos from the input_stations directory.
- Implementation: Similar to evidence route, uses send_from_directory for controlled access.
- Scope: Limited to station media files only.

Response characteristics:
- Content-Type: Determined by file extension.
- Access Control: Only files within the input_stations directory are accessible.

**Section sources**
- [app.py](file://src/app.py#L58-L63)

### API Endpoints

#### Status Endpoint (/api/status)
- Purpose: Provides system status information as JSON.
- Implementation: Returns a JSON object containing system metadata, server configuration, and database paths.
- Data Sources: Configuration loaded from YAML file.

JSON Response structure:
- Fields: system, status, host, port, database, rto_database, fuzzy_threshold
- Content-Type: application/json

**Section sources**
- [app.py](file://src/app.py#L71-L83)
- [config.yaml](file://config.yaml#L14-L21)

#### Reset Endpoint (/api/reset)
- Purpose: Clears detection logs and removes evidence images for demo reset.
- Implementation: 
  - Deletes all records from the detections table.
  - Removes JPEG/PNG files from the evidence directory.
  - Returns structured JSON response with operation results.
- HTTP Method: POST
- Error Handling: Catches exceptions and returns error JSON with HTTP 500 status.

JSON Response (Success):
- Fields: status, message, records_cleared, files_removed

JSON Response (Error):
- Fields: status, message

**Section sources**
- [app.py](file://src/app.py#L85-L127)

### Template Rendering
- Template Location: templates/index.html
- Rendering: Flask render_template('index.html') in the main route.
- Frontend Features:
  - SocketIO client connection and event handling.
  - Real-time detection feed updates.
  - Reset demo functionality via fetch API.
  - Responsive design with CSS styling.

Integration points:
- Evidence images are embedded using constructed URLs from detection data.
- WebSocket events drive UI updates without page reloads.

**Section sources**
- [app.py](file://src/app.py#L66-L69)
- [index.html](file://templates/index.html#L322-L481)

### Route Decorators and Parameter Handling
- Route Decorators: @app.route for HTTP routes; @socketio.on for WebSocket events.
- Parameter Handling:
  - Path converter <path:filename> captures entire path segments for static files.
  - Request parsing for JSON bodies in API endpoints.
- Response Formatting:
  - JSON responses for API endpoints using jsonify.
  - HTML responses for template rendering.

CORS Configuration:
- Global CORS enabled for all origins.
- SocketIO configured with cors_allowed_origins="*" for local network access.

**Section sources**
- [app.py](file://src/app.py#L40-L49)
- [app.py](file://src/app.py#L51-L127)

## Dependency Analysis
The routing system depends on configuration, database operations, and the tracking engine. The Flask app orchestrates these dependencies and exposes them through HTTP and WebSocket interfaces.

```mermaid
graph TB
FlaskApp["src/app.py"]
Config["config.yaml"]
Template["templates/index.html"]
Database["src/database.py"]
Tracker["src/tracker.py"]
FlaskApp --> Config
FlaskApp --> Template
FlaskApp --> Database
FlaskApp --> Tracker
Tracker --> Database
```

**Diagram sources**
- [app.py](file://src/app.py#L20-L21)
- [config.yaml](file://config.yaml#L1-L21)
- [database.py](file://src/database.py#L14-L21)
- [tracker.py](file://src/tracker.py#L8)

**Section sources**
- [app.py](file://src/app.py#L20-L21)
- [database.py](file://src/database.py#L14-L21)
- [tracker.py](file://src/tracker.py#L8)

## Performance Considerations
- Static File Serving: Using send_from_directory ensures efficient file delivery and prevents directory traversal.
- Database Operations: SQLite operations in the reset endpoint are synchronous; consider batching for large datasets.
- WebSocket Scalability: SocketIO with threading mode supports concurrent connections; monitor resource usage under load.
- Template Rendering: Minimal processing in the main route; heavy logic is handled by JavaScript in the frontend.

## Troubleshooting Guide
Common issues and resolutions:
- Static File Access Denied: Verify file paths and ensure files exist in the evidence or input_stations directories.
- API Reset Fails: Check database permissions and path configuration; review server logs for detailed error messages.
- WebSocket Disconnections: Confirm SocketIO configuration and network connectivity; verify CORS settings.
- Template Rendering Issues: Ensure the template folder path is correctly set in the Flask app configuration.

**Section sources**
- [app.py](file://src/app.py#L85-L127)
- [config.yaml](file://config.yaml#L11-L16)

## Conclusion
The Flask routing system for NEXUS provides a clean separation of concerns: HTTP routes for dashboard and API access, static file serving for evidence and station media, and WebSocket integration for real-time updates. The system is designed for simplicity and offline operation, with configuration-driven behavior and straightforward JSON APIs. The frontend dashboard integrates seamlessly with the backend through SocketIO, enabling live tracking updates and demo reset functionality.