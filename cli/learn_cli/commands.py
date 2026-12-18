"""Komendy: `learn content`, `learn task`, `learn sync`."""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import typer
from rich.console import Console
from rich.markdown import Markdown
from rich.table import Table

from learn_cli import content as C
from learn_cli import progress as P

console = Console()
content_app = typer.Typer(help="Treść: walidacja i budowanie paczki dla aplikacji.", no_args_is_help=True)
task_app = typer.Typer(help="Zadania i projekty z kodem: pobierz, testuj, zalicz.", no_args_is_help=True)
sync_app = typer.Typer(help="Synchronizacja postępu z telefonem przez prywatny GitHub Gist.",
                       invoke_without_command=True)

WORK = Path(os.environ.get("LEARN_WORK", "~/nauka")).expanduser()


# --------------------------------------------------------------------------- content


@content_app.command("validate")
def validate(
    no_run: bool = typer.Option(False, "--no-run", help="Bez uruchamiania rozwiązań i kodu (szybko)"),
    only: str = typer.Option(None, help="Sprawdź rozwiązania tylko dla id zaczynających się tak"),
) -> None:
    """Sprawdza całą treść. Kod wyjścia 1 = są błędy."""
    root = C.find_root()
    _, rep, stats = C.validate(root, run_code=not no_run, only=only)
    for p in rep.problems:
        console.print(("[red]" if p.level == "error" else "[yellow]") + str(p).replace("[", "\\["))
    for k, v in stats.items():
        console.print(f"  {k}: {v}")
    if rep.errors:
        console.print(f"[red]Błędy: {len(rep.errors)}[/]")
        raise typer.Exit(1)
    console.print("[green]Treść poprawna[/]")


@content_app.command("build")
def build(
    out: Path = typer.Option(None, help="Plik wyjściowy (domyślnie frontend/public/content.json)"),
    no_run: bool = typer.Option(False, "--no-run"),
) -> None:
    """Waliduje i zapisuje paczkę treści dla aplikacji PWA."""
    root = C.find_root()
    c, rep, stats = C.validate(root, run_code=not no_run)
    for p in rep.problems:
        console.print(str(p).replace("[", "\\["))
    if rep.errors:
        console.print(f"[red]Nie buduję: {len(rep.errors)} błędów[/]")
        raise typer.Exit(1)
    out = out or root.parent / "frontend" / "public" / "content.json"
    size = C.write_bundle(c, out)
    console.print(f"[green]Zapisano {out} ({size / 1024:.0f} KB)[/] · {stats}")


# --------------------------------------------------------------------------- task


def _load() -> C.Content:
    rep = C.Report()
    c = C.load(C.find_root(), rep)
    if rep.errors:
        for p in rep.errors:
            console.print(str(p))
        raise typer.Exit(1)
    return c


def _find(c: C.Content, ident: str) -> dict:
    pool = {**c.tasks, **{p["id"]: p for p in c.projects.values() if p["kind"] == "algo"}}
    if ident in pool:
        return pool[ident]
    hits = [k for k in pool if k.endswith(ident) or ident in k]
    if len(hits) == 1:
        return pool[hits[0]]
    if not hits:
        console.print(f"[red]Nie ma zadania {ident!r}[/]. Lista: learn task list")
    else:
        console.print(f"[yellow]Pasuje kilka:[/] {', '.join(hits[:10])}")
    raise typer.Exit(1)


def _workdir(t: dict) -> Path:
    return WORK / t["id"].replace(".", "_")


@task_app.command("list")
def list_(module: str = typer.Argument(None, help="Filtr: id modułu albo 'projekty'")) -> None:
    """Lista zadań i projektów z kodem, ze statusem."""
    c = _load()
    done = {e.get("task") for e in P.load_events() if e["type"] == "task_done"}
    table = Table()
    for col in ("id", "tytuł", "poziom", "status"):
        table.add_column(col)
    rows = []
    if module != "projekty":
        rows += [t for t in c.tasks.values() if not module or t["module"] == module]
    if not module or module == "projekty":
        rows += [p for p in c.projects.values() if p["kind"] == "algo"]
    for t in rows:
        lvl = t.get("difficulty") or t.get("level")
        status = "[green]zaliczone[/]" if t["id"] in done else ("w toku" if _workdir(t).exists() else "")
        table.add_row(t["id"], t["title"], lvl, status)
    console.print(table)


@task_app.command("get")
def get(ident: str) -> None:
    """Kopiuje zadanie do ~/nauka/<id>/: treść, plik rozwiazanie.py i testy publiczne."""
    c = _load()
    t = _find(c, ident)
    src, dst = Path(t["dir"]), _workdir(t)
    dst.mkdir(parents=True, exist_ok=True)
    target = dst / "rozwiazanie.py"
    if target.exists():
        console.print(f"[yellow]{target} już istnieje, nie nadpisuję.[/]")
    else:
        shutil.copy(src / "starter.py", target)
    shutil.copy(src / "README.md", dst / "TRESC.md")
    shutil.copy(src / "tests_public.py", dst / "tests_public.py")
    shutil.copy(Path(C.__file__).with_name("testhelpers.py"), dst / "testhelpers.py")
    for extra in ("data", "fixtures"):
        if (src / extra).is_dir():
            shutil.copytree(src / extra, dst / extra, dirs_exist_ok=True)
    console.print(Markdown(t["statement"]))
    console.print(f"\n[bold]Pisz w:[/] {target}\n[bold]Testuj:[/] learn task test {t['id']}"
                  f"\n[bold]Zalicz:[/] learn task submit {t['id']}")


