#!/bin/bash
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "🔴 NEXUS — Booting Police Server"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

# Prevent Mac Mini from sleeping
caffeinate -i &
echo "✅ Sleep prevention active"

# Kill any ghost process on port 5001
kill -9 $(lsof -t -i:5001) 2>/dev/null
echo "✅ Port 5001 cleared"

# Activate virtual environment
cd "$(dirname "$0")"
source venv/bin/activate
echo "✅ Virtual environment active"

# Start Flask with auto-restart
echo "✅ Starting Flask with auto-restart..."
while true; do
  python src/app.py
  echo "⚠️ Flask crashed — restarting in 3s..."
  sleep 3
done &

# Wait for Flask to start
sleep 3

# Verify Flask started
curl -s http://localhost:5001/health > /dev/null
if [ $? -eq 0 ]; then
  echo "✅ Health check passed"
else
  echo "❌ Flask failed to start"
  exit 1
fi

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "🔗 DEMO URL (same every time):"
echo "   https://nexus-police.loca.lt"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "⚠️  First visit on new device:"
echo "   Click 'Click to Continue'"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

# Start Localtunnel with auto-restart
while true; do
  lt --port 5001 --subdomain nexus-police
  echo "⚠️ Tunnel dropped — restarting in 3s..."
  sleep 3
done
