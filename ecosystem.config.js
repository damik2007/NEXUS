module.exports = {
  apps: [
    {
      name: "nexus-server",
      script: "src/app.py",
      interpreter: "python3",
      cwd: "/Users/damikreddy/Desktop/NEXUS",
      watch: false,
      autorestart: true,
      restart_delay: 3000,
      max_restarts: 50,
      env: {
        PYTHONPATH: "/Users/damikreddy/Desktop/NEXUS"
      },
      error_file: "logs/nexus-error.log",
      out_file: "logs/nexus-out.log",
      log_date_format: "YYYY-MM-DD HH:mm:ss"
    },
    {
      name: "nexus-tunnel",
      script: "lt",
      args: "--port 5001 --subdomain nexus-police",
      interpreter: "none",
      watch: false,
      autorestart: true,
      restart_delay: 3000,
      max_restarts: 999,
      error_file: "logs/tunnel-error.log",
      out_file: "logs/tunnel-out.log"
    }
  ]
}