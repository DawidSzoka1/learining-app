"""Jednorazowo: lekcje Linux 01-02 z devopsLearning -> content/cs/. Teoria (###) -> kroki, terminal -> 1 krok."""
import re, sys
from pathlib import Path

SRC = Path(sys.argv[1])
OUT = Path(__file__).resolve().parents[1] / "content" / "cs"

def convert(md: str) -> str:
    parts = re.split(r"^## ", md, flags=re.M)
    body = []
    for p in parts[1:]:
        head, _, rest = p.partition("\n")
        if head.startswith("1. Teoria"):
            for sub in re.split(r"^### ", rest, flags=re.M)[1:]:
                t, _, r = sub.partition("\n")
                t = re.sub(r"^\d+\.\s*", "", t).strip()
                body.append(f"## {t}\n{r.strip().rstrip('-').strip()}\n")
        elif head.startswith("2. Terminal"):
            r = rest.strip().rstrip("-").strip()
            r = r.replace("Przy każdej komendzie zapisz w zeszycie jednym zdaniem, co pokazała.",
                          "Na komputerze z Linuksem (albo WSL). Przy każdej komendzie powiedz sobie jednym zdaniem, co pokazała.")
            body.append(f"## Ćwiczenia w terminalu (na komputerze)\n{r}\n")
        elif head.startswith("3. Bandit"):
            r = rest.strip().rstrip("-").strip()
            body.append(f"## Bandit (opcjonalnie)\n{r}\n")
    return "\n".join(body)

for name, mid, lid, title, mins, objs, sources in [
    ("01-linux-procesy.md", "c01-linux-procesy", "c01-linux-procesy.l01", "Linux: jądro, procesy i sygnały", 90,
     ["Rozumiem różnicę między jądrem a user space i czym jest syscall",
      "Odróżniam program, proces i wątek; wiem, co to PID, PPID i PID 1",
      "Wiem, jak powstaje proces (fork + exec) i jak go zatrzymać sygnałami",
      "Czytam stany procesów, load average i sprawdzam, kto zajmuje port"],
     [("roadmap.sh: Linux (Process Management)", "https://roadmap.sh/linux", "docs"),
      ("The Linux Command Line, rozdz. 10 „Processes” (darmowy PDF)", "https://linuxcommand.org/tlcl.php", "book")]),
    ("02-linux-pliki-uprawnienia.md", "c02-linux-pliki", "c02-linux-pliki.l01", "Linux: pliki, uprawnienia i użytkownicy", 100,
     ["Znam układ katalogów (FHS) i wiem, co przechowuje i-węzeł",
      "Odróżniam dowiązanie twarde od miękkiego",
      "Czytam i ustawiam uprawnienia rwx (zapis literowy i liczbowy), rozumiem umask i bity specjalne",
      "Zarządzam użytkownikami i grupami, rozumiem różnicę między su a sudo"],
     [("roadmap.sh: Linux (Files, Permissions, Users)", "https://roadmap.sh/linux", "docs"),
      ("The Linux Command Line, rozdz. 9 „Permissions” (darmowy PDF)", "https://linuxcommand.org/tlcl.php", "book")]),
]:
    md = (SRC / name).read_text()
    d = OUT / mid / "01-lekcja"
    d.mkdir(parents=True, exist_ok=True)
    fm = ["---", f"id: {lid}", f'title: "{title}"', f"estimated_minutes: {mins}", "objectives:"]
    fm += [f'  - "{o}"' for o in objs]
    fm += ["sources:"]
    for t, u, k in sources:
        fm += [f'  - title: "{t}"', f'    url: "{u}"', f"    kind: {k}"]
    fm += ["---", ""]
    (d / "lesson.md").write_text("\n".join(fm) + convert(md) + "\n<!-- QUIZ -->\n")
    print("ok", d)
