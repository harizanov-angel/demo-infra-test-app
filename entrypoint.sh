#!/bin/sh
set -e

echo "[entrypoint] Starting database initialization..."
python3 /app/init_db.py

echo "[entrypoint] Starting Flask application..."
exec gunicorn --bind 0.0.0.0:5000 --workers 2 --timeout 120 app:app
