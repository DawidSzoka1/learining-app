"""Jednorazowa migracja devopsLearning/algorytmy → content/algorithms (format z docs/04-format-tresci.md).

Generuje: module.yaml, lesson.md (teoria + miejsce na quiz), katalogi zadań (README, starter, testy publiczne,
rozwiązanie). Quizy i testy ukryte są pisane ręcznie po migracji (plik quiz.md i tests_hidden.py).
Uruchomienie: python tools/migrate_algorytmy.py ŚCIEŻKA/devopsLearning/algorytmy content/algorithms
"""

from __future__ import annotations

import ast
import re
import sys
import textwrap
from pathlib import Path

SLUGS = {
    1: ("a01-zlozonosc-tablice", "Złożoność O(n) i tablice"),
    2: ("a02-hash-mapy", "Hash mapy i zbiory"),
    3: ("a03-stringi", "Stringi"),
    4: ("a04-two-pointers", "Dwa wskaźniki (two pointers)"),
    5: ("a05-stos", "Stos"),
    6: ("a06-binary-search", "Wyszukiwanie binarne"),
    7: ("a07-sliding-window", "Przesuwane okno (sliding window)"),
    8: ("a08-linked-list", "Lista jednokierunkowa (linked list)"),
    9: ("a09-drzewa", "Drzewa binarne, BFS i DFS"),
    10: ("a10-heap", "Kopiec (heap)"),
    11: ("a11-grafy", "Grafy: BFS, DFS, sortowanie topologiczne"),
    12: ("a12-backtracking", "Backtracking"),
}
HELPER_NAMES = {"Wezel", "z_listy", "do_listy", "z_poziomow"}


def stub(node: ast.AST) -> ast.AST:
    """Zostawia sygnaturę i docstring, ciało zamienia na raise NotImplementedError."""
    raise_ = ast.parse("raise NotImplementedError").body[0]
    if isinstance(node, ast.FunctionDef):
        doc = ast.get_docstring(node, clean=False)
        node.body = ([ast.Expr(ast.Constant(doc))] if doc else []) + [raise_]
    elif isinstance(node, ast.ClassDef):
        for i, sub in enumerate(node.body):
            if isinstance(sub, ast.FunctionDef):
                node.body[i] = stub(sub)
    return node


def section(md: str, start_pat: str, end_pat: str) -> str:
    m = re.search(start_pat, md, re.M)
    if not m:
        return ""
    rest = md[m.end():]
    e = re.search(end_pat, rest, re.M)
    return rest[: e.start()] if e else rest