def _run_tests(t: dict, hidden: bool) -> bool:
    src, dst = Path(t["dir"]), _workdir(t)
    user = dst / "rozwiazanie.py"
    if not user.exists():
        console.print(f"[red]Brak {user}. Najpierw: learn task get {t['id']}[/]")
        raise typer.Exit(1)
    with tempfile.TemporaryDirectory() as tmp:
        C.stage(src, user, Path(tmp))
        files = ["tests_public.py"] + (["tests_hidden.py"] if hidden else [])
        limit = t.get("limits", {}).get("time_s", 10)
        r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", *files],
                           cwd=tmp, timeout=max(60, limit * 6))
        return r.returncode == 0


@task_app.command("test")
def test(ident: str) -> None:
    """Uruchamia testy publiczne na Twoim rozwiazanie.py."""
    c = _load()
    t = _find(c, ident)
    ok = _run_tests(t, hidden=False)
    console.print("[green]Testy publiczne OK.[/] Teraz: learn task submit " + t["id"] if ok
                  else "[red]Są błędy.[/] Podpowiedź: learn task hint " + t["id"])
    raise typer.Exit(0 if ok else 1)


@task_app.command("submit")
def submit(ident: str) -> None:
    """Uruchamia testy publiczne i ukryte (z testami wydajności). Zaliczenie trafia do postępu."""
    c = _load()
    t = _find(c, ident)
    ok = _run_tests(t, hidden=True)
    if not ok:
        console.print("[red]Nie zaliczone.[/] Sprawdź przypadki brzegowe i złożoność z treści.")
        raise typer.Exit(1)
    hints_used = sum(1 for e in P.load_events() if e["type"] == "hint" and e.get("task") == t["id"])
    P.add_event("task_done", task=t["id"], hints=hints_used)
    console.print("[green]Zaliczone![/]")
    if t.get("pattern"):
        console.print(f"Wzorzec: [bold]{t['pattern']}[/]")
    if t.get("techniques_revealed"):
        console.print("Techniki w rozwiązaniu wzorcowym: " + ", ".join(t["techniques_revealed"]))
    if t.get("complexity"):
        console.print("Oczekiwana złożoność: " + ", ".join(f"{k}: {v}" for k, v in t["complexity"].items()))
    console.print(f"Rozwiązanie wzorcowe: learn task solution {t['id']}  ·  powtórka za "
                  f"{', '.join(map(str, t.get('review_after_days', [3, 7])))} dni (widać w aplikacji)")


@task_app.command("hint")
def hint(ident: str) -> None:
    """Pokazuje kolejną podpowiedź (od najogólniejszej)."""
    c = _load()
    t = _find(c, ident)
    used = sum(1 for e in P.load_events() if e["type"] == "hint" and e.get("task") == t["id"])
    hints = t.get("hints", [])
    if used >= len(hints):
        console.print("[yellow]Nie ma więcej podpowiedzi.[/] Ostatnia deska: learn task solution " + t["id"])
        for i, h in enumerate(hints, 1):
            console.print(f"{i}. {h}")
        return
    P.add_event("hint", task=t["id"], n=used + 1)
    console.print(f"Podpowiedź {used + 1}/{len(hints)}: {hints[used]}")


@task_app.command("solution")
def solution(ident: str, force: bool = typer.Option(False, "--force", help="Pokaż bez zaliczenia")) -> None:
    """Pokazuje rozwiązanie wzorcowe (po zaliczeniu albo z --force, co liczy się jako „poddaję się”)."""
    c = _load()
    t = _find(c, ident)
    done = any(e["type"] == "task_done" and e.get("task") == t["id"] for e in P.load_events())
    if not done and not force:
        console.print("Najpierw spróbuj sam. Jeśli naprawdę utknąłeś: learn task solution --force " + t["id"])
        raise typer.Exit(1)
    if not done:
        P.add_event("gave_up", task=t["id"])
        console.print("[yellow]Zapisane jako „poddaję się”: zadanie wróci do powtórki za 1, 3 i 7 dni.[/]")
    console.print((Path(t["dir"]) / "solution.py").read_text(encoding="utf-8"))


# --------------------------------------------------------------------------- sync


@sync_app.callback()
def sync_main(ctx: typer.Context) -> None:
    """Bez podkomendy: scala postęp z komputera i telefonu (przez Gist)."""
    if ctx.invoked_subcommand:
        return
    pulled, pushed = P.sync()
    console.print(f"[green]Zsynchronizowano.[/] Z Gista: +{pulled}, do Gista: +{pushed}")


@sync_app.command("setup")
def setup(
    token: str = typer.Option(..., prompt="GitHub token z uprawnieniem gist", hide_input=True),
    gist_id: str = typer.Option("", prompt="ID gista (puste = utwórz nowy prywatny)"),
) -> None:
    """Zapisuje token i ID gista w ~/.learn/config.json (prawa 600)."""
    if not gist_id:
        gist_id = P.gist_create(token)
        console.print(f"Utworzono prywatny gist: {gist_id}. Wpisz to samo ID w aplikacji: Ustawienia → Synchronizacja.")
    cfg = P.load_config()
    cfg.update(token=token, gist_id=gist_id)
    P.save_config(cfg)
    console.print("[green]Zapisane.[/] Teraz: learn sync")
