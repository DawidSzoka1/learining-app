"""Postęp jako log zdarzeń (append-only), wspólny format z aplikacją PWA (frontend/src/lib/events.ts).

Każde zdarzenie ma unikalne `id` (UUID), więc scalanie logów z telefonu i komputera to suma zbiorów:
nic się nie dubluje i nic nie ginie. Synchronizacja idzie przez prywatny GitHub Gist (darmowy).
"""

from __future__ import annotations

import json
import os
import uuid
from datetime import datetime, timezone
from pathlib import Path

import httpx

HOME = Path(os.environ.get("LEARN_HOME", "~/.learn")).expanduser()
EVENTS = HOME / "events.json"
CONFIG = HOME / "config.json"
GIST_FILE = "learn-events.json"


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def load_events() -> list[dict]:
    if not EVENTS.exists():
        return []
    return json.loads(EVENTS.read_text(encoding="utf-8")).get("events", [])


def save_events(events: list[dict]) -> None:
    HOME.mkdir(parents=True, exist_ok=True)
    events = sorted(events, key=lambda e: (e["t"], e["id"]))
    EVENTS.write_text(json.dumps({"events": events}, ensure_ascii=False), encoding="utf-8")


def add_event(type_: str, **payload: object) -> dict:
    ev = {"id": str(uuid.uuid4()), "t": now_iso(), "dev": "pc", "type": type_, **payload}
    events = load_events()
    events.append(ev)
    save_events(events)
    return ev


def merge(a: list[dict], b: list[dict]) -> list[dict]:
    by_id = {e["id"]: e for e in a}
    for e in b:
        by_id.setdefault(e["id"], e)
    return sorted(by_id.values(), key=lambda e: (e["t"], e["id"]))


def load_config() -> dict:
    if CONFIG.exists():
        return json.loads(CONFIG.read_text(encoding="utf-8"))
    return {}


def save_config(cfg: dict) -> None:
    HOME.mkdir(parents=True, exist_ok=True)
    CONFIG.write_text(json.dumps(cfg, indent=2), encoding="utf-8")
    CONFIG.chmod(0o600)


def _headers(token: str) -> dict:
    return {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }


def gist_pull(token: str, gist_id: str) -> list[dict]:
    r = httpx.get(f"https://api.github.com/gists/{gist_id}", headers=_headers(token), timeout=20)
    r.raise_for_status()
    f = r.json()["files"].get(GIST_FILE)
    if not f:
        return []
    text = f["content"]
    if f.get("truncated"):
        text = httpx.get(f["raw_url"], timeout=30).text
    return json.loads(text or "{}").get("events", [])


def gist_push(token: str, gist_id: str, events: list[dict]) -> None:
    body = {"files": {GIST_FILE: {"content": json.dumps({"events": events}, ensure_ascii=False)}}}
    r = httpx.patch(f"https://api.github.com/gists/{gist_id}", headers=_headers(token), json=body, timeout=30)
    r.raise_for_status()


def gist_create(token: str) -> str:
    body = {
        "description": "learn-platform: postęp nauki (log zdarzeń)",
        "public": False,
        "files": {GIST_FILE: {"content": json.dumps({"events": []})}},
    }
    r = httpx.post("https://api.github.com/gists", headers=_headers(token), json=body, timeout=20)
    r.raise_for_status()
    return r.json()["id"]


def sync() -> tuple[int, int]:
    cfg = load_config()
    token, gist_id = cfg.get("token"), cfg.get("gist_id")
    if not token or not gist_id:
        raise SystemExit("Brak konfiguracji synchronizacji. Uruchom: learn sync setup")
    local = load_events()
    remote = gist_pull(token, gist_id)
    merged = merge(local, remote)
    if len(merged) != len(remote):
        gist_push(token, gist_id, merged)
    save_events(merged)
    return len(merged) - len(local), len(merged) - len(remote)
