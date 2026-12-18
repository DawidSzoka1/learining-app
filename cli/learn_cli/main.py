"""CLI `learn`. Etap 0: `doctor` (czy komputer jest gotowy) i `status` (czy serwer działa)."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
from dataclasses import dataclass

import httpx
import typer
from rich.console import Console
from rich.table import Table

app = typer.Typer(help="Platforma learn: nauka DevOps/SRE i algorytmów.", no_args_is_help=True)
console = Console()

from learn_cli.commands import content_app, sync_app, task_app  # noqa: E402

app.add_typer(content_app, name="content")
app.add_typer(task_app, name="task")
app.add_typer(sync_app, name="sync")

DEFAULT_URL = os.environ.get("LEARN_URL", "http://localhost:8080")


@dataclass
class Check:
    name: str
    ok: bool | None  # None = ostrzeżenie / nie dotyczy
    detail: str


def _run(cmd: list[str], timeout: int = 10) -> tuple[int, str]:
    try:
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return out.returncode, (out.stdout or out.stderr).strip()
    except FileNotFoundError:
        return 127, "nie znaleziono polecenia"
    except subprocess.TimeoutExpired:
        return 124, "przekroczono czas"


def check_docker() -> list[Check]:
    code, out = _run(["docker", "info", "--format", "{{json .}}"])
    if code != 0:
        return [Check("Docker", False, "docker nie działa albo brak uprawnień (grupa docker?)")]
    info = json.loads(out)
    os_name = info.get("OperatingSystem", "")
    desktop = "Docker Desktop" in os_name
    checks = [
        Check(
            "Docker Engine",
            not desktop,
            "Docker Desktop: brak GPU w kontenerach, przejdź na Docker Engine" if desktop else os_name,
        )
    ]
    runtimes = info.get("Runtimes", {}) or {}
    checks.append(
        Check("Runtime nvidia", "nvidia" in runtimes or None, "jest" if "nvidia" in runtimes
              else "brak (potrzebny dopiero do LLM: nvidia-container-toolkit)")
    )
    checks.append(
        Check("Runtime gVisor (runsc)", "runsc" in runtimes or None, "jest" if "runsc" in runtimes
              else "brak (potrzebny od etapu 2: sandbox kodu)")
    )
    code, out = _run(["docker", "compose", "version", "--short"])
    checks.append(Check("docker compose", code == 0, out))
    return checks


def check_gpu() -> Check:
    code, out = _run(["nvidia-smi", "--query-gpu=name,driver_version,memory.total", "--format=csv,noheader"])
    if code == 0:
        return Check("GPU NVIDIA", True, out)
    return Check("GPU NVIDIA", None, "nvidia-smi nie działa: sterownik niezainstalowany (potrzebny do LLM)")


def check_tailscale() -> Check:
    if not shutil.which("tailscale"):
        return Check("Tailscale", False, "nie zainstalowany: https://tailscale.com/download/linux")
    code, out = _run(["tailscale", "status", "--json"])
    if code != 0:
        return Check("Tailscale", False, "zainstalowany, ale nie połączony: sudo tailscale up")
    dns = json.loads(out).get("Self", {}).get("DNSName", "").rstrip(".")
    return Check("Tailscale", True, f"https://{dns}" if dns else "połączony")


def check_disk() -> Check:
    total, used, free = shutil.disk_usage(os.path.expanduser("~"))
    free_gb = free / 1024**3
    return Check("Wolne miejsce", free_gb >= 40, f"{free_gb:.0f} GB (zalecane ≥ 40 GB na obrazy, modele, VM)")


def check_memory() -> Check:
    try:
        with open("/proc/meminfo") as f:
            total_kb = int(next(line for line in f if line.startswith("MemTotal")).split()[1])
        gb = total_kb / 1024**2
        return Check("RAM", gb >= 16, f"{gb:.0f} GB")
    except (OSError, StopIteration, ValueError):
        return Check("RAM", None, "nie udało się odczytać")


def _render(checks: list[Check]) -> bool:
    table = Table(title="learn doctor")
    table.add_column("Sprawdzenie")
    table.add_column("Wynik")
    table.add_column("Szczegóły")
    for c in checks:
        mark = "[green]OK[/]" if c.ok else ("[yellow]uwaga[/]" if c.ok is None else "[red]BRAK[/]")
        table.add_row(c.name, mark, c.detail)
    console.print(table)
    return all(c.ok is not False for c in checks)


@app.command()
def doctor() -> None:
    """Sprawdza, czy komputer jest gotowy do uruchomienia platformy."""
    checks = [*check_docker(), check_gpu(), check_tailscale(), check_disk(), check_memory()]
    ok = _render(checks)
    raise typer.Exit(code=0 if ok else 2)


@app.command()
def status(url: str = typer.Option(DEFAULT_URL, help="Adres platformy")) -> None:
    """Sprawdza, czy serwer platformy działa."""
    try:
        data = httpx.get(f"{url}/api/v1/health", timeout=5).json()
    except httpx.HTTPError as exc:
        console.print(f"[red]Serwer niedostępny[/] ({url}): {exc}. Uruchom: make up")
        raise typer.Exit(code=3) from exc
    color = "green" if data.get("status") == "ok" else "yellow"
    console.print(f"[{color}]{data.get('status')}[/] · baza: {data.get('db')} · redis: {data.get('redis')}"
                  f" · wersja {data.get('version')}")


if __name__ == "__main__":
    app()
