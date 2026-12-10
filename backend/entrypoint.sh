#!/bin/sh
# Container entrypoint for the NovaCart backend.
set -e

echo "[entrypoint] Starting NovaCart backend (version ${APP_VERSION:-dev})"

if [ "${RUN_MIGRATIONS:-true}" = "true" ]; then
    echo "[entrypoint] Applying database migrations..."
    python manage.py migrate --noinput
fi

if [ "${RUN_COLLECTSTATIC:-false}" = "true" ]; then
    echo "[entrypoint] Collecting static files..."
    python manage.py collectstatic --noinput
fi

if [ "${DJANGO_CREATE_SUPERUSER:-false}" = "true" ]; then
    echo "[entrypoint] Ensuring superuser ${DJANGO_SUPERUSER_EMAIL:-admin@example.com} exists..."
    python manage.py createsuperuser --noinput 2>/dev/null || true
fi

echo "[entrypoint] Starting: $*"
exec "$@"
