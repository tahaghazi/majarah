#!/usr/bin/env bash
# Entrypoint for the single-container demo image (see Dockerfile).
set -euo pipefail

# Hugging Face Spaces provides SPACE_HOST and expects port 7860; Render provides
# RENDER_EXTERNAL_URL and PORT; PUBLIC_URL works on any other host.
if [[ -n "${SPACE_HOST:-}" ]]; then
  PORT="${PORT:-7860}"
  PUBLIC_URL="https://${SPACE_HOST}"
fi
PORT="${PORT:-3000}"
PUBLIC_URL="${RENDER_EXTERNAL_URL:-${PUBLIC_URL:-http://localhost:${PORT}}}"
PUBLIC_URL="${PUBLIC_URL%/}"

# The demo database is rebuilt with every image, so a per-boot key is fine if none is provided.
export DJANGO_SECRET_KEY="${DJANGO_SECRET_KEY:-$(python -c 'import secrets; print(secrets.token_urlsafe(50))')}"

export SITE_URL="$PUBLIC_URL" PUBLIC_MEDIA_BASE_URL="$PUBLIC_URL"
export DJANGO_ALLOWED_HOSTS="${DJANGO_ALLOWED_HOSTS:-127.0.0.1,localhost,.onrender.com,.hf.space}"
export DJANGO_CSRF_TRUSTED_ORIGINS="$PUBLIC_URL" CORS_ALLOWED_ORIGINS="$PUBLIC_URL"
# The host terminates HTTPS and redirects; Django only sees the internal proxy.
export DJANGO_SECURE_SSL_REDIRECT=false DJANGO_SERVE_MEDIA=true
# All visitors reach Django through the same local proxy, so allow more quote submissions per "IP".
export API_THROTTLE_CONTACT="${API_THROTTLE_CONTACT:-100/hour}"
export NUXT_API_INTERNAL_BASE=http://127.0.0.1:8000/api/v1 NUXT_API_PROXY_TARGET=http://127.0.0.1:8000
export NUXT_PUBLIC_SITE_URL="$PUBLIC_URL" NUXT_SITE_URL="$PUBLIC_URL" NUXT_PUBLIC_I18N_BASE_URL="$PUBLIC_URL"

cd /app/backend
# Optional admin login from the host's environment (DJANGO_SUPERUSER_USERNAME / _PASSWORD).
if [[ -n "${DJANGO_SUPERUSER_USERNAME:-}" && -n "${DJANGO_SUPERUSER_PASSWORD:-}" ]]; then
  python manage.py createsuperuser --noinput --email "${DJANGO_SUPERUSER_EMAIL:-admin@example.com}" >/dev/null 2>&1 \
    && echo "Admin user ${DJANGO_SUPERUSER_USERNAME} created" || true
fi

gunicorn config.wsgi --bind 127.0.0.1:8000 --workers 2 --timeout 60 --access-logfile - &
cd /app/frontend
HOST=0.0.0.0 PORT="$PORT" node .output/server/index.mjs &

# Exit (and let the host restart the container) if either process dies.
wait -n
exit 1
