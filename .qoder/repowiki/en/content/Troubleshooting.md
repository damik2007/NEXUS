# Troubleshooting

<cite>
**Referenced Files in This Document**
- [src/app.py](file://src/app.py)
- [src/tracker.py](file://src/tracker.py)
- [src/database.py](file://src/database.py)
- [templates/index.html](file://templates/index.html)
- [config.yaml](file://config.yaml)
- [server.log](file://server.log)
- [PROJECT.md](file://PROJECT.md)
- [rto_database.json](file://rto_database.json)
</cite>

## Table of Contents
1. [Introduction](#introduction)
2. [Common Issues and Solutions](#common-issues-and-solutions)
3. [Diagnostic Procedures](#diagnostic-procedures)
4. [Log Analysis Guide](#log-analysis-guide)
5. [Performance Troubleshooting](#performance-troubleshooting)
6. [System Health Monitoring](#system-health-monitoring)
7. [Emergency Procedures](#emergency-procedures)
8. [Preventive Measures](#preventive-measures)
9. [Best Practices for Police Command Center](#best-practices-for-police-command-center)
10. [Appendices](#appendices)

## Introduction

The NEXUS system is an offline Edge-AI Vehicle Tracking Command Center designed for police surveillance operations. This comprehensive troubleshooting guide addresses the most frequently encountered issues in the system, including function signature mismatches, infinite loop problems, port conflicts, and performance bottlenecks. The guide provides step-by-step diagnostic procedures, debugging techniques, and systematic resolution workflows tailored for the demanding environment of a police command center.

## Common Issues and Solutions

### Issue 1: Function Signature Mismatch in tracker.py

**Problem**: The `scan_for_target()` function signature in `tracker.py` doesn't match the call signature expected by `app.py`.

**Symptoms**:
- Server crashes with "unexpected keyword argument" errors
- Tracking functionality fails silently
- Error messages indicating parameter mismatch

**Root Cause**: The function signature was rewritten without considering the existing call sites in `app.py`.

**Solution**: Align the function signature with the existing call pattern:

```python
def scan_for_target(target_plate, simulate_detection=True, socketio=None, **kwargs):
```

**Verification Steps**:
1. Compare the function definition in `src/tracker.py` line 30 with the call in `src/app.py` lines 181-185
2. Ensure all parameters match exactly
3. Test the function call independently

**Section sources**
- [src/tracker.py](file://src/tracker.py#L30-L30)
- [src/app.py](file://src/app.py#L181-L185)

### Issue 2: Infinite Inner Loop Causing Duplicate Detections

**Problem**: The tracking algorithm processes multiple images per station, causing duplicate detections.

**Symptoms**:
- Multiple detections shown for the same station
- Evidence folder accumulating multiple copies
- Database filled with redundant entries

**Root Cause**: Missing break statement after the first valid detection per station.

**Solution**: Implement the "Sniper Rule" - break after the first valid hit per station:

```python
if run_lprnet_inference(img_file, target_plate):
    # ... process detection ...
    detections.append(hit)
    # CRITICAL: Sniper Rule - Max one hit per station, break the inner loop
    break
```

**Verification Steps**:
1. Check that line 100 contains `break` after detection processing
2. Verify the loop structure prevents multiple iterations per station
3. Test with known target plates to confirm single detection per station

**Section sources**
- [src/tracker.py](file://src/tracker.py#L99-L100)

### Issue 3: Port 5001 Collision Problems

**Problem**: The Flask server cannot start due to port 5001 being occupied.

**Symptoms**:
- "Address already in use" error during startup
- Server fails to bind to port 5001
- Process conflicts reported in logs

**Root Cause**: Previous server instances not properly terminated.

**Solution**: Kill the conflicting process before restarting:

```bash
# Find and kill the process using port 5001
kill -9 $(lsof -t -i:5001)
```

**Alternative Solutions**:
1. Change the port in `config.yaml` from 5001 to another available port
2. Use `lsof -i :5001` to identify the conflicting process
3. Restart the system to clear lingering connections

**Section sources**
- [server.log](file://server.log#L25-L26)
- [config.yaml](file://config.yaml#L16-L16)

### Issue 4: UI Data Field Mismatch

**Problem**: Evidence images fail to display in the dashboard despite successful detections.

**Symptoms**:
- Detection cards appear but evidence images are missing
- Console shows "undefined evidence_path" errors
- Images only appear when manually accessed via `/evidence/`

**Root Cause**: Data field name mismatch between backend and frontend:
- Backend sends `image_path` 
- Frontend expects `evidence_path`

**Solution**: Align data field names in the SocketIO event emission:

Change line 79 in `src/tracker.py` from `image_path` to `evidence_path` to match the frontend expectation.

**Verification Steps**:
1. Check the SocketIO event emission in `src/tracker.py` line 79
2. Verify the frontend expects `evidence_path` in `templates/index.html` line 398
3. Test with a known detection to confirm image rendering

**Section sources**
- [src/tracker.py](file://src/tracker.py#L79-L79)
- [templates/index.html](file://templates/index.html#L398-L398)

## Diagnostic Procedures

### Step 1: Initial System Health Check

**Procedure**:
1. Verify server status endpoint
2. Check database connectivity
3. Validate file system permissions

**Commands**:
```bash
# Check system status
curl http://localhost:5001/api/status

# Verify database file exists
ls -la logs/nexus_logs.db

# Check evidence directory permissions
ls -la evidence/
```

**Expected Results**:
- Status endpoint returns 200 OK with system information
- Database file exists and is readable
- Evidence directory is writable

### Step 2: SocketIO Connection Testing

**Procedure**:
1. Monitor WebSocket connection status
2. Test real-time event emissions
3. Verify client-server communication

**Testing Commands**:
```javascript
// In browser console
socket.emit('ping', {timestamp: Date.now()})
socket.on('pong', console.log)
```

**Expected Results**:
- Connection established within 2 seconds
- Ping/Pong responses received
- Real-time events trigger UI updates

### Step 3: Database Integrity Verification

**Procedure**:
1. Check table structure and indexes
2. Verify detection records
3. Test query performance

**SQL Commands**:
```sql
-- Check table structure
PRAGMA table_info(detections);

-- Verify indexes exist
SELECT name FROM sqlite_master WHERE type='index' AND tbl_name='detections';

-- Count total detections
SELECT COUNT(*) FROM detections;

-- Check recent detections
SELECT timestamp, detected_plate, location FROM detections ORDER BY timestamp DESC LIMIT 10;
```

**Section sources**
- [src/database.py](file://src/database.py#L47-L68)

## Log Analysis Guide

### Flask Application Logs

**Key Log Patterns to Monitor**:

**Startup Messages**:
```
[NEXUS] Initializing database...
[NEXUS] Database initialized at: /path/to/logs/nexus_logs.db
[NEXUS] Server Configuration:
  - Host: 0.0.0.0
  - Port: 5001
  - Database: /path/to/logs/nexus_logs.db
```

**Connection Events**:
```
[NEXUS] Client connected
[NEXUS] Client disconnected
```

**Error Messages**:
```
[NEXUS] Tracking error: [error details]
[NEXUS] Reset error: [error details]
```

**Interpretation Guidelines**:
- Look for "Address already in use" to identify port conflicts
- Monitor "[NEXUS] Tracking error" for detection failures
- Watch for database connection errors

### SocketIO Connection Issues

**Common Error Patterns**:

**Connection Failure**:
```
Error: websocket error
Error: connection error
```

**Resolution Steps**:
1. Verify server is running on correct port
2. Check firewall settings
3. Test with different browsers
4. Review CORS configuration

**Debugging Commands**:
```javascript
// Enable SocketIO debugging
socket.io.opts.transports = ['websocket'];
socket.io.opts.reconnection = true;
```

### Database Access Problems

**Error Types and Solutions**:

**Database Lock Errors**:
```
database is locked
OperationalError: database is locked
```

**Solutions**:
1. Ensure single database connection
2. Check for concurrent write operations
3. Verify file permissions

**Schema Mismatch Errors**:
```
no such column: [column_name]
```

**Solutions**:
1. Reinitialize database with `init_database()`
2. Check migration scripts
3. Verify column definitions

**Section sources**
- [server.log](file://server.log#L1-L27)

## Performance Troubleshooting

### Slow Detection Processing

**Symptoms**:
- Long delays between station scans
- UI freezes during tracking
- High CPU utilization

**Root Causes**:
1. Excessive sleep intervals between stations
2. Large image files causing I/O bottlenecks
3. Database write contention

**Optimization Strategies**:
1. **Reduce Processing Delays**: Modify the 0.5-second sleep interval to 0.1 seconds for faster iteration
2. **Image Optimization**: Compress images before processing to reduce I/O time
3. **Database Batch Writes**: Implement batch insertions instead of individual writes

**Monitoring Commands**:
```bash
# Monitor system resources
top -p $(pgrep python)

# Check disk I/O
iotop -p $(pgrep python)

# Monitor network traffic
iftop
```

### Memory Leaks Detection

**Symptoms**:
- Gradual memory consumption increase
- System slowdown over extended periods
- Out of memory errors

**Detection Methods**:
1. **Monitor Memory Usage**: Use `ps aux | grep python` to track RSS memory
2. **Profile Memory Allocation**: Use Python's `memory_profiler` package
3. **Check for Circular References**: Review object lifecycle management

**Prevention Measures**:
1. Ensure proper cleanup of image objects
2. Close database connections promptly
3. Implement garbage collection triggers

### Real-time Communication Delays

**Symptoms**:
- Delayed detection notifications
- Stuttering dashboard updates
- Variable latency in SocketIO events

**Optimization Techniques**:
1. **Reduce Emission Frequency**: Batch multiple detections before emitting
2. **Optimize Image Transmission**: Compress evidence images before sending
3. **Implement Connection Pooling**: Reuse SocketIO connections

**Performance Monitoring**:
```javascript
// Measure event latency
socket.on('new_detection', function(data) {
    const latency = Date.now() - data.timestamp;
    console.log('Detection latency:', latency, 'ms');
});
```

## System Health Monitoring

### Database Integrity Checks

**Weekly Maintenance Tasks**:
1. **Table Integrity**: Run `PRAGMA integrity_check` to verify database consistency
2. **Index Optimization**: Rebuild indexes if fragmentation detected
3. **Vacuum Operations**: Perform `VACUUM` to reclaim space

**Automated Monitoring Script**:
```sql
-- Check database statistics
PRAGMA integrity_check;
SELECT count(*) FROM detections;
SELECT date('now') as last_check, count(*) as total_records FROM detections;
```

### Evidence Storage Management

**Storage Monitoring**:
1. **Disk Space**: Monitor evidence directory growth
2. **File Count**: Track number of stored images
3. **Age Analysis**: Identify stale evidence files

**Cleanup Procedures**:
1. **Automatic Cleanup**: Implement retention policies (e.g., 30-day expiry)
2. **Manual Purge**: Use `/api/reset` endpoint for complete cleanup
3. **Backup Verification**: Ensure evidence backups are intact

**Storage Optimization**:
```bash
# Check evidence directory size
du -sh evidence/

# Find largest files
find evidence/ -type f -exec du -h {} \; | sort -hr | head -10
```

### Service Availability Verification

**Health Check Endpoints**:
1. **System Status**: `GET /api/status` - comprehensive system information
2. **Database Health**: Test database connectivity and query performance
3. **File System**: Verify access to evidence and station directories

**Automated Health Checks**:
```bash
#!/bin/bash
# health_check.sh
echo "Checking NEXUS system health..."

# Check port availability
if lsof -Pi :5001 -sTCP_LISTEN -t >/dev/null; then
    echo "✓ Port 5001 is available"
else
    echo "✗ Port 5001 is not available"
fi

# Check database file
if [ -f "logs/nexus_logs.db" ]; then
    echo "✓ Database file exists"
else
    echo "✗ Database file missing"
fi

# Check evidence directory
if [ -d "evidence/" ]; then
    echo "✓ Evidence directory accessible"
else
    echo "✗ Evidence directory inaccessible"
fi

echo "Health check complete"
```

**Section sources**
- [src/app.py](file://src/app.py#L72-L83)
- [src/database.py](file://src/database.py#L119-L170)

## Emergency Procedures

### System Recovery from Critical Failures

**Procedure 1: Complete System Reset**
1. Stop all running processes
2. Clear database and evidence files
3. Restart the application

**Command Sequence**:
```bash
# Stop running processes
pkill -f python

# Clear database
rm logs/nexus_logs.db

# Clear evidence
rm evidence/*

# Restart server
python src/app.py
```

**Procedure 2: Database Corruption Recovery**
1. Backup current database
2. Reinitialize database schema
3. Restore data from backup if available

**Recovery Commands**:
```bash
# Backup current database
cp logs/nexus_logs.db logs/nexus_logs.db.backup.$(date +%Y%m%d_%H%M%S)

# Reinitialize database
python -c "from src.database import init_database; init_database()"

# Restart application
python src/app.py
```

**Procedure 3: Port Conflict Resolution**
1. Identify conflicting process
2. Terminate the process
3. Verify port availability
4. Restart server

**Conflict Resolution**:
```bash
# Find process using port 5001
lsof -i :5001

# Kill the process
kill -9 $(lsof -t -i:5001)

# Verify port is free
netstat -tulpn | grep :5001

# Restart server
python src/app.py
```

### Data Corruption Handling

**Detection of Corruption**:
1. **Integrity Check Failures**: `PRAGMA integrity_check` returns errors
2. **Query Failures**: SQL queries throw exceptions
3. **Application Crashes**: Unexpected shutdowns during database operations

**Recovery Steps**:
1. **Isolate Corrupted Database**: Move corrupted file to safe location
2. **Restore from Backup**: Use timestamped backup if available
3. **Manual Repair**: Recreate database schema and restore essential data
4. **Validation**: Run integrity checks after repair

**Prevention Measures**:
1. Regular database backups
2. Graceful shutdown procedures
3. Database maintenance scripts

### Complete System Reset for Demonstration Preparation

**Preparation Checklist**:
1. **Data Purge**: Clear all detection records and evidence files
2. **Configuration Reset**: Restore default settings
3. **Environment Cleanup**: Remove temporary files and logs
4. **Service Restart**: Restart all system components

**Reset Commands**:
```bash
# Access the reset endpoint
curl -X POST http://localhost:5001/api/reset

# Or use the web interface
# Navigate to dashboard and click "Reset Demo"
```

**Post-Reset Verification**:
1. Confirm database is empty: `SELECT COUNT(*) FROM detections;`
2. Verify evidence directory is empty: `ls evidence/`
3. Check system status: `GET /api/status`
4. Test basic functionality: Start tracking with known plate

**Section sources**
- [src/app.py](file://src/app.py#L85-L126)

## Preventive Measures

### Code Quality and Stability

**Code Review Standards**:
1. **Signature Consistency**: Always verify function signatures match call sites
2. **Error Handling**: Implement comprehensive exception handling
3. **Resource Management**: Ensure proper cleanup of files and connections
4. **Logging**: Add meaningful debug and error messages

**Static Analysis Tools**:
1. **Python Linting**: Use `pylint` or `flake8` for code quality
2. **Type Checking**: Implement `mypy` for type safety
3. **Security Scanning**: Regular vulnerability assessments

### System Monitoring and Alerts

**Monitoring Setup**:
1. **Resource Monitoring**: CPU, memory, disk, and network usage
2. **Application Metrics**: Request rates, error rates, and response times
3. **Database Health**: Connection pool status and query performance
4. **File System**: Disk space and permission monitoring

**Alert Configuration**:
1. **Threshold Alerts**: Notify on resource usage exceeding limits
2. **Health Checks**: Automated periodic system verification
3. **Error Logging**: Centralized error tracking and reporting
4. **Backup Verification**: Confirmation of successful backup operations

### Environmental Controls

**Physical Environment**:
1. **Power Management**: Uninterruptible power supply for continuous operation
2. **Temperature Control**: Adequate cooling for server hardware
3. **Network Reliability**: Redundant network connections
4. **Security Measures**: Physical and digital security controls

**Operational Procedures**:
1. **Scheduled Maintenance**: Regular system updates and cleaning
2. **Backup Rotation**: Automated backup and rotation procedures
3. **Documentation**: Comprehensive operational and maintenance procedures
4. **Training**: Regular training for operators and maintenance personnel

## Best Practices for Police Command Center

### Operational Excellence

**Mission-Critical Operations**:
1. **Redundancy Planning**: Multiple backup systems for critical components
2. **Failover Procedures**: Automatic switching to backup systems
3. **Communication Protocols**: Clear escalation procedures for critical issues
4. **Documentation Standards**: Complete operational and maintenance documentation

**Security and Compliance**:
1. **Access Control**: Role-based access to system components
2. **Audit Trails**: Comprehensive logging of all system activities
3. **Data Protection**: Secure handling and storage of sensitive information
4. **Compliance**: Adherence to law enforcement standards and regulations

**Training and Preparedness**:
1. **Operator Training**: Comprehensive training for system operators
2. **Incident Response**: Well-defined procedures for various failure scenarios
3. **Drills and Exercises**: Regular testing of emergency procedures
4. **Knowledge Transfer**: Documentation and mentorship programs

### Continuous Improvement

**Performance Optimization**:
1. **Regular Profiling**: Ongoing performance monitoring and optimization
2. **Technology Updates**: Keeping software and hardware current
3. **Process Refinement**: Continuous improvement of operational procedures
4. **Feedback Integration**: Incorporating lessons learned from incidents

**Reliability Engineering**:
1. **Fault Tolerance**: Designing systems to handle component failures
2. **Graceful Degradation**: Maintaining essential functions during partial failures
3. **Predictive Maintenance**: Using analytics to anticipate and prevent failures
4. **Resilience Testing**: Regular testing of system resilience under stress

## Appendices

### Quick Reference: Common Error Messages

**Port Conflicts**:
- "Address already in use"
- "Port 5001 is in use by another program"
- Solution: `kill -9 $(lsof -t -i:5001)`

**Database Issues**:
- "database is locked"
- "no such column: [column]"
- "unable to open database file"
- Solution: Check permissions and restart service

**SocketIO Problems**:
- "websocket error"
- "connection error"
- "transport error"
- Solution: Check network connectivity and firewall settings

### Emergency Contact Information

**Technical Support**:
- Primary: [Primary Support Contact]
- Secondary: [Secondary Support Contact]
- After Hours: [On-Call Support Number]

**System Administrator**:
- [System Administrator Name]
- [Contact Information]
- [Response Time承诺]

### Appendix A: Configuration Reference

**Default Settings**:
- Server Host: 0.0.0.0
- Server Port: 5001
- Database Path: logs/nexus_logs.db
- Evidence Directory: evidence/
- Station Directory: input_stations/

**Configuration Validation**:
1. Verify all paths exist and are accessible
2. Check file permissions for write access
3. Test database connectivity
4. Validate network connectivity

**Section sources**
- [config.yaml](file://config.yaml#L14-L21)
- [src/database.py](file://src/database.py#L33-L42)