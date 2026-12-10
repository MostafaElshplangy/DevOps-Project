"""Lightweight operational endpoints used by Docker/Kubernetes/AWS health checks."""

from django.conf import settings
from django.db import connection
from django.http import JsonResponse


def health_check(request):
    """Return 200 when the API process and the database are reachable."""
    database_ok = True
    database_error = ""

    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            cursor.fetchone()
    except Exception as exc:  # pragma: no cover - defensive
        database_ok = False
        database_error = str(exc)

    payload = {
        "status": "ok" if database_ok else "degraded",
        "service": "novacart-backend",
        "version": settings.APP_VERSION,
        "database": "ok" if database_ok else "unavailable",
    }
    if not database_ok:
        payload["error"] = database_error

    return JsonResponse(payload, status=200 if database_ok else 503)
