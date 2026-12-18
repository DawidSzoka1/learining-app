"""Wstawia cele i sekcję „Sprawdź się” do lesson.md (zastępuje znacznik <!-- QUIZ --> i TODO w celach).
Użycie: python tools/put_quiz.py content/.../lesson.md < plik  (plik: cele w liniach '- ...', potem '---', potem bloki)"""
import sys
from pathlib import Path

p = Path(sys.argv[1])
src = sys.stdin.read()
cele, quiz = src.split("\n---\n", 1)
s = p.read_text(encoding="utf-8")
import json

obj = "\n".join(f"  - {json.dumps(c[2:].strip(), ensure_ascii=False)}" for c in cele.strip().splitlines() if c.startswith("- "))
assert '  - "TODO"' in s and "<!-- QUIZ -->" in s, "brak znaczników"
s = s.replace('  - "TODO"', obj).replace("<!-- QUIZ -->", "## Sprawdź się\n\n" + quiz.strip() + "\n")
p.write_text(s, encoding="utf-8")
