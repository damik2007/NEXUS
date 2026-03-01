#!/bin/bash
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "🔴  NEXUS COMMAND — Boot Sequence"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

# Prevent Mac Mini from sleeping
caffeinate -i &
echo "✅ Sleep prevention active"

# Kill ghost process on port 5001
kill -9 $(lsof -t -i:5001) 2>/dev/null
echo "✅ Port 5001 cleared"

# Navigate to NEXUS root
cd "$(dirname "$0")"

# Activate virtual environment
source venv/bin/activate
echo "✅ Virtual environment active"

# Backup database before starting
if [ -f "logs/nexus_logs.db" ]; then
  cp logs/nexus_logs.db logs/nexus_logs_backup.db
  echo "✅ Database backed up"
fi

# Stop any existing PM2 processes
pm2 delete nexus-server nexus-tunnel 2>/dev/null
echo "✅ Old processes cleared"

# Start with PM2
pm2 start ecosystem.config.js
echo "✅ PM2 processes started"

# Wait for Flask to boot
sleep 3

# Health check
curl -s http://localhost:5001/health > /dev/null
if [ $? -eq 0 ]; then
  echo "✅ Health check passed — NEXUS ONLINE"
else
  echo "❌ Health check failed — check logs"
  pm2 logs nexus-server --lines 20
  exit 1
fi

# Save PM2 state (survives reboot)
pm2 save
echo "✅ PM2 state saved"

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "🟢  NEXUS ONLINE — All Systems Go"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "🔗  DEMO URL:"
echo "    https://nexus-police.loca.lt"
echo "⚠️   First visit: Click 'Continue'"
echo "🔑  Password: run curl https://ipv4.icanhazip.com"
echo "📊  Monitor: pm2 status"
echo "📋  Logs:    pm2 logs"
echo "🛑  Stop:    pm2 delete all"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
pm2 logs
