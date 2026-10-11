# syntax=docker/dockerfile:1
# Single-container DEMO image (used by render.yaml): the Nuxt server listens on
# $PORT and proxies /api/v1, /media, /admin and /static to Django (gunicorn) on
# 127.0.0.1:8000. Demo content and CC0 photos are baked in at build time, so
# anything edited in the admin is lost on each restart or deploy.
# Not a production setup: use PostgreSQL, S3 media and separate services for that.

# --- Frontend build ---------------------------------------------------------
FROM node:22-bookworm-slim AS frontend
WORKDIR /app/frontend
COPY frontend/ ./
ARG NUXT_PUBLIC_SITE_URL=https://majarah.onrender.com
ENV NUXT_PUBLIC_API_BASE=/api/v1 \
    NUXT_PUBLIC_INDEXABLE=false \
    NUXT_PUBLIC_SITE_URL=${NUXT_PUBLIC_SITE_URL}
RUN npm ci --no-audit --no-fund && npm run build

# --- Runtime: Django + Node -------------------------------------------------
FROM python:3.13-slim-bookworm
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    DJANGO_SETTINGS_MODULE=config.settings.staging
COPY --from=frontend /usr/local/bin/node /usr/local/bin/node

WORKDIR /app/backend
COPY backend/requirements ./requirements
RUN pip install --no-cache-dir -r requirements/production.txt
COPY backend/ ./

# Seed the demo database and media into the image (needs internet for the photos).
# The secret key here is only for these build commands; the host provides the real one.
RUN export DJANGO_SECRET_KEY=build-only \
 && python manage.py collectstatic --noinput \
 && python manage.py migrate --noinput \
 && python manage.py seed_content \
 && python manage.py seed_demo_content \
 && (python manage.py seed_demo_photos || echo "Demo photos unavailable; drawings will be shown")

COPY --from=frontend /app/frontend/.output /app/frontend/.output
COPY deploy/start.sh /app/start.sh

RUN useradd --create-home app && chown -R app /app/backend
USER app
EXPOSE 3000
CMD ["bash", "/app/start.sh"]
