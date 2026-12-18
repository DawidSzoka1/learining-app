import { Icon, St, TrackSq, trackColor } from "../components/Icon";
import { useDerived } from "../lib/ctx";
import { moduleProgress } from "../lib/derive";
import { addEvent, useBundle } from "../lib/store";
import { Md } from "../lib/md";
import { plural } from "./Today";

export function Bar({ value, total, color }: { value: number; total: number; color?: string }) {
  const pct = total ? Math.round((100 * value) / total) : 0;
  return (
    <div className="pbar" title={`${value}/${total}`}>
      <div className="bar">
        <div style={{ width: `${pct}%`, background: color }} />
      </div>
      <span>
        {value}/{total}
      </span>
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
        <a href="#/wiecej" className="iconbtn only-mobile" aria-label="Więcej">
          <Icon name="menu" />
        </a>
      </header>
      <div className="trackgrid">
        {b.tracks.map((t) => {
          let done = 0;
          let total = 0;
          for (const mid of t.modules) {
            const p = moduleProgress(d, b, mid);
            done += p.lessons + p.tasks;
            total += p.total;
          }
          const n = t.modules.length;
          return (
            <a key={t.id} className={"trackcard2" + (total ? "" : " soon")} href={`#/nauka/${t.id}`}>
              <span className="hd">
                <TrackSq id={t.id} size={40} />
                <b>{t.title}</b>
                {total > 0 ? <Icon name="right" size={18} className="chev" /> : <span className="tag">wkrótce</span>}
              </span>
              <p>{t.description}</p>
              {total > 0 && (
                <>
                  <Bar value={done} total={total} color={trackColor(t.id)} />
                  <span className="small muted">
                    {n} {plural(n, "moduł", "moduły", "modułów")} · lekcje i zadania z kodem
                  </span>
                </>
              )}
            </a>
          );
        })}
        <a className="trackcard2" href="#/praktyka">
          <span className="hd">
            <span className="sq" style={{ width: 40, height: 40 }}>
              <Icon name="terminal" size={21} />
            </span>
            <b>Praktyka na komputerze</b>
            <Icon name="right" size={18} className="chev" />
          </span>
          <p>Wszystkie zadania z kodem, projekty łączące algorytmy i polecenia narzędzia learn.</p>
        </a>
      </div>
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
        <a href="#/nauka" className="back" aria-label="Wróć">
          <Icon name="left" />
        </a>
        <h1>{t.title}</h1>
      </header>
      <p className="lead">{t.description}</p>
      {t.modules.length === 0 && (
        <section className="card empty">
          <TrackSq id={t.id} />
          <p>Moduły tej ścieżki dojdą zgodnie z planem nauki.</p>
          <p className="muted small">Do tego czasu korzystaj z kursów przypisanych do tej ścieżki w katalogu kursów.</p>
          <a className="btn" href="#/kursy">
            Zobacz kursy
          </a>
        </section>
      )}
      <div className="rows">
        {t.modules.map((mid) => {
          const m = b.modules[mid];
          const p = moduleProgress(d, b, mid);
          const done = p.lessons + p.tasks;
          const locked = m.prerequisites.some((pr) => b.modules[pr] && !b.modules[pr].lessons.every((l) => d.lessonsDone.has(l)));
          return (
            <a key={mid} className={"rowi" + (locked ? " dim" : "")} href={`#/modul/${mid}`}>
              {p.total > 0 && done === p.total ? <St done /> : <span className="sq n">{String(m.order).padStart(2, "0")}</span>}
              <span className="rowi-t">
                <b>{m.title}</b>
                <small>
                  {locked ? "najpierw poprzedni moduł · " : ""}
                  lekcje {p.lessons}/{m.lessons.length}
                  {m.tasks.length ? ` · zadania ${p.tasks}/${m.tasks.length}` : ""} · ok. {m.estimated_hours} h
                </small>
                <span className="bar" style={{ maxWidth: 260 }}>
                  <div style={{ width: `${(100 * done) / Math.max(1, p.total)}%`, background: trackColor(t.id) }} />
                </span>
              </span>
              {locked ? <Icon name="lock" size={17} className="chev" /> : <Icon name="right" size={18} className="chev" />}
            </a>
          );
        })}
      </div>
    </>
  );
}

