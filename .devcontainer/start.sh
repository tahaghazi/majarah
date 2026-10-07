#!/usr/bin/env bash
# Start Django (port 8000) and the built Nuxt site (port 3000) in the background.
# Runs on every Codespace start (postStartCommand). Logs: /tmp/django.log, /tmp/nuxt.log
set -uo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"

pkill -f "manage.py runserver" 2>/dev/null || true
pkill -f ".output/server/index.mjs" 2>/dev/null || true

cd "$ROOT/backend"
setsid nohup .venv/bin/python manage.py runserver 0.0.0.0:8000 > /tmp/django.log 2>&1 < /dev/null &

cd "$ROOT/frontend"
set -a; . ./.env; set +a
PORT=3000 HOST=0.0.0.0 setsid nohup node .output/server/index.mjs > /tmp/nuxt.log 2>&1 < /dev/null &

echo "Django → :8000 (admin at /admin/), website → :3000"
