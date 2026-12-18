"""Ustawienia tylko na czas budowy obrazu (collectstatic bez bazy i Redisa)."""

from .settings import *  # noqa: F403

DATABASES = {"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": ":memory:"}}
