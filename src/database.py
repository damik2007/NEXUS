"""
NEXUS Database Module
Handles SQLite initialization and detection logging.
"""

import sqlite3
import os
import yaml
from pathlib import Path
from datetime import datetime
from typing import Optional, List, Dict, Any


def load_config(config_path: str = 'config.yaml') -> dict:
    """Load configuration from YAML file."""
    # Get project root (parent of src/ directory)
    project_root = Path(__file__).parent.parent
    config_full_path = project_root / config_path
    with open(config_full_path, 'r') as f:
        return yaml.safe_load(f)


def init_database(config_path: str = 'config.yaml') -> str:
    """
    Initialize the SQLite database with the detections table.

    Args:
        config_path: Path to the configuration YAML file

    Returns:
        Path to the initialized database
    """
    config = load_config(config_path)
    db_path = config.get('sqlite_db_path', 'logs/nexus_logs.db')

    # Convert to absolute path relative to project root
    project_root = Path(__file__).parent.parent
    db_full_path = project_root / db_path

    # Ensure the logs directory exists
    db_full_path.parent.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(str(db_full_path))
    cursor = conn.cursor()

    # Create the detections table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS detections (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            detected_plate TEXT NOT NULL,
            corrected_plate TEXT,
            location TEXT NOT NULL,
            image_path TEXT,
            confidence REAL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Create index on timestamp for faster queries
    cursor.execute('''
        CREATE INDEX IF NOT EXISTS idx_timestamp ON detections(timestamp)
    ''')

    # Create index on corrected_plate for faster lookups
    cursor.execute('''
        CREATE INDEX IF NOT EXISTS idx_plate ON detections(corrected_plate)
    ''')

    conn.commit()
    conn.close()

    print(f"[NEXUS] Database initialized at: {db_full_path}")
    return str(db_full_path)


def log_detection(
    db_path: str,
    detected_plate: str,
    location: str,
    corrected_plate: Optional[str] = None,
    image_path: Optional[str] = None,
    confidence: Optional[float] = None,
    timestamp: Optional[str] = None
) -> int:
    """
    Log a detection event to the database.

    Args:
        db_path: Path to the SQLite database
        detected_plate: The raw license plate string detected by OCR
        location: Metro station location identifier
        corrected_plate: The fuzzy-corrected license plate (optional)
        image_path: Path to the evidence image (optional)
        confidence: Detection confidence score (optional)
        timestamp: ISO format timestamp (optional, defaults to now)

    Returns:
        ID of the inserted record
    """
    if timestamp is None:
        timestamp = datetime.now().isoformat()

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.execute('''
        INSERT INTO detections (timestamp, detected_plate, corrected_plate, location, image_path, confidence)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (timestamp, detected_plate, corrected_plate, location, image_path, confidence))

    record_id = cursor.lastrowid
    conn.commit()
    conn.close()

    return record_id


def get_recent_detections(db_path: str, limit: int = 100) -> List[Dict[str, Any]]:
    """
    Retrieve recent detections from the database.

    Args:
        db_path: Path to the SQLite database
        limit: Maximum number of records to retrieve

    Returns:
        List of detection records as dictionaries
    """
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute('''
        SELECT * FROM detections
        ORDER BY timestamp DESC
        LIMIT ?
    ''', (limit,))

    rows = cursor.fetchall()
    conn.close()

    return [dict(row) for row in rows]


def get_detections_by_plate(db_path: str, plate_number: str) -> List[Dict[str, Any]]:
    """
    Retrieve all detections for a specific license plate.

    Args:
        db_path: Path to the SQLite database
        plate_number: License plate number to search for

    Returns:
        List of detection records as dictionaries
    """
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute('''
        SELECT * FROM detections
        WHERE corrected_plate = ? OR detected_plate = ?
        ORDER BY timestamp DESC
    ''', (plate_number, plate_number))

    rows = cursor.fetchall()
    conn.close()

    return [dict(row) for row in rows]


if __name__ == '__main__':
    # Initialize database when script is run directly
    db_path = init_database()
    print(f"[NEXUS] Database ready at: {db_path}")
