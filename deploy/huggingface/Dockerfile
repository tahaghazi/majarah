# syntax=docker/dockerfile:1
# Hugging Face Space build file for the public demo. Upload this file alone to a
# Docker Space; it fetches the code from the private GitHub repository, so the
# Space itself shows no source code.
#
# Space secrets (Settings → Variables and secrets):
#   GITHUB_TOKEN               fine-grained token, read-only "Contents" access to the repo
#   DJANGO_SUPERUSER_USERNAME  admin login (optional)
#   DJANGO_SUPERUSER_PASSWORD
#
# Generated from the root Dockerfile: only this "source" stage differs.

# --- Source -----------------------------------------------------------------
FROM alpine/git:latest AS source
ARG GITHUB_REPO=tahaghazi/majarah
ARG GIT_REF=main
RUN --mount=type=secret,id=GITHUB_TOKEN,mode=0444,required=true     git clone --depth 1 --branch "$GIT_REF"       "https://x-access-token:$(cat /run/secrets/GITHUB_TOKEN)@github.com/${GITHUB_REPO}.git" /src  && rm -rf /src/.git

# --- Frontend build ---------------------------------------------------------
FROM node:22-bookworm-slim AS frontend
WORKDIR /app/frontend
COPY --from=source /src/frontend/ ./
# Build-time default only; deploy/start.sh sets the real URL at runtime.
ARG NUXT_PUBLIC_SITE_URL=http://localhost:3000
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
COPY --from=source /src/backend/requirements ./requirements
RUN pip install --no-cache-dir -r requirements/production.txt
COPY --from=source /src/backend/ ./

# Seed the demo database and media into the image (needs internet for the photos).
# The secret key here is only for these build commands; the host provides the real one.
RUN export DJANGO_SECRET_KEY=build-only \
 && python manage.py collectstatic --noinput \
 && python manage.py migrate --noinput \
 && python manage.py seed_content \
 && python manage.py seed_demo_content \
 && (python manage.py seed_demo_photos || echo "Demo photos unavailable; drawings will be shown")

COPY --from=frontend /app/frontend/.output /app/frontend/.output
COPY --from=source /src/deploy/start.sh /app/start.sh

RUN useradd --create-home app && chown -R app /app/backend
USER app
EXPOSE 3000
CMD ["bash", "/app/start.sh"]
