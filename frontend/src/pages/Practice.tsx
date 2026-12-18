import { Icon } from "../components/Icon";
import { useState } from "react";
import { useDerived } from "../lib/ctx";
import { tasksDue } from "../lib/derive";
import { addEvent, useBundle } from "../lib/store";
import { Md } from "../lib/md";

function Cmd({ text }: { text: string }) {
  const [ok, setOk] = useState(false);
  return (
    <div className="cmd">
      <code>{text}</code>
      <button
        onClick={() => {
          void navigator.clipboard?.writeText(text);
          setOk(true);
          setTimeout(() => setOk(false), 1200);
        }}
      >
        {ok ? "✓" : "kopiuj"}
      </button>
    </div>
  );
}

export function Practice() {
  const b = useBundle();
  const d = useDerived();
  const due = tasksDue(d, b);
  const algo = Object.values(b.projects).filter((p) => p.kind === "algo");
  const other = Object.values(b.projects).filter((p) => p.kind !== "algo");
  return (
    <>
      <header className="top">
        <h1>Praktyka</h1>
      </header>
      <section className="card">
        <h2>Jak to działa</h2>
        <p>
          Teoria i quizy są na telefonie, a kod piszesz na komputerze. Zadanie pobierasz poleceniem <code>learn</code>,
          piszesz rozwiązanie w swoim edytorze i sprawdzasz testami. Zaliczenie zapisuje się w postępie i (po
          synchronizacji) widać je tutaj.
        </p>
        <a href="#/poradnik/praktyka-na-komputerze">Instalacja i polecenia →</a>
      </section>
      {due.length > 0 && (
        <section className="card accent">
          <h2>Do ponownego rozwiązania</h2>
          <p className="small muted">Rozwiąż od zera, bez zaglądania do poprzedniego kodu. To utrwala wzorzec.</p>
          <ul className="links">
            {due.map((t) => (
              <li key={t.id}>
                <a href={`#/zadanie/${t.id}`}>{b.tasks[t.id]?.title ?? t.id}</a> <span className="muted small">· {t.why}</span>
              </li>
            ))}
          </ul>
        </section>
      )}
      <section className="card">
        <h2>Projekty łączące algorytmy</h2>
        <p className="small muted">
          Większe programy: w treści są tylko wymagania (dane, limity czasu i pamięci), bez nazw algorytmów. Dobór
          technik to część zadania.
        </p>
        <ul className="links">
          {algo.map((p) => {
            const ready = p.after_modules.every((m) => b.modules[m]?.lessons.every((l) => d.lessonsDone.has(l)));
            const done = d.tasksDone.has(p.id);
            return (
              <li key={p.id}>
                <a href={`#/projekt/${p.id}`}>
                  {done ? "✅ " : ready ? "🟢 " : "⏳ "}
                  {p.title}
                </a>
                <span className="muted small">
                  {" "}
                  · {p.level} · ok. {p.estimated_hours} h{!ready && !done ? " · po modułach: " + p.after_modules.map((m) => b.modules[m]?.order).join(", ") : ""}
                </span>
              </li>
            );
          })}
        </ul>
      </section>
      {other.length > 0 && (
        <section className="card">
          <h2>Projekty portfolio i „napisz sam”</h2>
          <ul className="links">
            {other.map((p) => {
              const doneN = p.milestones.filter((m) => d.checks.get(`proj:${p.id}:${m.id}`)).length;
              return (
                <li key={p.id}>
                  <a href={`#/projekt/${p.id}`}>
                    {doneN === p.milestones.length && doneN > 0 ? "✅ " : "○ "}
                    {p.title}
                  </a>
                  <span className="muted small">
                    {" "}
                    · {doneN}/{p.milestones.length} kroków · ok. {p.estimated_hours} h
                  </span>
                </li>
              );
            })}
          </ul>
        </section>
      )}
      <section className="card">
        <h2>Zadania z lekcji</h2>
        {b.tracks
          .flatMap((t) => t.modules)
          .filter((mid) => b.modules[mid].tasks.length > 0)
          .map((mid) => {
            const m = b.modules[mid];
            const n = m.tasks.filter((t) => d.tasksDone.has(t)).length;
            return (
              <details key={mid}>
                <summary>
                  {m.title} <span className="muted small">· {n}/{m.tasks.length}</span>
                </summary>
                <ul className="links">
                  {m.tasks.map((tid) => (
                    <li key={tid}>
                      <a href={`#/zadanie/${tid}`}>
                        {d.tasksDone.has(tid) ? "✅ " : "○ "}
                        {b.tasks[tid].title}
                      </a>
                      <span className="muted small"> · {b.tasks[tid].difficulty}</span>
                    </li>
                  ))}
                </ul>
              </details>
            );
          })}
      </section>
    </>
  );
}

