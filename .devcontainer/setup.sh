#!/usr/bin/env bash
# One-time setup for the Codespaces demo (postCreateCommand). Safe to re-run.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"

# Public URLs of the forwarded ports (fall back to localhost outside Codespaces).
if [[ -n "${CODESPACE_NAME:-}" ]]; then
  DOMAIN="${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN:-app.github.dev}"
  SITE="https://${CODESPACE_NAME}-3000.${DOMAIN}"
  ADMIN="https://${CODESPACE_NAME}-8000.${DOMAIN}"
else
  SITE="http://localhost:3000"
  ADMIN="http://localhost:8000"
fi

echo "==> Backend"
cd "$ROOT/backend"
python -m venv .venv
.venv/bin/pip install --quiet --upgrade pip
.venv/bin/pip install --quiet -r requirements/development.txt

if [[ ! -f .env ]]; then
  SECRET="$(python -c 'import secrets; print(secrets.token_urlsafe(50))')"
  cat > .env <<ENV
DJANGO_SETTINGS_MODULE=config.settings.development
DJANGO_SECRET_KEY=${SECRET}
DJANGO_DEBUG=true
DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1,.app.github.dev
DJANGO_CSRF_TRUSTED_ORIGINS=${SITE},${ADMIN},http://localhost:3000,http://localhost:8000
SITE_URL=${SITE}
CORS_ALLOWED_ORIGINS=${SITE},http://localhost:3000
# Media is served to visitors through the Nuxt proxy (one public origin).
PUBLIC_MEDIA_BASE_URL=${SITE}
EMAIL_URL=consolemail://
# Every visitor reaches Django through the same local proxy, so raise the per-IP limit.
API_THROTTLE_CONTACT=100/hour
ENV
fi

.venv/bin/python manage.py migrate --noinput
.venv/bin/python manage.py seed_content
.venv/bin/python manage.py seed_demo_content
.venv/bin/python manage.py seed_demo_photos || echo "!! Demo photos could not be downloaded; the site will show drawings instead."

echo "==> Frontend"
cd "$ROOT/frontend"
cat > .env <<ENV
NUXT_PUBLIC_API_BASE=/api/v1
NUXT_API_INTERNAL_BASE=http://127.0.0.1:8000/api/v1
NUXT_PUBLIC_SITE_URL=${SITE}
NUXT_PUBLIC_INDEXABLE=false
NUXT_API_PROXY_TARGET=http://127.0.0.1:8000
ENV
npm ci --no-audit --no-fund
set -a; . ./.env; set +a
npm run build

echo
echo "Setup complete. Create an admin login with:"
echo "  cd backend && .venv/bin/python manage.py createsuperuser"
