#!/bin/bash
set -e

if [ "${USE_SQLITE:-0}" = "1" ]; then
  echo "USE_SQLITE=1 — skipping TCP DB wait (using SQLite)."
else
  echo "Waiting for database..."
  while ! python -c "
import os, socket
s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.settimeout(1)
try:
    s.connect((os.environ.get('POSTGRES_HOST', 'db'), int(os.environ.get('POSTGRES_PORT', '5432'))))
    s.close()
    exit(0)
except Exception:
    exit(1)
" 2>/dev/null; do
    sleep 1
  done
  echo "Database is ready."
fi

python manage.py migrate --noinput
python manage.py ensure_admin
python manage.py load_sample_library 2>/dev/null || python manage.py load_demo_audio 2>/dev/null || true
python manage.py collectstatic --noinput 2>/dev/null || true

exec gunicorn config.wsgi:application --bind 0.0.0.0:8000 --workers 2
