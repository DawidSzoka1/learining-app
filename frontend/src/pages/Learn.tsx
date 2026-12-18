import { Icon, Ring, trackColor } from "../components/Icon";
import { useDerived } from "../lib/ctx";
import { moduleProgress } from "../lib/derive";
import { addEvent, useBundle } from "../lib/store";
import { Md } from "../lib/md";

export function Bar({ value, total }: { value: number; total: number }) {
  const pct = total ? Math.round((100 * value) / total) : 0;
  return (
    <div className="bar" title={`${value}/${total}`}>
      <div style={{ width: `${pct}%` }} />
    </div>
  );
}

export function Tracks() {
  const b = useBundle();
  const d = useDerived();
  return (
    <>
      <header className="top">
        <h1>Nauka</h1>
        <a href="#/wiecej" className="iconbtn" aria-label="Więcej">
          <Icon name="menu" />
        </a>
      </header>
      {b.tracks.map((t) => {
        let done = 0;
        let total = 0;
        for (const mid of t.modules) {
          const p = moduleProgress(d, b, mid);
          done += p.lessons + p.tasks;
          total += p.total;
        }
        const color = trackColor(t.id);
        return (
          <a key={t.id} className={"card link trackitem" + (total ? "" : " soon")} href={`#/nauka/${t.id}`}>
            <span className="ti-ic" style={{ background: `color-mix(in srgb, ${color} 16%, transparent)` }}>
              {t.icon}
            </span>
            <span className="ti-body">
              <b>{t.title}</b>
              <small className="muted">{t.description}</small>
              {total > 0 ? (
                <small className="muted">
                  {t.modules.length} {t.modules.length === 1 ? "moduł" : t.modules.length < 5 ? "moduły" : "modułów"} · {done}/{total} lekcji i zadań
                </small>
              ) : (
                <small className="soonlbl">wkrótce, zgodnie z planem</small>
              )}
            </span>
            {total > 0 && (
              <Ring value={done} total={total} size={48} stroke={5} color={color}>
                <small>{Math.round((100 * done) / total)}%</small>
              </Ring>
            )}
          </a>
        );
      })}
      <a className="card link trackitem" href="#/praktyka">
        <span className="ti-ic" style={{ background: "color-mix(in srgb, #0ea5e9 16%, transparent)" }}>💻</span>
        <span className="ti-body">
          <b>Praktyka na komputerze</b>
          <small className="muted">Zadania z kodem, projekty łączące algorytmy i polecenia `learn`.</small>
        </span>
        <Icon name="right" size={18} className="chev" />
      </a>
    </>
  );
}

export function TrackPage({ id }: { id: string }) {
  const b = useBundle();
  const d = useDerived();
  const t = b.tracks.find((x) => x.id === id);
  if (!t) return <p>Nie ma takiej ścieżki.</p>;
  return (
    <>
      <header className="top">
        <a href="#/nauka" className="back">
          <Icon name="left" />
        </a>
        <h1>
          {t.icon} {t.title}
        </h1>
      </header>
      <p className="muted pad">{t.description}</p>
      {t.modules.length === 0 && <p className="pad muted">Moduły tej ścieżki dojdą zgodnie z planem nauki.</p>}
      {t.modules.map((mid) => {
        const m = b.modules[mid];
        const p = moduleProgress(d, b, mid);
        const locked = m.prerequisites.some((pr) => b.modules[pr] && !b.modules[pr].lessons.every((l) => d.lessonsDone.has(l)));
        return (
          <a key={mid} className={"card link" + (locked ? " dim" : "")} href={`#/modul/${mid}`}>
            <h3>
              {m.order}. {m.title} {p.total > 0 && p.lessons + p.tasks === p.total ? "✅" : ""}
            </h3>
            {m.description && <p className="muted small">{m.description}</p>}
            <Bar value={p.lessons + p.tasks} total={p.total} />
            <div className="small muted">
              lekcje {p.lessons}/{m.lessons.length} · zadania {p.tasks}/{m.tasks.length} · ok. {m.estimated_hours} h
              {locked ? " · najpierw poprzedni moduł" : ""}
            </div>
          </a>
        );
      })}
    </>
  );
}

export function ModulePage({ id }: { id: string }) {
  const b = useBundle();
  const d = useDerived();
  const m = b.modules[id];
  if (!m) return <p>Nie ma takiego modułu.</p>;
  return (
    <>
      <header className="top">
        <a href={`#/nauka/${m.track}`} className="back">
          <Icon name="left" />
        </a>
        <h1>{m.title}</h1>
      </header>
      {m.description && (
        <section className="card">
          <Md text={m.description} />
        </section>
      )}
      <section className="card">
        <h2>Lekcje</h2>
        <ul className="links">
          {m.lessons.map((lid) => (
            <li key={lid}>
              <a href={`#/lekcja/${lid}`}>
                {d.lessonsDone.has(lid) ? "✅ " : "○ "}
                {b.lessons[lid].title}
              </a>
              <span className="muted small"> · {b.lessons[lid].estimated_minutes} min</span>
            </li>
          ))}
        </ul>
      </section>
      {m.tasks.length > 0 && (
        <section className="card">
          <h2>Zadania z kodem (komputer)</h2>
          <ul className="links">
            {m.tasks.map((tid) => {
              const t = b.tasks[tid];
              return (
                <li key={tid}>
                  <a href={`#/zadanie/${tid}`}>
                    {d.tasksDone.has(tid) ? "✅ " : "○ "}
                    {t.title}
                  </a>
                  <span className="muted small"> · {t.difficulty}</span>
                </li>
              );
            })}
          </ul>
        </section>
      )}
      {m.external.length > 0 && (
        <section className="card">
          <h2>Zadania na LeetCode / NeetCode</h2>
          <p className="small muted">
            Liczy się samodzielnie: easy ≤ 25 min, medium ≤ 40 min, i umiesz powiedzieć złożoność.
          </p>
          <ul className="checks">
            {m.external.map((x) => {
              const on = d.externalDone.has(x.url);
              return (
                <li key={x.url}>
                  <label>
                    <input type="checkbox" checked={on} onChange={() => addEvent("external_done", { url: x.url, done: !on })} />
                    <a href={x.url} target="_blank" rel="noreferrer">
                      {x.title}
                    </a>{" "}
                    <span className="muted small">
                      · {x.site} · {x.difficulty}
                      {x.note ? ` · ${x.note}` : ""}
                    </span>
                  </label>
                </li>
              );
            })}
          </ul>
        </section>
      )}
      {m.resources.length > 0 && (
        <section className="card">
          <h2>Materiały (darmowe)</h2>
          <ul className="links">
            {m.resources.map((r) => (
              <li key={r.url}>
                <a href={r.url} target="_blank" rel="noreferrer">
                  {r.title}
                </a>
                <span className="muted small">
                  {" "}
                  · {r.kind}
                  {r.note ? ` · ${r.note}` : ""}
                </span>
              </li>
            ))}
          </ul>
        </section>
      )}
    </>
  );
}
