"""
NEXUS Flask & SocketIO Core
Main application server for the Autonomous Spatial Tracking Network.
"""

import os
import sys
import shutil
import threading
import sqlite3
from pathlib import Path
from flask import Flask, jsonify, send_from_directory, render_template, request
from flask_socketio import SocketIO, emit
from flask_cors import CORS

# Add project root to path for imports
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.database import init_database, load_config
from src.tracker import scan_for_target
from src.intel_brain import query_brain


def create_app():
    """
    Flask Application Factory.
    Creates and configures the Flask app with SocketIO.
    """
    # Configure Flask with templates folder at project root
    app = Flask(__name__, template_folder=str(project_root / 'templates'))

    # Load configuration
    config = load_config()

    # Flask configuration
    app.config['SECRET_KEY'] = os.environ.get('NEXUS_SECRET_KEY', 'nexus-dev-secret-key')
    app.config['DEBUG'] = os.environ.get('NEXUS_DEBUG', 'False').lower() == 'true'

    # Enable CORS for cross-device access
    CORS(app)

    # Initialize SocketIO with CORS allowed for all origins (local WiFi network access)
    socketio = SocketIO(
        app,
        cors_allowed_origins="*",
        async_mode='threading',
        logger=app.config['DEBUG'],
        engineio_logger=app.config['DEBUG']
    )

    # Static route for evidence folder
    @app.route('/evidence/<path:filename>')
    def serve_evidence(filename):
        """Serve evidence images directly from the evidence folder."""
        evidence_path = project_root / 'evidence'
        return send_from_directory(evidence_path, filename)

    # Static route for input_stations folder (metro station images/videos)
    @app.route('/stations/<path:filename>')
    def serve_stations(filename):
        """Serve station images/videos from the input_stations folder."""
        stations_path = project_root / 'input_stations'
        return send_from_directory(stations_path, filename)

    # Main dashboard page
    @app.route('/')
    def index():
        """Serve the main NEXUS dashboard."""
        return render_template('index.html')

    # Health check endpoint for Ngrok and monitoring
    @app.route('/health')
    def health():
        """Simple health check endpoint."""
        return jsonify({
            "status": "NEXUS ONLINE",
            "server": "Hyderabad Police HQ",
            "version": "1.0"
        })

    # API endpoint for system status
    @app.route('/api/status')
    def api_status():
        """Detailed system status endpoint."""
        return jsonify({
            "system": "NEXUS",
            "status": "operational",
            "host": config.get('server_host', '0.0.0.0'),
            "port": config.get('server_port', 5000),
            "database": config.get('sqlite_db_path', 'logs/nexus_logs.db'),
            "rto_database": config.get('rto_database_path', 'rto_database.json'),
            "fuzzy_threshold": config.get('fuzzy_match_threshold', 0.6)
        })

    # API endpoint for demo reset
    @app.route('/api/reset', methods=['POST'])
    def reset_demo():
        """
        Reset the demo environment by clearing all detection logs
        and removing evidence images.
        """
        try:
            # Get database path
            db_path = project_root / config.get('sqlite_db_path', 'logs/nexus_logs.db')

            # Clear the detections table
            conn = sqlite3.connect(str(db_path))
            cursor = conn.cursor()
            cursor.execute('DELETE FROM detections;')
            conn.commit()
            conn.close()

            # Clear evidence folder
            evidence_path = project_root / 'evidence'
            deleted_count = 0
            if evidence_path.exists():
                for file in evidence_path.iterdir():
                    if file.is_file() and file.suffix.lower() in ['.jpg', '.jpeg', '.png']:
                        file.unlink()
                        deleted_count += 1

            print(f'[NEXUS] Demo reset: {cursor.rowcount} records cleared, {deleted_count} evidence files removed')

            return jsonify({
                "status": "success",
                "message": "Demo environment purged.",
                "records_cleared": cursor.rowcount,
                "files_removed": deleted_count
            })

        except Exception as e:
            print(f'[NEXUS] Reset error: {e}')
            return jsonify({
                "status": "error",
                "message": str(e)
            }), 500

    # SocketIO event handlers
    @socketio.on('connect')
    def handle_connect():
        """Handle client connection."""
        print('[NEXUS] Client connected:', )
        emit('connected', {'message': 'Connected to NEXUS Core'})

    # --- NEW ROUTES: Intel Brain + RTO Lookup ---

    @app.route('/api/intel', methods=['POST'])
    def api_intel():
        """Send a question to NEXUS Tactical AI (Llama 3.2 via Ollama)."""
        data = request.get_json(force=True)
        question = data.get('question', '').strip()
        plate = data.get('plate', None)

        if not question:
            return jsonify({"answer": "No question provided.", "status": "error"}), 400

        answer = query_brain(question, plate=plate)

        if "temporarily offline" in answer.lower():
            return jsonify({"answer": answer, "status": "degraded"})

        return jsonify({"answer": answer, "status": "ok"})

    @app.route('/api/rto/<plate>')
    def api_rto(plate):
        """Look up a plate number in the RTO database."""
        import json as _json
        rto_path = project_root / 'rto_database.json'
        try:
            with open(rto_path, 'r') as f:
                rto_data = _json.load(f)
        except Exception as e:
            return jsonify({"error": f"Could not load RTO database: {e}"}), 500

        plate_upper = plate.strip().upper()
        vehicles = rto_data.get('vehicles', {})

        if plate_upper in vehicles:
            return jsonify(vehicles[plate_upper])

        return jsonify({
            "error": "Plate not in NEXUS database",
            "known_plates": ["HR30K2344", "HR26DG7793", "HR26DF9390", "HR26EA7905"]
        }), 404

    @socketio.on('disconnect')
    def handle_disconnect():
        """Handle client disconnection."""
        print('[NEXUS] Client disconnected')

    @socketio.on('ping')
    def handle_ping(data):
        """Handle ping events for latency testing."""
        emit('pong', {'timestamp': data.get('timestamp'), 'server': 'nexus'})

    @socketio.on('detection_event')
    def handle_detection(data):
        """
        Handle real-time detection events from edge devices.
        Broadcasts detection to all connected clients.
        """
        print(f'[NEXUS] Detection received: {data}')

        # Broadcast to all connected clients (dashboard updates)
        emit('new_detection', {
            'timestamp': data.get('timestamp'),
            'detected_plate': data.get('detected_plate'),
            'corrected_plate': data.get('corrected_plate'),
            'location': data.get('location'),
            'confidence': data.get('confidence'),
            'image_path': data.get('image_path')
        })

    @socketio.on('start_tracking')
    def handle_start_tracking(data):
        """
        Start a forensic tracking scan for a target plate.
        Runs in a background thread to avoid blocking the server.
        """
        target_plate = data.get('target_plate', '').strip().upper()

        if not target_plate:
            emit('tracking_error', {'message': 'No target plate provided'})
            return

        print(f'[NEXUS] Starting tracking for: {target_plate}')
        emit('tracking_started', {'target_plate': target_plate})

        # Start forensic scan in a background thread
        def run_scan():
            try:
                results = scan_for_target(
                    target_plate=target_plate,
                    simulate_detection=True,
                    socketio=socketio
                )
                # Emit completion event
                socketio.emit('tracking_complete', {
                    'target_plate': target_plate,
                    'hits_found': len(results)
                })
            except Exception as e:
                print(f'[NEXUS] Tracking error: {e}')
                socketio.emit('tracking_error', {
                    'target_plate': target_plate,
                    'error': str(e)
                })

        # Launch scan in background thread
        scan_thread = threading.Thread(target=run_scan, daemon=True)
        scan_thread.start()

    return app, socketio


