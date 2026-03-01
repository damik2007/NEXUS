import cv2
import numpy as np
import time
import shutil
from pathlib import Path
from datetime import datetime

from src.database import log_detection, load_config

def run_lprnet_inference(image_path, target_plate):
    """
    Simulate AI Inference using LPRNet.
    Reads the image and returns True if it matches the target_plate.
    """
    try:
        img = cv2.imread(str(image_path))
        if img is None:
            return False
    except Exception:
        return False
        
    # Simulate finding the actual target car based on filename
    target_lower = str(target_plate).lower()
    filename_lower = image_path.name.lower()
    
    # If the target plate string is in the filename, it's a match
    # Example: target_plate "CAR1" matches "CAR1_FRAME_03.jpg"
    if target_lower in filename_lower:
        return True
        
    return False

def scan_for_target(target_plate, simulate_detection=True, socketio=None, **kwargs):
    """
    Scan through all station folders to track a specific vehicle.
    """
    base_dir = Path(__file__).parent.parent
    stations_dir = base_dir / "input_stations"
    evidence_dir = base_dir / "evidence"
    
    evidence_dir.mkdir(parents=True, exist_ok=True)
    
    config = load_config()
    db_path = str(base_dir / config.get('sqlite_db_path', 'logs/nexus_logs.db'))
    
    detections = []
    
    if not stations_dir.exists():
        return detections
        
    for station_folder in sorted(stations_dir.iterdir()):
        if not station_folder.is_dir():
            continue
            
        hit_found = False
        iso_timestamp = datetime.now().isoformat()
        
        for img_file in sorted(station_folder.iterdir()):
            if img_file.is_file() and img_file.suffix.lower() in ['.jpg', '.jpeg', '.png']:
                
                # Run the inference
                if run_lprnet_inference(img_file, target_plate):
                    # Sniper Rule: Match found, log it and break!
                    hit_found = True
                    
                    # Create timestamped filename
                    timestamp_str = datetime.now().strftime('%Y%m%d_%H%M%S')
                    new_filename = f"{timestamp_str}_{target_plate}_{station_folder.name}_{img_file.name}"
                    evidence_path = evidence_dir / new_filename
                    
                    # Copy to evidence folder
                    try:
                        shutil.copy2(img_file, evidence_path)
                    except Exception as e:
                        print(f"[NEXUS] Error copying evidence: {e}")
                        continue
                    
                    # Format web path
                    web_evidence_path = f"/evidence/{new_filename}"
                    
                    iso_timestamp = datetime.now().isoformat()
                    
                    # Build hit dictionary EXACTLY as UI expects
                    hit = {
                        "timestamp": iso_timestamp,
                        "detected_plate": target_plate,
                        "corrected_plate": target_plate,
                        "location": station_folder.name,
                        "confidence": 0.98,
                        "evidence_path": web_evidence_path
                    }
                    
                    # Log to database
                    try:
                        log_detection(
                            db_path=db_path,
                            detected_plate=target_plate,
                            location=station_folder.name,
                            corrected_plate=target_plate,
                            image_path=web_evidence_path,
                            confidence=0.98,
                            timestamp=iso_timestamp
                        )
                    except Exception as e:
                        print(f"[NEXUS] Error logging detection: {e}")
                    
                    detections.append(hit)
                    
                    # Emit socket event
                    if socketio:
                        socketio.emit('new_detection', hit)
                        print(f"[NEXUS] HIT: {station_folder.name} — evidence_path set")
                        
                    # CRITICAL: Sniper Rule - Max one hit per station, break the inner loop
                    break
                    
        # If no hit found in this station, emit a miss event
        if not hit_found:
            miss = {
                "timestamp": iso_timestamp,
                "location": station_folder.name,
                "reason": "NO SIGNAL — No footage available"
            }
            if socketio:
                socketio.emit('detection_miss', miss)
                print(f"[NEXUS] MISS: {station_folder.name} — no CAR image found")
        
        # Simulate neural network processing time between stations
        time.sleep(0.5)
        
    return detections
