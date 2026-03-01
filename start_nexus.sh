#!/bin/bash
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "🔴  NEXUS — Booting Police Server"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

# Kill any ghost process on port 5001
kill -9 $(lsof -t -i:5001) 2>/dev/null
echo "✅ Port 5001 cleared"

# Activate virtual environment
cd "$(dirname "$0")"
source venv/bin/activate
echo "✅ Virtual environment active"

# Start Flask server in background
python src/app.py &
FLASK_PID=$!
sleep 2
echo "✅ NEXUS server running (PID: $FLASK_PID)"

# Verify server started
curl -s http://localhost:5001/health > /dev/null
if [ $? -eq 0 ]; then
    echo "✅ Health check passed"
else
    echo "❌ Server failed to start — check app.py"
    exit 1
fi

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "🌐  Starting Ngrok tunnel..."
echo "    Share the HTTPS URL below with"  
echo "    the officer's device"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "⚠️  NOTE: First time setup requires Ngrok authtoken"
echo "    Get your token: https://dashboard.ngrok.com/get-started/your-authtoken"
echo "    Then run: ngrok config add-authtoken YOUR_TOKEN"
echo ""
ngrok http 5001
