# Getting Started

<cite>
**Referenced Files in This Document**
- [PROJECT.md](file://PROJECT.md)
- [config.yaml](file://config.yaml)
- [src/app.py](file://src/app.py)
- [src/database.py](file://src/database.py)
- [src/tracker.py](file://src/tracker.py)
- [templates/index.html](file://templates/index.html)
- [rto_database.json](file://rto_database.json)
- [.claude/settings.local.json](file://.claude/settings.local.json)
- [start_nexus.sh](file://start_nexus.sh)
</cite>

## Update Summary
**Changes Made**
- Added new Quick Start section with automated startup workflow using `start_nexus.sh`
- Integrated Ngrok setup instructions with one-time authentication configuration
- Enhanced verification checklist to include `/health` endpoint verification
- Updated demo day procedures to leverage new monitoring capabilities
- Added comprehensive Ngrok configuration guidance for remote access setup

## Table of Contents
1. [Introduction](#introduction)
2. [Prerequisites](#prerequisites)
3. [Installation](#installation)
4. [Quick Start](#quick-start)
5. [Basic Usage](#basic-usage)
6. [Architecture Overview](#architecture-overview)
7. [Detailed Component Analysis](#detailed-component-analysis)
8. [Dependency Analysis](#dependency-analysis)
9. [Troubleshooting Guide](#troubleshooting-guide)
10. [Security Considerations](#security-considerations)
11. [Verification Checklist](#verification-checklist)
12. [Conclusion](#conclusion)

## Introduction
NEXUS is an offline Edge-AI Vehicle Tracking Command Center designed to simulate a police CCTV surveillance grid across 20 Hyderabad metro stations. It tracks a target vehicle in real-time using simulated license plate recognition, logs detections to a local SQLite database, and streams live updates to a browser-based dashboard via WebSocket. The system is fully offline, requiring no cloud dependencies, and supports remote access via Ngrok for demonstration purposes.

## Prerequisites
- **Python 3.8 or newer** (verified working with Python 3.12)
- **Operating system**: macOS, Linux, or Windows (tested on macOS)
- **Version Control**: Git 2.0 or newer (required for repository management)
- **Hardware requirements**:
  - CPU: Modern x86_64 or ARM64 processor
  - RAM: Minimum 8 GB recommended for smooth operation
  - Disk: At least 2 GB free space for SQLite database and evidence images
  - Network: Local WiFi for dashboard access; optional internet for Ngrok tunnel setup
- **Internet connectivity** is required only for Ngrok tunnel creation during remote access setup

**Section sources**
- [PROJECT.md](file://PROJECT.md#L15-L29)
- [config.yaml](file://config.yaml#L14-L16)

## Installation
Follow these steps to set up the NEXUS system locally with Git workflow integration:

### Step 1: Prepare the Environment
1. **Ensure required software is installed**
   - Python 3.8+ (verify: `python --version`)
   - Git 2.0+ (verify: `git --version`)
   - Virtual environment support

2. **Create a new Git repository (if starting fresh)**
   ```bash
   # Initialize a new Git repository
   git init
   
   # Create and configure .gitignore
   echo "venv/" >> .gitignore
   echo "__pycache__/" >> .gitignore
   echo "*.pyc" >> .gitignore
   echo "logs/*.db" >> .gitignore
   echo "evidence/" >> .gitignore
   echo ".DS_Store" >> .gitignore
   echo ".env" >> .gitignore
   
   # Stage and commit initial files
   git add .
   git commit -m "Initial commit: NEXUS system setup"
   ```

### Step 2: Clone or Copy the Repository
1. **Option A: Clone from existing repository**
   ```bash
   git clone <repository-url>
   cd NEXUS
   ```

2. **Option B: Copy existing project**
   - Place the NEXUS project folder in a convenient location
   - Initialize Git if not already present
   - Create appropriate .gitignore file

### Step 3: Set up Virtual Environment
1. **Create virtual environment**
   ```bash
   python -m venv venv
   ```

2. **Activate virtual environment**
   - **macOS/Linux**: `source venv/bin/activate`
   - **Windows**: `venv\Scripts\activate`

3. **Upgrade pip**
   ```bash
   pip install --upgrade pip
   ```

### Step 4: Install Dependencies
```bash
pip install flask flask-socketio flask-cors opencv-python numpy pyyaml
```

### Step 5: Verify Configuration
1. **Check config.yaml settings**
   ```bash
   # Verify expected settings:
   # server_host: 0.0.0.0 (for remote access)
   # server_port: 5001
   # sqlite_db_path: logs/nexus_logs.db
   # rto_database_path: rto_database.json
   # fuzzy_match_threshold: 0.6
   ```

2. **Initialize the database**
   ```bash
   python -m src.database
   # Confirm SQLite database exists at logs/nexus_logs.db
   ```

### Step 6: Prepare Input Data
1. **Ensure input_stations directory exists**
   - Contains 20 Hyderabad metro station subfolders
   - Each station folder contains JPG images

2. **Create initial Git commit**
   ```bash
   git add .
   git commit -m "Setup: Virtual environment, dependencies, and database initialization"
   ```

### Step 7: Launch the Server
```bash
python src/app.py
# Server will initialize database and start on http://0.0.0.0:5001
```

**Section sources**
- [config.yaml](file://config.yaml#L1-L21)
- [src/database.py](file://src/database.py#L23-L74)
- [src/app.py](file://src/app.py#L205-L245)

## Quick Start
Complete this checklist to launch NEXUS with automated startup workflow and access the dashboard:

### Automated Startup with Ngrok Integration

**Updated** Added new automated startup workflow using `start_nexus.sh` script with built-in health checking and Ngrok tunnel setup.

1. **Configure Ngrok (One-time Setup)**
   ```bash
   # Sign up at https://dashboard.ngrok.com/signup
   # Get your authtoken from https://dashboard.ngrok.com/get-started/your-authtoken
   ngrok config add-authtoken YOUR_NGROK_TOKEN
   ```

2. **Launch the Complete System**
   ```bash
   ./start_nexus.sh
   ```
   
   The script will:
   - Kill any ghost processes on port 5001
   - Activate virtual environment
   - Start Flask server in background
   - Verify server health via `/health` endpoint
   - Automatically start Ngrok tunnel
   - Display the public HTTPS URL for remote access

3. **Access the Dashboard**
   - **Local Access**: `http://localhost:5001`
   - **Remote Access**: Use the Ngrok HTTPS URL displayed in terminal
   - **Health Check**: `http://localhost:5001/health` (returns JSON status)

4. **Perform Initial Tracking**
   - Enter license plate (e.g., HR30K2344)
   - Click "Start Tracking" to scan all stations
   - Watch real-time detections appear

5. **Review Evidence**
   - Evidence images copied to evidence/ folder
   - Access via `/evidence/<filename>` URL

**Section sources**
- [start_nexus.sh](file://start_nexus.sh#L1-L42)
- [src/app.py](file://src/app.py#L71-L79)
- [templates/index.html](file://templates/index.html#L322-L324)
- [src/tracker.py](file://src/tracker.py#L30-L105)

## Basic Usage
Demonstrate the system with these steps:

1. **Target vehicle entry**
   - Use control panel input field
   - Supported format: alphanumeric characters (e.g., HR30K2344)

2. **Tracking initiation**
   - Click "Start Tracking" or press Enter
   - System scans all 20 station folders
   - Logs confirmed detections

3. **Evidence review**
   - Each detection shows timestamp, station, vehicle info
   - Evidence images stored in evidence/ directory

4. **Demo reset**
   - Use "Reset Demo" button to clear database and evidence
   - Prepares system for another demonstration

**Section sources**
- [templates/index.html](file://templates/index.html#L424-L438)
- [src/app.py](file://src/app.py#L85-L126)

## Architecture Overview
The NEXUS system follows a modular architecture with clear separation of concerns:

```mermaid
graph TB
subgraph "Client Side"
Browser["Web Browser"]
Dashboard["Dashboard UI<br/>index.html"]
End User["End User Devices"]
end
subgraph "Server Side"
FlaskApp["Flask App<br/>src/app.py"]
SocketIO["SocketIO<br/>Real-time Events"]
Tracker["Tracker<br/>src/tracker.py"]
Database["SQLite Database<br/>logs/nexus_logs.db"]
Evidence["Evidence Storage<br/>evidence/"]
end
subgraph "Automation Layer"
StartupScript["Startup Script<br/>start_nexus.sh"]
Ngrok["Ngrok Tunnel<br/>Remote Access"]
HealthCheck["Health Endpoint<br/>/health"]
end
Browser --> Dashboard
Dashboard --> SocketIO
SocketIO --> FlaskApp
FlaskApp --> Tracker
Tracker --> Database
Tracker --> Evidence
FlaskApp --> Database
StartupScript --> FlaskApp
StartupScript --> HealthCheck
StartupScript --> Ngrok
```

**Diagram sources**
- [src/app.py](file://src/app.py#L24-L202)
- [src/tracker.py](file://src/tracker.py#L30-L105)
- [src/database.py](file://src/database.py#L23-L74)
- [templates/index.html](file://templates/index.html#L322-L324)
- [start_nexus.sh](file://start_nexus.sh#L1-L42)

## Detailed Component Analysis

### Flask Application Core
The Flask application serves as the central hub for HTTP requests, WebSocket connections, and static file serving:

```mermaid
classDiagram
class FlaskApp {
+create_app() AppSocketIO
+main() void
+route("/") index
+route("/health") health
+route("/api/status") api_status
+route("/api/reset") reset_demo
+route("/evidence/<path>") serve_evidence
+route("/stations/<path>") serve_stations
+socketio_on("start_tracking") handle_start_tracking
+socketio_on("detection_event") handle_detection
+socketio_on("connect") handle_connect
+socketio_on("disconnect") handle_disconnect
}
class SocketIO {
+emit(event, data)
+on(event, handler)
}
FlaskApp --> SocketIO : "manages"
```

**Diagram sources**
- [src/app.py](file://src/app.py#L24-L202)

**Section sources**
- [src/app.py](file://src/app.py#L24-L202)

### Database Layer
The SQLite database stores detection logs with optimized indexing for performance:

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
- [src/database.py](file://src/database.py#L46-L57)

**Section sources**
- [src/database.py](file://src/database.py#L23-L171)

### Tracking Engine
The tracker performs simulated license plate recognition across station folders:

```mermaid
flowchart TD
Start([Start Tracking]) --> ValidatePlate["Validate Target Plate"]
ValidatePlate --> InitScan["Initialize Scan"]
InitScan --> IterateStations["Iterate Station Folders"]
IterateStations --> CheckFiles["Check Image Files"]
CheckFiles --> RunInference["Run LPRNet Inference"]
RunInference --> IsMatch{"Plate Matches?"}
IsMatch --> |Yes| LogDetection["Log to Database"]
IsMatch --> |No| NextFile["Next File"]
LogDetection --> CopyEvidence["Copy to Evidence Folder"]
CopyEvidence --> EmitEvent["Emit WebSocket Event"]
EmitEvent --> SniperRule["Apply Sniper Rule<br/>Break After First Hit"]
SniperRule --> NextStation["Next Station"]
NextFile --> CheckFiles
NextStation --> IterateStations
IterateStations --> Complete([Complete])
```

**Diagram sources**
- [src/tracker.py](file://src/tracker.py#L30-L105)

**Section sources**
- [src/tracker.py](file://src/tracker.py#L10-L105)

## Dependency Analysis
The system relies on several key libraries for its functionality:

```mermaid
graph TB
NEXUS["NEXUS System"]
subgraph "Core Dependencies"
Flask["Flask"]
SocketIO["Flask-SocketIO"]
CORS["Flask-CORS"]
YAML["PyYAML"]
end
subgraph "Computer Vision"
OpenCV["OpenCV (cv2)"]
NumPy["NumPy"]
end
subgraph "Data Layer"
SQLite["SQLite"]
end
subgraph "Frontend"
SocketIOClient["Socket.IO Client"]
Leaflet["Leaflet.js (via CDN)"]
end
subgraph "Automation"
Ngrok["Ngrok CLI"]
ShellScript["Shell Script"]
end
NEXUS --> Flask
NEXUS --> SocketIO
NEXUS --> CORS
NEXUS --> YAML
NEXUS --> OpenCV
NEXUS --> NumPy
NEXUS --> SQLite
NEXUS --> SocketIOClient
NEXUS --> Leaflet
NEXUS --> Ngrok
NEXUS --> ShellScript
```

**Diagram sources**
- [src/app.py](file://src/app.py#L12-L14)
- [src/tracker.py](file://src/tracker.py#L1-L8)
- [config.yaml](file://config.yaml#L1-L21)
- [start_nexus.sh](file://start_nexus.sh#L1-L42)

**Section sources**
- [src/app.py](file://src/app.py#L12-L14)
- [src/tracker.py](file://src/tracker.py#L1-L8)
- [config.yaml](file://config.yaml#L1-L21)

## Troubleshooting Guide

### Common Setup Issues

**Port 5001 Conflict**
```bash
# Kill process using port 5001
# macOS/Linux:
kill -9 $(lsof -t -i:5001)
# Windows:
# Task Manager: End process using port 5001
```

**Virtual Environment Issues**
```bash
# Recreate virtual environment
rm -rf venv
python -m venv venv
source venv/bin/activate  # macOS/Linux
# venv\Scripts\activate    # Windows
pip install --upgrade pip
pip install flask flask-socketio flask-cors opencv-python numpy pyyaml
```

**Missing Dependencies**
```bash
pip install flask flask-socketio flask-cors opencv-python numpy pyyaml
```

**Database Initialization Failure**
```bash
python -m src.database
# Verify logs/nexus_logs.db exists and is writable
```

**Git Workflow Issues**
```bash
# Check repository status
git status

# View commit history
git log --oneline

# Create feature branch
git checkout -b feature/new-tracking

# Stage and commit changes
git add .
git commit -m "Add new tracking feature"

# Push to remote
git push origin feature/new-tracking

# Merge feature branch
git checkout main
git merge feature/new-tracking
git push origin main
```

**Ngrok Configuration Issues**
```bash
# One-time Ngrok setup (required for remote access)
# Sign up at https://dashboard.ngrok.com/signup
# Get token: https://dashboard.ngrok.com/get-started/your-authtoken
ngrok config add-authtoken YOUR_NGROK_TOKEN

# Start tunnel
./start_nexus.sh

# Use generated HTTPS URL for remote access
```

**Health Endpoint Issues**
```bash
# Test health endpoint
curl http://localhost:5001/health

# Expected response:
{
  "status": "NEXUS ONLINE",
  "server": "Hyderabad Police HQ",
  "version": "1.0"
}
```

**Section sources**
- [PROJECT.md](file://PROJECT.md#L161-L164)
- [src/app.py](file://src/app.py#L238-L245)

## Security Considerations
For secure local and remote deployment:

- **Local Deployment Security**
  - Bind to localhost only for development: `server_host: 127.0.0.1`
  - Use firewall rules to restrict access to trusted networks
  - Regularly backup the SQLite database

- **Remote Access Security**
  - Ngrok provides HTTPS encryption for public tunnels
  - Limit access to authorized users only
  - Monitor connection logs and disconnect inactive sessions
  - Change default credentials and secrets in production environments

- **Data Protection**
  - Store sensitive evidence images in encrypted storage
  - Implement access controls for the evidence directory
  - Regularly audit database entries and access logs

- **Git Security Practices**
  - Use `.gitignore` to prevent sensitive files from being tracked
  - Commit only non-sensitive configuration changes
  - Use environment variables for secrets
  - Regularly review commit history for sensitive data exposure

**Section sources**
- [config.yaml](file://config.yaml#L14-L16)
- [PROJECT.md](file://PROJECT.md#L27-L28)

## Verification Checklist
Complete these steps to ensure proper system operation:

### Server Startup Verification
- **[ ] Terminal shows "NEXUS Core is ONLINE" message**
- **[ ] Server binds to `http://0.0.0.0:5001`**
- **[ ] Database initializes successfully**
- **[ ] Health endpoint responds: `http://localhost:5001/health`**

### Dashboard Access Verification
- **[ ] Browser loads index.html without errors**
- **[ ] WebSocket connects successfully**
- **[ ] Control panel displays properly**

### Tracking Functionality Verification
- **[ ] Target plate input accepts valid license plates**
- **[ ] Tracking starts without errors**
- **[ ] Detections appear in real-time**
- **[ ] Evidence images are generated**

### Database Operations Verification
- **[ ] Detections logged to SQLite database**
- **[ ] Database queries return expected results**
- **[ ] Reset functionality clears data and files**

### Git Workflow Verification
- **[ ] Repository initialized with proper .gitignore**
- **[ ] Initial commit created**
- **[ ] Feature branches can be created and merged**
- **[ ] Remote repository configured (optional)**

### Remote Access Verification (Optional)
- **[ ] Ngrok tunnel establishes successfully**
- **[ ] Dashboard accessible via public URL**
- **[ ] WebSocket maintains connection remotely**
- **[ ] Health endpoint accessible remotely**

### Automated Startup Verification
- **[ ] `start_nexus.sh` script executes successfully**
- **[ ] Ghost processes on port 5001 are terminated**
- **[ ] Virtual environment activates automatically**
- **[ ] Flask server runs in background**
- **[ ] Health check passes automatically**
- **[ ] Ngrok tunnel starts automatically**

**Section sources**
- [src/app.py](file://src/app.py#L205-L245)
- [templates/index.html](file://templates/index.html#L322-L324)
- [src/database.py](file://src/database.py#L23-L74)
- [start_nexus.sh](file://start_nexus.sh#L21-L28)

## Conclusion
NEXUS provides a robust foundation for demonstrating autonomous spatial tracking capabilities using offline AI technologies. By following this guide, you can successfully deploy the system, configure remote access via Ngrok, and perform real-time vehicle tracking demonstrations. The modular architecture ensures maintainability and extensibility for future enhancements including live camera feeds and advanced analytics.

The integration of Git workflow practices ensures proper version control, collaborative development, and safe rollback capabilities. Regular commits, feature branching, and proper .gitignore configuration will help maintain a clean and organized development environment for ongoing enhancements to the NEXUS system.

**Updated** The new automated startup workflow with `start_nexus.sh` significantly simplifies the deployment process, while the `/health` endpoint provides reliable monitoring capabilities for production deployments. The enhanced verification checklist ensures comprehensive system validation, making it easier to prepare for demonstration scenarios and maintain system reliability.