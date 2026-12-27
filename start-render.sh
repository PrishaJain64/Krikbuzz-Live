#!/bin/sh
# Prepare the database, run two API servers, and balance between them.
set -e
export PORT="${PORT:-10000}"
python scripts/render_start.py

# Each server is restarted if it stops; HAProxy skips it in the meantime.
for port in 8001 8002; do
    (while true; do
        uvicorn app.main:app --host 127.0.0.1 --port "$port" || true
        echo "Server on port $port stopped, restarting"
        sleep 5
    done) &
done

exec haproxy -db -f /app/haproxy.cfg