def main(src: Path, dst: Path) -> None:
    for n, (mod_id, title) in SLUGS.items():
        nn = f"{n:02d}"
        md_path = next(src.glob(f"{nn}-*.md"))
        md = md_path.read_text(encoding="utf-8")
        z_src = (src / f"{nn}_zadania.py").read_text(encoding="utf-8")
        r_src = (src / "_rozwiazania" / f"{nn}_rozwiazania.py").read_text(encoding="utf-8")
        z, r = ast.parse(z_src), ast.parse(r_src)
        z_defs = {d.name: d for d in z.body if isinstance(d, (ast.FunctionDef, ast.ClassDef))}
        r_defs = {d.name: d for d in r.body if isinstance(d, (ast.FunctionDef, ast.ClassDef))}
        z_imports = [ast.unparse(d) for d in z.body if isinstance(d, (ast.Import, ast.ImportFrom))]
        r_imports = [ast.unparse(d) for d in r.body if isinstance(d, (ast.Import, ast.ImportFrom))]
        tests = [d for d in z.body if isinstance(d, ast.FunctionDef) and d.name.startswith("test_")]
        test_helpers = [d for d in z.body if isinstance(d, ast.FunctionDef) and d.name.startswith("_")]
        helpers = [z_defs[h] for h in HELPER_NAMES if h in z_defs]
        entry_names = [k for k in r_defs if not k.startswith("_") and k not in HELPER_NAMES]

        mdir = dst / mod_id
        ldir = mdir / "01-lekcja"
        ldir.mkdir(parents=True, exist_ok=True)
        (mdir / "module.yaml").write_text(
            f"id: {mod_id}\ntitle: \"{title}\"\ntrack: algorithms\norder: {n}\n"
            f"prerequisites: [{SLUGS[n - 1][0] if n > 1 else ''}]\nestimated_hours: 4\n"
            f"interview_tags: [coding]\n",
            encoding="utf-8",
        )

        heads = list(re.finditer(r"^### (\d+)\. (.+)$", md, re.M))
        task_dirs = []
        for i, (h, test) in enumerate(zip(heads, tests, strict=True)):
            called = {x.id for x in ast.walk(test) if isinstance(x, ast.Name)} | {
                x.func.id for x in ast.walk(test) if isinstance(x, ast.Call) and isinstance(x.func, ast.Name)
            }
            entries = [e for e in entry_names if e in called]
            assert entries, (nn, test.name)
            raw_title = h.group(2)
            lvl = re.search(r"\(([^)]*)\)\s*$", raw_title)
            lvl_s = lvl.group(1) if lvl else "easy"
            difficulty = "medium" if "medium" in lvl_s else "easy"
            clean_title = re.sub(r"\s*\([^)]*\)\s*$", "", raw_title)
            slug = f"t{i + 1}-" + entries[0].replace("_", "-").lower()
            tdir = ldir / "tasks" / slug
            tdir.mkdir(parents=True, exist_ok=True)
            end = heads[i + 1].start() if i + 1 < len(heads) else re.search(r"^## ", md[h.end():], re.M).start() + h.end()
            body = md[h.end(): end].strip()
            (tdir / "README.md").write_text(f"# {clean_title}\n\n{body}\n", encoding="utf-8")
            uses_helpers = bool(helpers) and any(x in called for x in HELPER_NAMES)
            helper_import = "from pomocnicze import Wezel, " + ", ".join(
                sorted(x for x in HELPER_NAMES - {"Wezel"} if x in z_defs)) if helpers else ""
            if helpers:
                (tdir / "pomocnicze.py").write_text(
                    '"""Gotowe klasy i funkcje do zadania (nie zmieniaj)."""\n'
                    + "\n".join(z_imports) + "\n\n\n"
                    + "\n\n\n".join(ast.unparse(hh) for hh in helpers) + "\n",
                    encoding="utf-8",
                )
            starter_parts = [f'"""{clean_title}. Treść: TRESC.md. Testy: learn task test <id>."""']
            imps = [x for x in z_imports]
            if helpers:
                imps.append(helper_import)
            starter_parts.append("\n".join(imps))
            starter_parts += [ast.unparse(stub(ast.parse(ast.unparse(z_defs[e])).body[0])) for e in entries]
            (tdir / "starter.py").write_text("\n\n\n".join(p for p in starter_parts if p) + "\n", encoding="utf-8")
            sol_parts = [f'"""Rozwiązanie wzorcowe: {clean_title}."""', "\n".join(r_imports + ([helper_import] if helpers else []))]
            sol_parts += [ast.unparse(r_defs[k]) for k in r_defs if k.startswith("_")]
            sol_parts += [ast.get_source_segment(r_src, r_defs[e]) for e in entries]
            (tdir / "solution.py").write_text("\n\n\n".join(p for p in sol_parts if p) + "\n", encoding="utf-8")
            t_imports = ["from rozwiazanie import *  # noqa: F403"]
            if helpers and uses_helpers:
                t_imports.append(helper_import)
            t_parts = ['"""Testy publiczne (te same, które widzisz w treści)."""', "\n".join(t_imports)]
            t_parts += [ast.unparse(th) for th in test_helpers if th.name in called]
            t_parts.append(ast.get_source_segment(z_src, test))
            (tdir / "tests_public.py").write_text("\n\n\n".join(t_parts) + "\n", encoding="utf-8")
            (tdir / "task.yaml").write_text(
                f"id: {mod_id}.l01.{slug}\ntitle: \"{clean_title}\"\ndifficulty: {difficulty}\n"
                f"entrypoints: [{', '.join(entries)}]\nlimits: {{time_s: 10}}\nhints: []\n",
                encoding="utf-8",
            )
            task_dirs.append(slug)

        h1 = re.match(r"# (.+)", md).group(1)
        intro = section(md, r"^# .+$", r"^## ")
        intro = re.sub(r"\n?Plan \(ok\.[^\n]*(\n[^\n]+)*", "", intro).strip()
        theory = section(md, r"^## Teoria.*$", r"^## (Zadania|Jak robić)")
        notes = section(md, r"^## Do zeszytu.*$", r"^## Po angielsku")
        english = section(md, r"^## Po angielsku.*$", r"\Z")
        lesson = (
            f"---\nid: {mod_id}.l01\ntitle: \"{title}\"\nestimated_minutes: 75\nobjectives:\n  - \"TODO\"\n---\n\n"
            f"{intro}\n\n## Teoria\n\n{theory.strip()}\n\n<!-- QUIZ -->\n\n## Praktyka\n\n"
            "Zadania robisz na komputerze: `learn task get <id>`, potem `learn task test <id>` i "
            "`learn task submit <id>`.\nLimit: 25 min na zadanie. Najpierw rozpisz przykład na kartce, potem pisz kod.\n\n"
        )
        lesson += "\n\n".join(f":::task{{ref=tasks/{t}}}\n:::" for t in task_dirs) + "\n\n"
        lesson += f"## Do zeszytu\n\n{notes.strip()}\n\n## Po angielsku (2 min, na głos)\n\n{english.strip()}\n"
        (ldir / "lesson.md").write_text(lesson, encoding="utf-8")
        print(mod_id, h1, len(task_dirs))


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
