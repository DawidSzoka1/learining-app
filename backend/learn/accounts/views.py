"""Endpoint stanu: używają go healthcheck Dockera, `learn status` i ekran startowy PWA."""

import redis
from django.conf import settings
from django.db import connection
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.request import Request
from rest_framework.response import Response


def _check_db() -> bool:
    try:
        with connection.cursor() as cur:
            cur.execute("SELECT 1")
        return True
    except Exception:
        return False


def _check_redis() -> bool:
    try:
        return bool(redis.Redis.from_url(settings.REDIS_URL, socket_timeout=1).ping())
    except Exception:
        return False


@api_view(["GET"])
@permission_classes([AllowAny])
def health(request: Request) -> Response:
    db, cache = _check_db(), _check_redis()
    ok = db and cache
    return Response(
        {"status": "ok" if ok else "degraded", "db": db, "redis": cache, "version": "0.1.0"},
        status=200 if ok else 503,
    )
