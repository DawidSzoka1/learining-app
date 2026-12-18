import pytest
from django.test import Client


@pytest.mark.django_db
def test_health_reports_db(monkeypatch):
    monkeypatch.setattr("learn.accounts.views._check_redis", lambda: True)
    resp = Client().get("/api/v1/health")
    assert resp.status_code == 200
    assert resp.json()["db"] is True


@pytest.mark.django_db
def test_health_degraded_without_redis(monkeypatch):
    monkeypatch.setattr("learn.accounts.views._check_redis", lambda: False)
    resp = Client().get("/api/v1/health")
    assert resp.status_code == 503
    assert resp.json()["status"] == "degraded"
