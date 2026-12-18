"""Treść jako kod: wczytywanie, walidacja i budowanie paczki dla aplikacji (docs/04-format-tresci.md).

Źródło prawdy to katalog `content/`. `learn content validate` sprawdza schemat i reguły semantyczne,
`learn content build` zapisuje jedną paczkę JSON, którą aplikacja PWA ma wbudowaną (działa offline).
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
import tempfile
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from typing import Annotated, Any, Literal, Union

import yaml
from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator, model_validator

ID_RE = r"^[a-z0-9][a-z0-9-]*$"


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


# --------------------------------------------------------------------------- elementy lekcji


class ItemBase(Strict):
    id: str = Field(pattern=r"^[a-z0-9][a-z0-9-]*$")
    explanation: str | None = None
    difficulty: int = Field(default=1, ge=1, le=3)
    tags: list[str] = []
    mobile: bool = True


class Option(Strict):
    text: str
    correct: bool = False
    why: str | None = None


class QuizSingle(ItemBase):
    type: Literal["quiz_single"]
    question: str
    code: str | None = None
    language: str | None = None
    options: list[Option] = Field(min_length=2)

    @model_validator(mode="after")
    def one_correct(self) -> QuizSingle:
        n = sum(o.correct for o in self.options)
        if n != 1:
            raise ValueError(f"quiz_single musi mieć dokładnie 1 poprawną odpowiedź (ma {n})")
        if len({o.text for o in self.options}) != len(self.options):
            raise ValueError("powtórzona odpowiedź")
        return self


class QuizMulti(ItemBase):
    type: Literal["quiz_multi"]
    question: str
    code: str | None = None
    language: str | None = None
    options: list[Option] = Field(min_length=3)

    @model_validator(mode="after")
    def some_correct(self) -> QuizMulti:
        if not any(o.correct for o in self.options):
            raise ValueError("quiz_multi bez poprawnej odpowiedzi")
        if all(o.correct for o in self.options):
            raise ValueError("quiz_multi: wszystkie odpowiedzi poprawne (to nie sprawdza wiedzy)")
        return self


class TrueFalse(ItemBase):
    type: Literal["true_false"]
    statement: str
    answer: bool
    why: str


CLOZE_RE = re.compile(r"\{\{c\d+::(.+?)\}\}")


class Cloze(ItemBase):
    type: Literal["cloze"]
    text: str
    accept: dict[str, list[str]] = {}  # c1 -> dodatkowe akceptowane warianty

    @field_validator("text")
    @classmethod
    def has_gap(cls, v: str) -> str:
        if not CLOZE_RE.search(v):
            raise ValueError("cloze bez luki {{c1::...}}")
        for m in CLOZE_RE.finditer(v):
            if v[: m.start()].count("`") % 2:
                raise ValueError("luka cloze wewnątrz `kodu`: aplikacja nie wyrenderuje tego poprawnie")
        return v


class Pair(Strict):
    left: str
    right: str


class Match(ItemBase):
    type: Literal["match"]
    question: str = "Dopasuj pary"
    pairs: list[Pair] = Field(min_length=3)

    @model_validator(mode="after")
    def unique(self) -> Match:
        if len({p.left for p in self.pairs}) != len(self.pairs) or len({p.right for p in self.pairs}) != len(
            self.pairs
        ):
            raise ValueError("match: powtórzona strona pary")
        return self


class Order(ItemBase):
    type: Literal["order"]
    question: str
    steps: list[str] = Field(min_length=3)

    @field_validator("steps")
    @classmethod
    def unique_steps(cls, v: list[str]) -> list[str]:
        if len(set(v)) != len(v):
            raise ValueError("order: powtórzony krok")
        return v


class Flashcard(ItemBase):
    type: Literal["flashcard"]
    front: str
    back: str


class FindBug(ItemBase):
    type: Literal["find_bug"]
    question: str = "W której linii jest błąd?"
    language: str = "python"
    code: str
    bug_lines: list[int] = Field(min_length=1)
    fix: str
    why: str

    @model_validator(mode="after")
    def lines_exist(self) -> FindBug:
        n = len(self.code.rstrip("\n").split("\n"))
        for b in self.bug_lines:
            if not 1 <= b <= n:
                raise ValueError(f"find_bug: linia {b} poza kodem ({n} linii)")
        return self


class CodeOutput(ItemBase):
    """„Co wypisze ten kod?” Walidator uruchamia kod i porównuje wynik z `answer`."""

    type: Literal["code_output"]
    question: str = "Co wypisze ten kod?"
    code: str
    answer: str
    distractors: list[str] = Field(min_length=2)
    why: str
    run: bool = True  # False tylko dla kodu, którego nie da się uruchomić w walidatorze

    @model_validator(mode="after")
    def distinct(self) -> CodeOutput:
        if self.answer in self.distractors or len(set(self.distractors)) != len(self.distractors):
            raise ValueError("code_output: odpowiedź powtórzona wśród dystraktorów")
        return self


Item = Annotated[
    Union[QuizSingle, QuizMulti, TrueFalse, Cloze, Match, Order, Flashcard, FindBug, CodeOutput],
    Field(discriminator="type"),
]


class ItemHolder(BaseModel):
    item: Item


# --------------------------------------------------------------------------- struktura


class Resource(Strict):
    title: str
    url: str
    kind: Literal["video", "article", "book", "course", "practice", "docs", "tool"] = "article"
    free: bool = True
    note: str | None = None


class External(Strict):
    """Zadanie z zewnętrznego serwisu (LeetCode, NeetCode, SadServers...). Zaliczenie zaznaczasz ręcznie."""

    title: str
    url: str
    site: str
    difficulty: Literal["easy", "medium", "hard"] = "medium"
    note: str | None = None


class TrackModel(Strict):
    id: str = Field(pattern=ID_RE)
    title: str
    description: str = ""
    icon: str = "📘"


class ModuleModel(Strict):
    id: str = Field(pattern=ID_RE)
    title: str
    track: str
    order: int
    description: str = ""
    prerequisites: list[str] = []
    estimated_hours: float = 1
    resources: list[Resource] = []
    external: list[External] = []
    interview_tags: list[str] = []


class LessonFront(Strict):
    id: str
    title: str
    estimated_minutes: int = 30
    objectives: list[str] = Field(min_length=1)
    sources: list[Resource] = []


class TaskModel(Strict):
    id: str
    title: str
    difficulty: Literal["easy", "medium", "hard"] = "easy"
    pattern: str | None = None  # ukryte w treści zadania: wzorzec pokazuje się dopiero po zaliczeniu
    entrypoints: list[str] = Field(min_length=1)
    limits: dict[str, float] = {"time_s": 10}
    complexity: dict[str, str] = {}
    hints: list[str] = []
    review_after_days: list[int] = [3, 7]


class Milestone(Strict):
    id: str = Field(pattern=ID_RE)
    text: str
    hint: str | None = None


class ProjectModel(Strict):
    id: str = Field(pattern=ID_RE)
    title: str
    kind: Literal["algo", "portfolio", "build"]
    level: Literal["easy", "medium", "hard"] = "medium"
    after_modules: list[str] = []
    estimated_hours: float = 4
    summary: str
    entrypoints: list[str] = []  # dla algo: funkcje/klasy, które testy importują
    limits: dict[str, float] = {}
    milestones: list[Milestone] = []
    hints: list[str] = []
    techniques_revealed: list[str] = []  # pokazywane dopiero po zaliczeniu


class Course(Strict):
    id: str = Field(pattern=ID_RE)
    title: str
    provider: str
    url: str
    area: str
    certificate: Literal["free", "paid", "none"]
    certificate_note: str
    hours: str
    level: Literal["start", "średni", "zaawansowany"] = "start"
    when: str  # kiedy w planie (np. "2027-01")
    why: str
    verified: str  # data i sposób weryfikacji
    priority: Literal["core", "optional"] = "core"


# --------------------------------------------------------------------------- parser lekcji

BLOCK_START = re.compile(r"^:::([a-z_]+)\{([^}]*)\}\s*$")
BLOCK_END = re.compile(r"^:::\s*$")
FRONT = re.compile(r"\A---\n(.*?)\n---\n", re.S)


def parse_attrs(s: str) -> dict[str, str]:
    out: dict[str, str] = {}
    for part in s.split():
        if "=" in part:
            k, v = part.split("=", 1)
            out[k.strip()] = v.strip().strip('"')
    return out


@dataclass
class Problem:
    level: Literal["error", "warning"]
    where: str
    msg: str

    def __str__(self) -> str:
        return f"[{'BŁĄD' if self.level == 'error' else 'uwaga'}] {self.where}: {self.msg}"


@dataclass
class Report:
    problems: list[Problem] = field(default_factory=list)

    def error(self, where: Any, msg: str) -> None:
        self.problems.append(Problem("error", str(where), msg))

    def warn(self, where: Any, msg: str) -> None:
        self.problems.append(Problem("warning", str(where), msg))

    @property
    def errors(self) -> list[Problem]:
        return [p for p in self.problems if p.level == "error"]


def _pyd_msg(e: ValidationError) -> str:
    return "; ".join(f"{'.'.join(str(x) for x in err['loc'])}: {err['msg']}" for err in e.errors())


def parse_lesson(path: Path, lesson_id_prefix: str, rep: Report) -> dict | None:
    text = path.read_text(encoding="utf-8")
    m = FRONT.match(text)
    if not m:
        rep.error(path, "brak frontmattera YAML")
        return None
    try:
        front = LessonFront(**yaml.safe_load(m.group(1)))
    except (ValidationError, yaml.YAMLError) as e:
        rep.error(path, f"frontmatter: {_pyd_msg(e) if isinstance(e, ValidationError) else e}")
        return None
    body = text[m.end() :]
    lines = body.split("\n")
    steps: list[dict] = []
    intro: list[dict] = []
    current: list[dict] = intro
    md_buf: list[str] = []
    items: list[dict] = []
    task_refs: list[str] = []

    def flush_md() -> None:
        s = "\n".join(md_buf).strip()
        if s:
            current.append({"kind": "md", "md": s})
        md_buf.clear()

    i = 0
    while i < len(lines):
        line = lines[i]
        if line.startswith("## "):
            flush_md()
            steps.append({"title": line[3:].strip(), "blocks": []})
            current = steps[-1]["blocks"]
            i += 1
            continue
        bm = BLOCK_START.match(line)
        if bm:
            flush_md()
            kind, attrs = bm.group(1), parse_attrs(bm.group(2))
            j = i + 1
            while j < len(lines) and not BLOCK_END.match(lines[j]):
                j += 1
            if j == len(lines):
                rep.error(f"{path}:{i + 1}", f"niezamknięty blok :::{kind}")
                return None
            raw = "\n".join(lines[i + 1 : j])
            if kind == "task":
                ref = attrs.get("ref")
                if not ref:
                    rep.error(f"{path}:{i + 1}", "blok :::task bez ref")
                else:
                    task_refs.append(ref)
                    current.append({"kind": "task", "ref": ref})
            else:
                try:
                    data = yaml.safe_load(raw) or {}
                    data["type"] = kind
                    data["id"] = attrs.get("id", "")
                    item = ItemHolder(item=data).item
                    d = item.model_dump(exclude_none=True)
                    d["id"] = f"{front.id}.{item.id}"
                    items.append(d)
                    current.append({"kind": "item", "id": d["id"]})
                except ValidationError as e:
                    rep.error(f"{path}:{i + 1} :::{kind}{{{attrs.get('id', '')}}}", _pyd_msg(e))
                except yaml.YAMLError as e:
                    rep.error(f"{path}:{i + 1} :::{kind}", f"YAML: {e}")
            i = j + 1
            continue
        md_buf.append(line)
        i += 1
    flush_md()
    if not front.id.startswith(lesson_id_prefix):
        rep.error(path, f"id lekcji {front.id!r} powinno zaczynać się od {lesson_id_prefix!r}")
    for s in steps:
        words = sum(len(b["md"].split()) for b in s["blocks"] if b["kind"] == "md")
        if words > 650:
            rep.warn(path, f"krok „{s['title']}” ma {words} słów (zalecane ≤ 600)")
    return {
        **front.model_dump(exclude_none=True),
        "intro": intro,
        "steps": steps,
        "items": items,
        "task_refs": task_refs,
    }


# --------------------------------------------------------------------------- wczytywanie całości


def load_yaml(path: Path, rep: Report) -> Any:
    try:
        return yaml.safe_load(path.read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError) as e:
        rep.error(path, f"YAML: {e}")
        return None


@dataclass
class Content:
    root: Path
    tracks: list[dict] = field(default_factory=list)
    modules: dict[str, dict] = field(default_factory=dict)
    lessons: dict[str, dict] = field(default_factory=dict)
    items: dict[str, dict] = field(default_factory=dict)
    tasks: dict[str, dict] = field(default_factory=dict)
    projects: dict[str, dict] = field(default_factory=dict)
    courses: list[dict] = field(default_factory=list)
    plan: dict = field(default_factory=dict)
    guides: list[dict] = field(default_factory=list)


def find_root(start: Path | None = None) -> Path:
    import os

    env = os.environ.get("LEARN_REPO")
    if env:
        return Path(env).expanduser() / "content"
    p = (start or Path.cwd()).resolve()
    for d in [p, *p.parents]:
        if (d / "content" / "tracks.yaml").exists():
            return d / "content"
    here = Path(__file__).resolve()
    for d in here.parents:
        if (d / "content" / "tracks.yaml").exists():
            return d / "content"
    raise SystemExit("Nie znalazłem katalogu content/. Ustaw LEARN_REPO=ścieżka/do/learn-platform")


def load_task(tdir: Path, rep: Report) -> dict | None:
    raw = load_yaml(tdir / "task.yaml", rep)
    if raw is None:
        return None
    try:
        t = TaskModel(**raw)
    except ValidationError as e:
        rep.error(tdir / "task.yaml", _pyd_msg(e))
        return None
    for f in ("README.md", "starter.py", "tests_public.py", "tests_hidden.py", "solution.py"):
        if not (tdir / f).exists():
            rep.error(tdir, f"brak pliku {f}")
            return None
    d = t.model_dump()
    d["statement"] = (tdir / "README.md").read_text(encoding="utf-8")
    d["dir"] = str(tdir)
    d["kind"] = "task"
    return d


def load(root: Path, rep: Report) -> Content:
    c = Content(root=root)
    tr = load_yaml(root / "tracks.yaml", rep) or {}
    for t in tr.get("tracks", []):
        try:
            c.tracks.append(TrackModel(**t).model_dump())
        except ValidationError as e:
            rep.error("tracks.yaml", _pyd_msg(e))
    track_ids = {t["id"] for t in c.tracks}

    for mfile in sorted(root.glob("*/*/module.yaml")):
        raw = load_yaml(mfile, rep)
        if raw is None:
            continue
        try:
            m = ModuleModel(**raw)
        except ValidationError as e:
            rep.error(mfile, _pyd_msg(e))
            continue
        if m.id != mfile.parent.name:
            rep.error(mfile, f"id modułu {m.id!r} różne od nazwy katalogu {mfile.parent.name!r}")
        if m.track not in track_ids:
            rep.error(mfile, f"nieznana ścieżka {m.track!r}")
        if m.id in c.modules:
            rep.error(mfile, f"duplikat modułu {m.id}")
        md = m.model_dump()
        md["lessons"] = []
        md["tasks"] = []
        c.modules[m.id] = md

        for ldir in sorted(p for p in mfile.parent.iterdir() if p.is_dir() and re.match(r"^\d\d-", p.name)):
            lf = ldir / "lesson.md"
            if not lf.exists():
                rep.error(ldir, "brak lesson.md")
                continue
            lesson = parse_lesson(lf, f"{m.id}.", rep)
            if lesson is None:
                continue
            lesson["module"] = m.id
            if lesson["id"] in c.lessons:
                rep.error(lf, f"duplikat lekcji {lesson['id']}")
            # zadania lekcji
            lesson_tasks = []
            for ref in lesson.pop("task_refs"):
                tdir = ldir / ref
                if not tdir.is_dir():
                    rep.error(lf, f"zadanie {ref} nie istnieje")
                    continue
                t = load_task(tdir, rep)
                if t is None:
                    continue
                expected = f"{lesson['id']}.{tdir.name}"
                if t["id"] != expected:
                    rep.error(tdir / "task.yaml", f"id {t['id']!r}, oczekiwano {expected!r}")
                t["lesson"] = lesson["id"]
                t["module"] = m.id
                if t["id"] in c.tasks:
                    rep.error(tdir, f"duplikat zadania {t['id']}")
                c.tasks[t["id"]] = t
                lesson_tasks.append(t["id"])
            # zamiana ref → id w blokach
            for blocks in [lesson["intro"], *[s["blocks"] for s in lesson["steps"]]]:
                for b in blocks:
                    if b["kind"] == "task":
                        b["id"] = f"{lesson['id']}.{Path(b.pop('ref')).name}"
            lesson["tasks"] = lesson_tasks
            for it in lesson.pop("items"):
                if it["id"] in c.items:
                    rep.error(lf, f"duplikat elementu {it['id']}")
                it["lesson"] = lesson["id"]
                c.items[it["id"]] = it
            c.lessons[lesson["id"]] = lesson
            md["lessons"].append(lesson["id"])
            md["tasks"].extend(lesson_tasks)

    for pfile in sorted(root.glob("projects/*/project.yaml")):
        raw = load_yaml(pfile, rep)
        if raw is None:
            continue
        try:
            p = ProjectModel(**raw)
        except ValidationError as e:
            rep.error(pfile, _pyd_msg(e))
            continue
        if p.id != pfile.parent.name:
            rep.error(pfile, f"id projektu {p.id!r} różne od katalogu")
        d = p.model_dump()
        readme = pfile.parent / "README.md"
        if not readme.exists():
            rep.error(pfile.parent, "brak README.md")
            continue
        d["statement"] = readme.read_text(encoding="utf-8")
        d["dir"] = str(pfile.parent)
        if p.kind == "algo":
            for f in ("starter.py", "tests_public.py", "tests_hidden.py", "solution.py"):
                if not (pfile.parent / f).exists():
                    rep.error(pfile.parent, f"projekt algo bez {f}")
        c.projects[p.id] = d

    cf = root / "courses.yaml"
    if cf.exists():
        for raw in (load_yaml(cf, rep) or {}).get("courses", []):
            try:
                c.courses.append(Course(**raw).model_dump())
            except ValidationError as e:
                rep.error(f"courses.yaml:{raw.get('id')}", _pyd_msg(e))

    pf = root / "plan.yaml"
    if pf.exists():
        c.plan = load_yaml(pf, rep) or {}

    for g in sorted(root.glob("guides/*.md")):
        text = g.read_text(encoding="utf-8")
        title = text.split("\n", 1)[0].lstrip("# ").strip()
        c.guides.append({"id": g.stem, "title": title, "md": text})
    return c


# --------------------------------------------------------------------------- reguły semantyczne


def check_graph(c: Content, rep: Report) -> None:
    for m in c.modules.values():
        for p in m["prerequisites"]:
            if p not in c.modules:
                rep.error(f"moduł {m['id']}", f"nieznany prerekwizyt {p}")
    # cykl: DFS
    color: dict[str, int] = {}

    def dfs(u: str, stack: list[str]) -> None:
        color[u] = 1
        for v in c.modules[u]["prerequisites"]:
            if v not in c.modules:
                continue
            if color.get(v) == 1:
                rep.error(f"moduł {u}", f"cykl prerekwizytów: {' → '.join([*stack, u, v])}")
            elif color.get(v) is None:
                dfs(v, [*stack, u])
        color[u] = 2

    for u in c.modules:
        if u not in color:
            dfs(u, [])
    for p in c.projects.values():
        for mid in p["after_modules"]:
            if mid not in c.modules:
                rep.error(f"projekt {p['id']}", f"nieznany moduł {mid}")


def check_items(c: Content, rep: Report) -> None:
    for it in c.items.values():
        if not it.get("explanation") and it["type"] in ("quiz_single", "quiz_multi", "cloze", "match", "order"):
            if not any(o.get("why") for o in it.get("options", [])):
                rep.warn(it["id"], "brak wyjaśnienia (explanation)")


def run_code_outputs(c: Content, rep: Report) -> int:
    """Uruchamia każdy element code_output i porównuje wynik z deklarowaną odpowiedzią."""
    n = 0
    for it in c.items.values():
        if it["type"] != "code_output" or not it.get("run", True):
            continue
        n += 1
        try:
            out = subprocess.run(
                [sys.executable, "-I", "-c", it["code"]], capture_output=True, text=True, timeout=10
            )
        except subprocess.TimeoutExpired:
            rep.error(it["id"], "kod działa dłużej niż 10 s")
            continue
        got = (out.stdout + (out.stderr.strip().splitlines()[-1] if out.returncode else "")).strip()
        if got != it["answer"].strip():
            rep.error(it["id"], f"code_output: kod wypisuje {got!r}, a odpowiedź to {it['answer']!r}")
        for d in it["distractors"]:
            if d.strip() == got:
                rep.error(it["id"], f"dystraktor {d!r} jest w rzeczywistości poprawny")
    return n


def _pytest(workdir: Path, files: list[str], timeout: float) -> tuple[bool, str]:
    try:
        r = subprocess.run(
            [sys.executable, "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider", *files],
            cwd=workdir,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
    except subprocess.TimeoutExpired:
        return False, f"przekroczony limit {timeout} s"
    return r.returncode == 0, (r.stdout + r.stderr)[-3000:]


def stage(src: Path, user_file: Path, dst: Path) -> None:
    """Przygotowuje katalog testowy: plik użytkownika jako rozwiazanie.py + testy + pomocnicze."""
    for f in src.iterdir():
        if f.is_file() and f.name not in ("solution.py", "starter.py", "task.yaml", "project.yaml"):
            shutil.copy(f, dst / f.name)
        elif f.is_dir() and f.name in ("data", "fixtures"):
            shutil.copytree(f, dst / f.name)
    shutil.copy(user_file, dst / "rozwiazanie.py")
    helper = Path(__file__).with_name("testhelpers.py")
    shutil.copy(helper, dst / "testhelpers.py")


def verify_solutions(c: Content, rep: Report, only: str | None = None) -> int:
    """Reguła 6: rozwiązanie wzorcowe przechodzi wszystkie testy, a starter ich nie przechodzi."""
    n = 0
    units = [(t["id"], Path(t["dir"]), t["limits"].get("time_s", 10)) for t in c.tasks.values()]
    units += [
        (p["id"], Path(p["dir"]), p["limits"].get("time_s", 60))
        for p in c.projects.values()
        if p["kind"] == "algo"
    ]
    for uid, d, limit in units:
        if only and not uid.startswith(only):
            continue
        n += 1
        with tempfile.TemporaryDirectory() as tmp:
            stage(d, d / "solution.py", Path(tmp))
            ok, out = _pytest(Path(tmp), ["tests_public.py", "tests_hidden.py"], timeout=max(60, limit * 6))
            if not ok:
                rep.error(uid, f"rozwiązanie wzorcowe NIE przechodzi testów:\n{out}")
        with tempfile.TemporaryDirectory() as tmp:
            stage(d, d / "starter.py", Path(tmp))
            ok, _ = _pytest(Path(tmp), ["tests_public.py"], timeout=60)
            if ok:
                rep.error(uid, "starter przechodzi testy publiczne (zadanie rozwiązane z góry)")
        # wolne rozwiązanie (opcjonalne) MUSI oblać test wydajności: dowód, że limity mają sens
        slow = d / "slow_solution.py"
        if slow.exists():
            with tempfile.TemporaryDirectory() as tmp:
                stage(d, slow, Path(tmp))
                ok, _ = _pytest(Path(tmp), ["tests_hidden.py", "-k", "wydajnosc"], timeout=max(120, limit * 10))
                if ok:
                    rep.error(uid, "naiwne rozwiązanie (slow_solution.py) przechodzi testy wydajności")
    return n


def validate(root: Path, run_code: bool = True, only: str | None = None) -> tuple[Content, Report, dict]:
    rep = Report()
    c = load(root, rep)
    check_graph(c, rep)
    check_items(c, rep)
    stats = {
        "ścieżki": len(c.tracks),
        "moduły": len(c.modules),
        "lekcje": len(c.lessons),
        "pytania i fiszki": len(c.items),
        "zadania": len(c.tasks),
        "projekty": len(c.projects),
        "kursy": len(c.courses),
    }
    if run_code:
        stats["uruchomione code_output"] = run_code_outputs(c, rep)
        stats["sprawdzone rozwiązania"] = verify_solutions(c, rep, only)
    types = Counter(it["type"] for it in c.items.values())
    stats["typy pytań"] = dict(types)
    return c, rep, stats


# --------------------------------------------------------------------------- paczka dla aplikacji


def build_bundle(c: Content) -> dict:
    def public_task(t: dict) -> dict:
        d = {k: v for k, v in t.items() if k not in ("dir",)}
        return d

    projects = {}
    for p in c.projects.values():
        d = {k: v for k, v in p.items() if k != "dir"}
        projects[p["id"]] = d
    return {
        "format": 1,
        "tracks": [
            {**t, "modules": sorted((m["id"] for m in c.modules.values() if m["track"] == t["id"]),
                                    key=lambda mid: c.modules[mid]["order"])}
            for t in c.tracks
        ],
        "modules": c.modules,
        "lessons": c.lessons,
        "items": c.items,
        "tasks": {k: public_task(t) for k, t in c.tasks.items()},
        "projects": projects,
        "courses": c.courses,
        "plan": c.plan,
        "guides": c.guides,
    }


def write_bundle(c: Content, out: Path) -> int:
    data = build_bundle(c)
    out.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    out.write_text(text, encoding="utf-8")
    return len(text)
