import { Icon, St } from "../components/Icon";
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
        {ok ? "skopiowano" : "kopiuj"}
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
  const mods = b.tracks.flatMap((t) => t.modules).filter((mid) => b.modules[mid].tasks.length > 0);
  const firstOpen = mods.find((mid) => b.modules[mid].tasks.some((t) => !d.tasksDone.has(t)));
  return (
    <>
      <header className="top">
        <h1>Praktyka</h1>
      </header>
      <p className="lead">
        Kod piszesz na komputerze, w swoim edytorze. Narzędzie <code>learn</code> pobiera zadanie i sprawdza je testami, także pod kątem czasu i
        pamięci. <a href="#/poradnik/praktyka-na-komputerze">Instalacja i polecenia</a>
      </p>
      <div className="cols even">
        <div>
          {due.length > 0 && (
            <>
              <h2 className="sec">Do ponownego rozwiązania · od zera, bez zaglądania</h2>
              <div className="rows">
                {due.map((t) => (
                  <a key={t.id} href={`#/zadanie/${t.id}`} className="rowi">
                    <span className="sq">
                      <Icon name="repeat" size={18} />
                    </span>
                    <span className="rowi-t">
                      <b>{b.tasks[t.id]?.title ?? t.id}</b>
                      <small>{t.why}</small>
                    </span>
                    <Icon name="right" size={18} className="chev" />
                  </a>
                ))}
              </div>
            </>
          )}
          <h2 className="sec">Zadania z lekcji</h2>
          {mods.map((mid) => {
            const m = b.modules[mid];
            const n = m.tasks.filter((t) => d.tasksDone.has(t)).length;
            return (
              <details key={mid} className="grp" open={mid === firstOpen}>
                <summary>
                  <St done={n === m.tasks.length} part={n / m.tasks.length} />
                  {m.title}
                  <span className="muted small num">
                    {n}/{m.tasks.length}
                  </span>
                  <Icon name="right" size={16} className="chev" />
                </summary>
                <div className="rows">
                  {m.tasks.map((tid) => (
                    <a key={tid} href={`#/zadanie/${tid}`} className="rowi">
                      <St done={d.tasksDone.has(tid)} />
                      <span className="rowi-t">
                        <b>{b.tasks[tid].title}</b>
                      </span>
                      <span className={"tag " + b.tasks[tid].difficulty}>{b.tasks[tid].difficulty}</span>
                    </a>
                  ))}
                </div>
              </details>
            );
          })}
        </div>
        <div>
          <h2 className="sec">Projekty łączące algorytmy</h2>
          <p className="small muted pad">
            Większe programy. W treści są tylko wymagania: dane, limity czasu i pamięci. Dobór algorytmów to część zadania.
          </p>
          <div className="rows">
            {algo.map((p) => {
              const ready = p.after_modules.every((m) => b.modules[m]?.lessons.every((l) => d.lessonsDone.has(l)));
              const done = d.tasksDone.has(p.id);
              return (
                <a key={p.id} href={`#/projekt/${p.id}`} className="rowi">
                  <St done={done} />
                  <span className="rowi-t">
                    <b>{p.title}</b>
                    <small>
                      ok. {p.estimated_hours} h
                      {!ready && !done ? " · po modułach " + p.after_modules.map((m) => String(b.modules[m]?.order).padStart(2, "0")).join(", ") : ""}
                    </small>
                  </span>
                  {ready && !done && <span className="tag acc">gotowy</span>}
                  <span className={"tag " + p.level}>{p.level}</span>
                </a>
              );
            })}
          </div>
          {other.length > 0 && (
            <>
              <h2 className="sec">Projekty portfolio</h2>
              <div className="rows">
                {other.map((p) => {
                  const doneN = p.milestones.filter((m) => d.checks.get(`proj:${p.id}:${m.id}`)).length;
                  return (
                    <a key={p.id} href={`#/projekt/${p.id}`} className="rowi">
                      <St done={doneN === p.milestones.length && doneN > 0} part={doneN / Math.max(1, p.milestones.length)} />
                      <span className="rowi-t">
                        <b>{p.title}</b>
                        <small>
                          {doneN}/{p.milestones.length} kroków · ok. {p.estimated_hours} h
                        </small>
                      </span>
                      <Icon name="right" size={18} className="chev" />
                    </a>
                  );
                })}
              </div>
            </>
          )}
        </div>
      </div>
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
      <div className="tags" style={{ marginBottom: 10 }}>
        <span className={"tag " + t.difficulty}>{t.difficulty}</span>
        {Object.entries(t.complexity ?? {}).map(([k, v]) => (
          <span key={k} className="tag">
            {k}: {v}
          </span>
        ))}
      </div>
      <article className="lesson">
        <Md text={t.statement} />
      </article>
      <section className="card">
        <h2>Na komputerze</h2>
        <div className="term">
          <Cmd text={`learn task get ${id}`} />
          <Cmd text={`learn task test ${id}`} />
          <Cmd text={`learn task submit ${id}`} />
        </div>
        <p className="small muted">
          Plik do edycji: <code>~/nauka/{id.replace(/\./g, "_")}/rozwiazanie.py</code>. Limit: 25 min (easy) / 40 min
          (medium). Potem podpowiedź, a dopiero na końcu rozwiązanie.
        </p>
        {done ? (
          <p>
            <span className="tag ok">zaliczone {done.count}×</span> ostatnio {new Date(done.last).toLocaleDateString("pl-PL")}.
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
      <div className="tags" style={{ marginBottom: 10 }}>
        <span className={"tag " + p.level}>{p.level}</span>
        <span className="tag">ok. {p.estimated_hours} h</span>
        {p.after_modules.map((m) => (
          <span key={m} className="tag">
            po: {b.modules[m]?.title}
          </span>
        ))}
      </div>
      <article className="lesson">
        <Md text={p.statement} />
      </article>
      {p.kind === "algo" && (
        <section className="card">
          <h2>Na komputerze</h2>
          <div className="term">
            <Cmd text={`learn task get ${id}`} />
            <Cmd text={`learn task test ${id}`} />
            <Cmd text={`learn task submit ${id}`} />
          </div>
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
