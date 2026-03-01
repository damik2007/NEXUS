"""
NEXUS Intel Brain
Llama 3.2 integration via Ollama for tactical AI queries.
"""

import json
import sqlite3
import requests
from pathlib import Path
from src.database import load_config


OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL_NAME = "llama3.2"

SYSTEM_PROMPT = (
    "You are NEXUS Tactical AI, a police intelligence system analyst. "
    "You only answer questions about vehicle detection data provided to you. "
    "Be precise, professional, and concise. "
    "Always refer to the vehicle by its plate number."
)


def _get_all_detections():
    """Read ALL rows from nexus_logs.db."""
    project_root = Path(__file__).parent.parent
    config = load_config()
    db_path = str(project_root / config.get('sqlite_db_path', 'logs/nexus_logs.db'))

    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM detections ORDER BY timestamp ASC')
    rows = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return rows


def _format_context(detections):
    """Format detection records into a context string for Llama."""
    if not detections:
        return "NEXUS Detection Log:\nNo detections recorded yet."

    lines = ["NEXUS Detection Log:"]
    for det in detections:
        line = (
            f"Target vehicle {det.get('corrected_plate') or det.get('detected_plate')} "
            f"detected at {det.get('location')} "
            f"on {det.get('timestamp')} "
            f"with {det.get('confidence', 0):.0%} confidence. "
            f"Evidence: {det.get('image_path', 'N/A')}"
        )
        lines.append(line)
    return "\n".join(lines)


def query_brain(user_question, plate=None):
    """
    Send a question to Llama 3.2 via Ollama with all detection data as context.

    Args:
        user_question: The user's natural language question
        plate: Optional plate number to filter detections

    Returns:
        Text response from Llama
    """
    detections = _get_all_detections()

    # Filter by plate if provided
    if plate:
        plate_upper = plate.strip().upper()
        filtered = [
            d for d in detections
            if d.get('corrected_plate') == plate_upper or d.get('detected_plate') == plate_upper
        ]
        # Use filtered if any matches, otherwise use all
        if filtered:
            detections = filtered

    context = _format_context(detections)
    user_message = f"{context}\n\nQuestion: {user_question}"

    try:
        response = requests.post(
            OLLAMA_URL,
            json={
                "model": MODEL_NAME,
                "messages": [
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": user_message}
                ],
                "stream": False
            },
            timeout=30
        )
        response.raise_for_status()
        data = response.json()
        return data.get("message", {}).get("content", "No response from NEXUS AI.")

    except requests.exceptions.Timeout:
        return "NEXUS AI temporarily offline. Refer to detection log manually."
    except requests.exceptions.ConnectionError:
        return "NEXUS AI temporarily offline. Refer to detection log manually."
    except Exception as e:
        print(f"[NEXUS] Intel brain error: {e}")
        return "NEXUS AI temporarily offline. Refer to detection log manually."