export function ModulePage({ id }: { id: string }) {
  const b = useBundle();
  const d = useDerived();
  const m = b.modules[id];
  if (!m) return <p>Nie ma takiego modułu.</p>;
  const extDone = m.external.filter((x) => d.externalDone.has(x.url)).length;
  return (
    <>
      <header className="top">
        <a href={`#/nauka/${m.track}`} className="back" aria-label="Wróć">
          <Icon name="left" />
        </a>
        <div style={{ flex: 1 }}>
          <div className="eyebrow">Moduł {String(m.order).padStart(2, "0")}</div>
          <h1>{m.title}</h1>
        </div>
      </header>
      {m.description && <p className="lead">{m.description}</p>}
      <div className="cols even">
        <div>
          <h2 className="sec">Lekcje · teoria i pytania</h2>
          <div className="rows">
            {m.lessons.map((lid) => (
              <a key={lid} href={`#/lekcja/${lid}`} className="rowi">
                <St done={d.lessonsDone.has(lid)} />
                <span className="rowi-t">
                  <b>{b.lessons[lid].title}</b>
                  <small>ok. {b.lessons[lid].estimated_minutes} min</small>
                </span>
                <Icon name="right" size={18} className="chev" />
              </a>
            ))}
          </div>
          {m.tasks.length > 0 && (
            <>
              <h2 className="sec">Zadania z kodem · na komputerze</h2>
              <div className="rows">
                {m.tasks.map((tid) => {
                  const t = b.tasks[tid];
                  return (
                    <a key={tid} href={`#/zadanie/${tid}`} className="rowi">
                      <St done={d.tasksDone.has(tid)} />
                      <span className="rowi-t">
                        <b>{t.title}</b>
                      </span>
                      <span className={"tag " + t.difficulty}>{t.difficulty}</span>
                    </a>
                  );
                })}
              </div>
            </>
          )}
        </div>
        <div>
          {m.external.length > 0 && (
            <>
              <h2 className="sec">
                Potem na LeetCode · {extDone}/{m.external.length}
              </h2>
              <section className="card" style={{ marginTop: 0 }}>
                <p className="small muted">Samodzielnie i na czas: easy do 25 min, medium do 40 min. Na koniec powiedz złożoność.</p>
                <ul className="checks">
                  {m.external.map((x) => {
                    const on = d.externalDone.has(x.url);
                    return (
                      <li key={x.url} className={on ? "on" : ""}>
                        <label>
                          <input type="checkbox" checked={on} onChange={() => addEvent("external_done", { url: x.url, done: !on })} />
                          <span style={{ flex: 1 }}>
                            <a href={x.url} target="_blank" rel="noreferrer">
                              {x.title}
                            </a>
                            {x.note && <span className="small muted"> · {x.note}</span>}
                          </span>
                          <span className={"tag " + x.difficulty}>{x.difficulty}</span>
                        </label>
                      </li>
                    );
                  })}
                </ul>
              </section>
            </>
          )}
          {m.resources.length > 0 && (
            <>
              <h2 className="sec">Darmowe materiały</h2>
              <div className="rows">
                {m.resources.map((r) => (
                  <a key={r.url} href={r.url} target="_blank" rel="noreferrer" className="rowi">
                    <span className="rowi-t">
                      <b>{r.title}</b>
                      {r.note && <small>{r.note}</small>}
                    </span>
                    <span className="tag">{r.kind}</span>
                    <Icon name="external" size={16} className="chev" />
                  </a>
                ))}
              </div>
            </>
          )}
        </div>
      </div>
    </>
  );
}
