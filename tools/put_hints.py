"""Ustawia podpowiedzi, wzorzec i złożoność w task.yaml. Użycie: python tools/put_hints.py KATALOG_ZADAŃ < yaml
yaml: {t1-xxx: {hints: [...], pattern: ..., complexity: {...}}}"""
import sys
from pathlib import Path

import yaml

base = Path(sys.argv[1])
data = yaml.safe_load(sys.stdin.read())
for slug, upd in data.items():
    f = base / slug / "task.yaml"
    d = yaml.safe_load(f.read_text(encoding="utf-8"))
    d.update(upd)
    f.write_text(yaml.safe_dump(d, allow_unicode=True, sort_keys=False, width=110), encoding="utf-8")