def main():
    """Main entry point for the NEXUS server."""
    print("=" * 60)
    print("  NEXUS | AUTONOMOUS SPATIAL TRACKING NETWORK")
    print("  Phase 1: Foundation & State Management")
    print("=" * 60)

    # Initialize database
    print("\n[NEXUS] Initializing database...")
    db_path = init_database()

    # Load configuration
    config = load_config()
    host = config.get('server_host', '0.0.0.0')
    port = config.get('server_port', 5000)

    # Create Flask app and SocketIO instance
    app, socketio = create_app()

    print(f"\n[NEXUS] Server Configuration:")
    print(f"  - Host: {host}")
    print(f"  - Port: {port}")
    print(f"  - Database: {db_path}")
    print(f"  - CORS: Enabled for all origins")
    print(f"  - Evidence serving: /evidence/<filename>")
    print(f"  - Station media serving: /stations/<filename>")

    print("\n" + "=" * 60)
    print("  NEXUS Core is ONLINE")
    print(f"  Access the server at: http://{host}:{port}")
    print("=" * 60 + "\n")

    # Run the server
    socketio.run(
        app,
        host=host,
        port=port,
        debug=app.config['DEBUG'],
        use_reloader=False,  # Prevent double initialization
        allow_unsafe_werkzeug=True  # Required for production deployment
    )


if __name__ == '__main__':
    main()