function Hints({ hints }: { hints: string[] }) {
  const [n, setN] = useState(0);
  if (!hints.length) return null;
  return (
    <section className="card">
      <h2>Podpowiedzi</h2>
      <ol>
        {hints.slice(0, n).map((h) => (
          <li key={h}>
            <Md text={h} inline />
          </li>
        ))}
      </ol>
      {n < hints.length && (
        <button onClick={() => setN(n + 1)}>
          Pokaż podpowiedź {n + 1}/{hints.length}
        </button>
      )}
    </section>
  );
}

export function TaskPage({ id }: { id: string }) {
  const b = useBundle();
  const d = useDerived();
  const t = b.tasks[id];
  if (!t) return <p>Nie ma takiego zadania.</p>;
  const done = d.tasksDone.get(id);
  return (
    <>
      <header className="top">
        <a href={`#/modul/${t.module}`} className="back">
          <Icon name="left" />
        </a>
        <h1 className="small-h">{t.title}</h1>
      </header>
      <section className="card">
        <Md text={t.statement} />
      </section>
      <section className="card">
        <h2>Na komputerze</h2>
        <Cmd text={`learn task get ${id}`} />
        <Cmd text={`learn task test ${id}`} />
        <Cmd text={`learn task submit ${id}`} />
        <p className="small muted">
          Plik do edycji: <code>~/nauka/{id.replace(/\./g, "_")}/rozwiazanie.py</code>. Limit: 25 min (easy) / 40 min
          (medium). Potem podpowiedź, a dopiero na końcu rozwiązanie.
        </p>
        {done ? (
          <p>
            ✅ Zaliczone {done.count}× (ostatnio {new Date(done.last).toLocaleDateString("pl-PL")}).
            {t.pattern ? (
              <>
                {" "}
                Wzorzec: <b>{t.pattern}</b>.
              </>
            ) : null}
          </p>
        ) : (
          <button
            className="small-btn"
            onClick={() => {
              if (confirm("Oznaczyć jako zaliczone bez testów? Rób to tylko, jeśli testy przeszły na innym komputerze."))
                addEvent("task_done", { task: id, hints: 0, manual: true });
            }}
          >
            Oznacz ręcznie jako zaliczone
          </button>
        )}
      </section>
      <Hints hints={t.hints} />
    </>
  );
}

export function ProjectPage({ id }: { id: string }) {
  const b = useBundle();
  const d = useDerived();
  const p = b.projects[id];
  if (!p) return <p>Nie ma takiego projektu.</p>;
  const done = d.tasksDone.has(id);
  return (
    <>
      <header className="top">
        <a href="#/praktyka" className="back">
          <Icon name="left" />
        </a>
        <h1 className="small-h">{p.title}</h1>
      </header>
      <section className="card">
        <p className="muted small">
          {p.kind === "algo" ? "Projekt algorytmiczny" : "Projekt"} · {p.level} · ok. {p.estimated_hours} h
          {p.after_modules.length ? ` · po modułach: ${p.after_modules.map((m) => b.modules[m]?.title).join(", ")}` : ""}
        </p>
        <Md text={p.statement} />
      </section>
      {p.kind === "algo" && (
        <section className="card">
          <h2>Na komputerze</h2>
          <Cmd text={`learn task get ${id}`} />
          <Cmd text={`learn task test ${id}`} />
          <Cmd text={`learn task submit ${id}`} />
          {done && p.techniques_revealed.length > 0 && (
            <details>
              <summary>Techniki w rozwiązaniu wzorcowym (po zaliczeniu)</summary>
              <ul>
                {p.techniques_revealed.map((x) => (
                  <li key={x}>{x}</li>
                ))}
              </ul>
            </details>
          )}
        </section>
      )}
      {p.milestones.length > 0 && (
        <section className="card">
          <h2>Kroki</h2>
          <ul className="checks">
            {p.milestones.map((m) => {
              const key = `proj:${id}:${m.id}`;
              const on = d.checks.get(key) ?? false;
              return (
                <li key={m.id}>
                  <label>
                    <input type="checkbox" checked={on} onChange={() => addEvent("check", { key, done: !on })} />
                    <span>
                      <Md text={m.text} inline />
                      {m.hint && (
                        <div className="small muted">
                          <Md text={m.hint} inline />
                        </div>
                      )}
                    </span>
                  </label>
                </li>
              );
            })}
          </ul>
        </section>
      )}
      <Hints hints={p.hints} />
    </>
  );
}
