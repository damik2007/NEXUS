# Git Infrastructure Setup

<cite>
**Referenced Files in This Document**
- [PROJECT.md](file://PROJECT.md)
- [.gitignore](file://.gitignore)
- [config.yaml](file://config.yaml)
- [src/app.py](file://src/app.py)
- [src/tracker.py](file://src/tracker.py)
- [src/database.py](file://src/database.py)
- [server.log](file://server.log)
- [rto_database.json](file://rto_database.json)
</cite>

## Table of Contents
1. [Introduction](#introduction)
2. [Git Repository Foundation](#git-repository-foundation)
3. [Version Control Strategy](#version-control-strategy)
4. [Branch Management](#branch-management)
5. [Commit Workflow](#commit-workflow)
6. [Code Organization and Git Integration](#code-organization-and-git-integration)
7. [Development Workflow](#development-workflow)
8. [Repository Structure Analysis](#repository-structure-analysis)
9. [Git Configuration and Best Practices](#git-configuration-and-best-practices)
10. [Troubleshooting Git Issues](#troubleshooting-git-issues)
11. [Conclusion](#conclusion)

## Introduction

The NEXUS project requires a robust Git infrastructure setup to support its development workflow and ensure reliable version control for this autonomous spatial tracking network. This document outlines the essential Git infrastructure components, configuration strategies, and best practices for managing this Flask-based vehicle tracking system.

The project utilizes Git as a critical component for maintaining safe checkpoints and enabling rollback capabilities, as explicitly stated in the project documentation. The system's offline nature and real-time processing requirements necessitate a well-structured version control approach that supports both local development and remote collaboration.

## Git Repository Foundation

### Current Repository State

Based on the project analysis, the NEXUS repository currently lacks explicit Git configuration files, indicating that the Git infrastructure needs to be established. The repository contains 17 files with a clear Python application structure focused on vehicle tracking and surveillance.

```mermaid
graph TB
subgraph "NEXUS Repository Structure"
A[Root Directory] --> B[Source Code]
A --> C[Configuration Files]
A --> D[Data Assets]
A --> E[Documentation]
B --> B1[src/app.py]
B --> B2[src/tracker.py]
B --> B3[src/database.py]
C --> C1[config.yaml]
C --> C2[.gitignore]
D --> D1[evidence/]
D --> D2[input_stations/]
D --> D3[logs/]
D --> D4[rto_database.json]
E --> E1[PROJECT.md]
E --> E2[server.log]
end
```

**Diagram sources**
- [PROJECT.md](file://PROJECT.md#L68-L118)
- [.gitignore](file://.gitignore#L1-L11)

### Repository Initialization Requirements

The project documentation explicitly mentions Git as a version control tool, emphasizing its role in providing safe checkpoints and rollback capabilities. The current repository setup requires proper Git initialization to support the development workflow outlined in the project documentation.

**Section sources**
- [PROJECT.md](file://PROJECT.md#L46-L46)

## Version Control Strategy

### Development Phases and Git Integration

The NEXUS project follows a structured development approach with seven distinct phases, each requiring specific Git management practices:

```mermaid
flowchart TD
A[Phase 0: Ground Truth Establishment] --> B[Phase 1: Flask Foundation]
B --> C[Phase 2: SQLite Data Layer]
C --> D[Phase 3: Async Engine]
D --> E[Phase 4: Llama 3.2 Integration]
E --> F[Phase 5: 3-Pane Dashboard]
F --> G[Phase 6: Ngrok Remote Access]
G --> H[Phase 7: LPRNet Live Feed]
I[Git Commits] --> J[Safe Checkpoints]
J --> K[Rollback Capability]
K --> L[Progress Tracking]
```

**Diagram sources**
- [PROJECT.md](file://PROJECT.md#L251-L262)

### Commit Message Standards

The project maintains a structured approach to commit tracking through the PROMPT EXECUTION TRACKER, which should be integrated into the Git workflow:

| Prompt | Task | Status | Date | Git Commit Hash |
|--------|------|--------|------|-----------------|
| Prompt 0 | Repo Wiki scan → PROJECT.md ground truth | ✅ COMPLETE | 2026-03-01 | 0631314 |
| Prompt 1 | Git init + tracker.py fix + Phase 3 complete | ⏳ | — | — |
| Prompt 2 | Ngrok setup + remote access working | ⏳ | — | — |
| Prompt 3 | Llama brain + 3-pane dashboard (Phase 4+5) | ⏳ | — | — |
| Prompt 4 | Demo hardening + reset flow + dry run | ⏳ | — | — |

**Section sources**
- [PROJECT.md](file://PROJECT.md#L312-L321)

## Branch Management

### Recommended Branching Strategy

For the NEXUS project, a simplified branching strategy is recommended:

```mermaid
graph LR
A[main] --> B[feature/phase-1]
A --> C[feature/phase-2]
A --> D[feature/phase-3]
A --> E[hotfix/ui-bug]
A --> F[release/v1.0]
B --> G[tracker-fix]
C --> H[database-enhancement]
D --> I[socketio-optimization]
```

**Diagram sources**
- [PROJECT.md](file://PROJECT.md#L251-L262)

### Feature Branch Workflow

Each development phase should utilize dedicated feature branches to maintain isolation and enable parallel development:

1. **Phase-based Branching**: Create branches for each development phase
2. **Bug Fix Branches**: Isolate hotfixes from main development
3. **Release Branching**: Support versioned releases with maintenance branches

## Commit Workflow

### Daily Development Cycle

The Git workflow should integrate with the project's daily development pattern:

```mermaid
sequenceDiagram
participant Dev as Developer
participant Local as Local Repo
participant Remote as Remote Repo
participant CI as CI/CD
Dev->>Local : Make Changes
Dev->>Local : git add .
Dev->>Local : git commit -m "Task : [Description]"
Dev->>Local : git push origin feature-branch
Dev->>Remote : Create Pull Request
Remote->>CI : Automated Testing
CI-->>Remote : Tests Pass
Remote->>Local : Merge to Main
Local->>Dev : Sync with Main
```

### Commit Message Guidelines

Following the project's structured approach, commit messages should include:
- Task description
- Impact assessment
- Verification steps
- Related issue references

**Section sources**
- [PROJECT.md](file://PROJECT.md#L324-L331)

## Code Organization and Git Integration

### File Structure and Git Considerations

The NEXUS project follows a clear code organization pattern that integrates well with Git version control:

```mermaid
graph TB
subgraph "Application Layer"
A[src/] --> A1[app.py - Flask Core]
A --> A2[tracker.py - Vehicle Tracking]
A --> A3[database.py - Data Operations]
end
subgraph "Configuration Layer"
B[config.yaml] --> B1[Server Settings]
B --> B2[Database Config]
B --> B3[Processing Parameters]
end
subgraph "Data Layer"
C[evidence/] --> C1[Confidential Images]
D[input_stations/] --> D1[Metro Station Data]
E[logs/] --> E1[SQLite Database]
F[rto_database.json] --> F1[Vehicle Registry]
end
subgraph "Documentation"
G[PROJECT.md] --> G1[Project Wiki]
H[server.log] --> H1[System Logs]
end
```

**Diagram sources**
- [PROJECT.md](file://PROJECT.md#L68-L118)

### Git Ignore Configuration

The current `.gitignore` file effectively excludes development artifacts and sensitive data:

| Pattern | Purpose | Exclusion Type |
|---------|---------|----------------|
| `venv/` | Virtual environments | Development |
| `__pycache__/` | Python bytecode | Development |
| `*.pyc` | Compiled Python | Development |
| `*.pyo` | Optimized Python | Development |
| `logs/*.db` | Database files | Data |
| `evidence/*.jpg` | Evidence images | Data |
| `evidence/*.png` | Evidence images | Data |
| `.DS_Store` | macOS metadata | System |
| `*.log` | Log files | Data |
| `server.log` | Server logs | Data |

**Section sources**
- [.gitignore](file://.gitignore#L1-L11)

## Development Workflow

### Phase-based Development with Git

The NEXUS project's development workflow integrates seamlessly with Git-based version control:

```mermaid
flowchart TD
A[Start Phase] --> B[Create Feature Branch]
B --> C[Implement Features]
C --> D[Write Tests]
D --> E[Code Review]
E --> F[Commit Changes]
F --> G[Push to Remote]
G --> H[Merge to Main]
H --> I[Deploy/Verify]
I --> J[Update Documentation]
J --> K[Next Phase]
subgraph "Git Operations"
F --> F1[git add .]
F --> F2[git commit -m]
G --> G1[git push origin]
H --> H1[git merge main]
end
```

### Continuous Integration Approach

The development workflow should incorporate automated testing and validation at each phase:

1. **Automated Testing**: Unit tests for each module
2. **Integration Validation**: Cross-module compatibility checks
3. **Performance Monitoring**: Real-time processing validation
4. **Security Auditing**: Code quality and vulnerability assessment

## Repository Structure Analysis

### Component-based Architecture

The NEXUS project demonstrates excellent modularity that aligns with Git-based development practices:

```mermaid
classDiagram
class FlaskApp {
+create_app()
+main()
+routes
+socketio_events
}
class TrackerEngine {
+scan_for_target()
+run_lprnet_inference()
+process_station_data()
}
class DatabaseLayer {
+init_database()
+log_detection()
+get_detections()
+query_operations
}
class Configuration {
+load_config()
+validate_settings()
+environment_setup
}
FlaskApp --> TrackerEngine : uses
FlaskApp --> DatabaseLayer : interacts with
TrackerEngine --> DatabaseLayer : logs data
Configuration --> FlaskApp : configures
Configuration --> TrackerEngine : parameters
```

**Diagram sources**
- [src/app.py](file://src/app.py#L24-L202)
- [src/tracker.py](file://src/tracker.py#L30-L106)
- [src/database.py](file://src/database.py#L23-L177)

### Data Flow Integration

The Git infrastructure should track changes across all components while maintaining data integrity:

```mermaid
sequenceDiagram
participant User as User Input
participant App as Flask App
participant Tracker as Tracker Engine
participant DB as Database Layer
participant Git as Git System
User->>App : Target Plate Input
App->>Tracker : scan_for_target()
Tracker->>Tracker : Process Station Data
Tracker->>DB : log_detection()
DB->>Git : Commit Database Changes
Tracker->>App : Detection Results
App->>Git : Commit Code Changes
App-->>User : Real-time Updates
```

**Diagram sources**
- [src/app.py](file://src/app.py#L163-L201)
- [src/tracker.py](file://src/tracker.py#L30-L106)
- [src/database.py](file://src/database.py#L77-L117)

## Git Configuration and Best Practices

### Essential Git Configuration

For the NEXUS project, the following Git configuration is recommended:

```bash
# Core Configuration
git config --global user.name "NEXUS Development Team"
git config --global user.email "nexus@police.gov.in"

# Repository-specific Configuration
git config core.autocrlf false
git config core.filemode true
git config core.ignorecase false

# Branch Configuration
git config branch.autosetuprebase always

# Aliases for Development Workflow
git config alias.st status
git config alias.co checkout
git config alias.br branch
git config alias.ci commit
git config alias.lg "log --oneline --decorate --all"
```

### Security Considerations

Given the sensitive nature of the evidence data and surveillance capabilities, implement strict security measures:

1. **Sensitive Data Protection**: Exclude evidence files from commits
2. **Access Control**: Restrict write permissions on main branch
3. **Audit Trail**: Maintain comprehensive commit history
4. **Backup Strategy**: Regular repository backups

### Collaboration Guidelines

Establish clear guidelines for team collaboration:

```mermaid
flowchart LR
A[Team Members] --> B[Feature Requests]
B --> C[Pull Requests]
C --> D[Code Review]
D --> E[Testing]
E --> F[Approval]
F --> G[Merge to Main]
subgraph "Review Criteria"
H[Code Quality]
I[Test Coverage]
J[Documentation]
K[Security Audit]
end
D --> H
D --> I
D --> J
D --> K
```

## Troubleshooting Git Issues

### Common Development Problems

The NEXUS project faces several development challenges that require Git-based solutions:

```mermaid
flowchart TD
A[Development Issue] --> B{Problem Type}
B --> |Port Conflict| C[Port 5001 Occupied]
B --> |Database Lock| D[SQLite Concurrency]
B --> |Memory Issues| E[Large Image Processing]
B --> |Network Problems| F[Ngrok Connectivity]
C --> C1[Check Process Usage]
C1 --> C2[Kill Conflicting Process]
C2 --> C3[Restart Server]
D --> D1[Implement Connection Pooling]
D --> D2[Add Transaction Locks]
E --> E1[Optimize Image Processing]
E --> E2[Implement Caching]
F --> F1[Configure Proxy Settings]
F --> F2[Update Firewall Rules]
```

**Diagram sources**
- [server.log](file://server.log#L25-L26)

### Git Recovery Strategies

Implement comprehensive recovery procedures:

1. **Rollback to Known Good State**: Use commit hashes from the PROMPT EXECUTION TRACKER
2. **Branch Recovery**: Restore deleted feature branches from remote history
3. **Merge Conflict Resolution**: Standardized approach for resolving conflicts
4. **Repository Corruption Recovery**: Backup restoration procedures

**Section sources**
- [PROJECT.md](file://PROJECT.md#L316-L317)

## Conclusion

The NEXUS project requires a comprehensive Git infrastructure setup to support its sophisticated vehicle tracking system development. The current repository foundation provides an excellent starting point, but requires proper Git initialization and workflow establishment.

Key implementation priorities include:

1. **Repository Initialization**: Establish Git repository with proper configuration
2. **Branch Strategy**: Implement phase-based branching for development workflow
3. **Commit Standards**: Integrate with the existing PROMPT EXECUTION TRACKER
4. **Security Measures**: Protect sensitive evidence data and system configurations
5. **Collaboration Tools**: Set up pull request workflows and code review processes

The Git infrastructure will serve as the backbone for maintaining the project's safety checkpoints, enabling rapid rollback capabilities, and supporting the collaborative development of this critical law enforcement technology. Proper implementation will ensure the project's long-term maintainability and reliability in supporting real-time vehicle tracking operations.