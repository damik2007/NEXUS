import cv2
import numpy as np
import time
import shutil
import random
from pathlib import Path
from datetime import datetime, timedelta

from src.database import log_detection, load_config

# Plate to CAR mapping for simulation mode
# Maps real plate numbers to CAR files in input_stations folders
PLATE_MAP = {
    "HR30K2344":  "CAR1",  # White Hyundai Santro
    "HR26DG7793": "CAR2",  # Black Ford Endeavour
    "HR26DF9390": "CAR3",  # Red Hyundai Creta
    "HR26EA7905": "CAR4"   # White Hyundai i20
}

# Known plates for error messages
KNOWN_PLATES = list(PLATE_MAP.keys())

# Real Hyderabad metro station GPS coordinates
STATION_COORDS = {
    "01_Miyapur":       {"lat": 17.4947, "lng": 78.3996},
    "02_JNTU":          {"lat": 17.4979, "lng": 78.3944},
    "03_KPHB":          {"lat": 17.4916, "lng": 78.3890},
    "04_Kukatpally":    {"lat": 17.4928, "lng": 78.4063},
    "05_Balanagar":     {"lat": 17.4756, "lng": 78.4234},
    "06_Moosapet":      {"lat": 17.4587, "lng": 78.4289},
    "07_BharatNagar":   {"lat": 17.4489, "lng": 78.4378},
    "08_Erragadda":     {"lat": 17.4456, "lng": 78.4456},
    "09_ESI_Hospital":  {"lat": 17.4389, "lng": 78.4489},
    "10_SR_Nagar":      {"lat": 17.4378, "lng": 78.4534},
    "11_Ameerpet":      {"lat": 17.4345, "lng": 78.4489},
    "12_Punjagutta":    {"lat": 17.4234, "lng": 78.4567},
    "13_IrrumManzil":   {"lat": 17.4156, "lng": 78.4623},
    "14_Khairatabad":   {"lat": 17.4089, "lng": 78.4678},
    "15_LakdiKaPul":    {"lat": 17.4023, "lng": 78.4712},
    "16_Assembly":      {"lat": 17.3967, "lng": 78.4745},
    "17_Nampally":      {"lat": 17.3912, "lng": 78.4756},
    "18_GandhiBhavan":  {"lat": 17.3856, "lng": 78.4789},
    "19_OsmaniaMedical": {"lat": 17.3789, "lng": 78.4823},
    "20_LBNagar":       {"lat": 17.3478, "lng": 78.5534},
}

# Default Hyderabad center coordinates
DEFAULT_COORDS = {"lat": 17.3850, "lng": 78.4867}

def run_lprnet_inference(image_path, car_type):
    """
    Simulate AI Inference using LPRNet.
    Reads the image and returns True if it matches the specific CAR type.
    """
    try:
        img = cv2.imread(str(image_path))
        if img is None:
            return False
    except Exception:
        return False
        
    # Look for specific CAR type in filename (e.g., CAR1, CAR2, etc.)
    filename_lower = image_path.name.lower()
    car_type_lower = car_type.lower()
    
    if car_type_lower in filename_lower:
        return True
        
    return False

def scan_for_target(target_plate, simulate_detection=True, socketio=None, **kwargs):
    """
    Scan through all station folders to track a specific vehicle.
    Uses PLATE_MAP to map real plate numbers to CAR files.
    """
    base_dir = Path(__file__).parent.parent
    stations_dir = base_dir / "input_stations"
    evidence_dir = base_dir / "evidence"
    
    evidence_dir.mkdir(parents=True, exist_ok=True)
    
    config = load_config()
    db_path = str(base_dir / config.get('sqlite_db_path', 'logs/nexus_logs.db'))
    
    detections = []
    
    # Check if plate is in our database
    if target_plate not in PLATE_MAP:
        error_msg = f"Plate not in NEXUS database. Known targets: {', '.join(KNOWN_PLATES)}"
        if socketio:
            socketio.emit('tracking_error', {
                'target_plate': target_plate,
                'error': error_msg
            })
        print(f"[NEXUS] ERROR: {error_msg}")
        return detections
    
    # Get the CAR type to search for
    car_type = PLATE_MAP[target_plate]
    print(f"[NEXUS] Tracking {target_plate} → searching for {car_type} files")
    
    if not stations_dir.exists():
        return detections
    
    # Generate realistic travel timestamps
    # All detections happened YESTERDAY starting at 10:00 AM
    # This creates a believable demo narrative of past events
    yesterday = datetime.now() - timedelta(days=1)
    base_time = yesterday.replace(hour=10, minute=0, second=0, microsecond=0)
    cumulative_minutes = 0
        
    for station_folder in sorted(stations_dir.iterdir()):
        if not station_folder.is_dir():
            continue
        
        # Calculate realistic timestamp for this station
        # Each station is 12-18 minutes travel time apart (cumulative)
        travel_gap = random.randint(12, 18)
        cumulative_minutes += travel_gap
        station_time = base_time + timedelta(minutes=cumulative_minutes)
        iso_timestamp = station_time.isoformat()
        timestamp_str = station_time.strftime('%Y%m%d_%H%M%S')
        
        hit_found = False
        
        for img_file in sorted(station_folder.iterdir()):
            if img_file.is_file() and img_file.suffix.lower() in ['.jpg', '.jpeg', '.png']:
                
                # Run the inference with specific CAR type
                if run_lprnet_inference(img_file, car_type):
                    # Sniper Rule: Match found, log it and break!
                    hit_found = True
                    
                    # Create timestamped filename using station_time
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
                    
                    # Get station coordinates
                    coords = STATION_COORDS.get(station_folder.name, DEFAULT_COORDS)

                    # Build hit dictionary EXACTLY as UI expects
                    hit = {
                        "timestamp": iso_timestamp,
                        "detected_plate": target_plate,
                        "corrected_plate": target_plate,
                        "location": station_folder.name,
                        "confidence": 0.98,
                        "evidence_path": web_evidence_path,
                        "lat": coords["lat"],
                        "lng": coords["lng"]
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
                        print(f"[NEXUS] HIT: {station_folder.name} at {station_time.strftime('%H:%M')} — evidence_path set")
                        
                    # CRITICAL: Sniper Rule - Max one hit per station, break the inner loop
                    break
                    
        # If no hit found in this station, emit a miss event
        if not hit_found:
            miss_coords = STATION_COORDS.get(station_folder.name, DEFAULT_COORDS)
            miss = {
                "timestamp": iso_timestamp,
                "location": station_folder.name,
                "reason": f"Target {target_plate} not detected",
                "lat": miss_coords["lat"],
                "lng": miss_coords["lng"]
            }
            if socketio:
                socketio.emit('detection_miss', miss)
                print(f"[NEXUS] MISS: {station_folder.name} at {station_time.strftime('%H:%M')} — no {car_type} image found")
        
        # Simulate neural network processing time between stations
        time.sleep(0.2)
        
    return detections
