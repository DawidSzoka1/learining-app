import { Icon, St } from "../components/Icon";
import { ItemView, type Result } from "../components/ItemView";
import { go, useDerived } from "../lib/ctx";
import { GRADE } from "../lib/derive";
import { addEvent, useBundle } from "../lib/store";
import { Md } from "../lib/md";
import type { Block } from "../lib/types";

function Blocks({ blocks }: { blocks: Block[] }) {
  const b = useBundle();
  const d = useDerived();
  return (
    <>
      {blocks.map((bl, i) => {
        if (bl.kind === "md") return <Md key={i} text={bl.md} />;
        if (bl.kind === "item") {
          const item = b.items[bl.id];
          const onResult = (r: Result) => {
            // Pierwsze spotkanie z pytaniem tworzy kartę powtórek; ponowne czytanie lekcji nie psuje harmonogramu.
            if (!d.cards.has(item.id)) addEvent("review", { item: item.id, grade: r.correct ? GRADE.good : GRADE.again, source: "lesson" });
          };
          return (
            <div key={bl.id} className="inline-item">
              <ItemView item={item} onResult={onResult} seed="lesson" />
            </div>
          );
        }
        const t = b.tasks[bl.id];
        if (!t) return null;
        return (
          <a key={bl.id} href={`#/zadanie/${t.id}`} className="taskref">
            <St done={d.tasksDone.has(t.id)} />
            <span style={{ flex: 1 }}>
              <b>{t.title}</b>
              <br />
              <span className="muted small">zadanie z kodem · na komputerze</span>
            </span>
            <span className={"tag " + t.difficulty}>{t.difficulty}</span>
          </a>
        );
      })}
    </>
  );
}

export function LessonPage({ id, step }: { id: string; step: number }) {
  const b = useBundle();
  const d = useDerived();
  const l = b.lessons[id];
  if (!l) return <p>Nie ma takiej lekcji.</p>;
  const total = l.steps.length + 2; // wstęp + kroki + koniec
  const last = total - 1;
  const s = Math.min(Math.max(step, 0), last);
  const nav = (n: number) => go(`lekcja/${id}/${n}`);
  const done = d.lessonsDone.has(id);
  const nItems = Object.values(b.items).filter((it) => it.lesson === id && it.mobile).length;
  return (
    <>
      <header className="top">
        <a href={`#/modul/${l.module}`} className="back">
          <Icon name="left" />
        </a>
        <h1 className="small-h">{l.title}</h1>
      </header>
      <div className="stepbar">
        {Array.from({ length: total }, (_, i) => (
          <button key={i} className={i === s ? "on" : i < s ? "past" : ""} onClick={() => nav(i)} aria-label={`krok ${i + 1}`} />
        ))}
      </div>
      <article className="lesson">
        {s === 0 && (
          <>
            <h2>{l.title}</h2>
            <p className="meta">
              {b.modules[l.module].title} · ok. {l.estimated_minutes} min
            </p>
            <div className="objectives">
              <h3>Po tej lekcji</h3>
              <ul>
                {l.objectives.map((o) => (
                  <li key={o}>
                    <Md text={o} inline />
                  </li>
                ))}
              </ul>
            </div>
            <Blocks blocks={l.intro} />
          </>
        )}
        {s > 0 && s < last && (
          <>
            <h2>{l.steps[s - 1].title}</h2>
            <Blocks blocks={l.steps[s - 1].blocks} />
          </>
        )}
        {s === last && (
          <>
            <h2>Koniec lekcji</h2>
            {done ? (
              <p>Lekcja jest już zaliczona. Pytania z niej są w powtórkach.</p>
            ) : (
              <p>
                Po zaliczeniu {nItems} {nItems === 1 ? "pytanie trafi" : "pytań trafi"} do powtórek (FSRS): wrócą w dniu,
                w którym zaczniesz je zapominać.
              </p>
            )}
            {l.tasks.length > 0 && (
              <p>
                Zadania z kodem z tej lekcji ({l.tasks.length}) zrób na komputerze: zakładka <a href="#/praktyka">Praktyka</a>.
              </p>
            )}
            {l.sources && l.sources.length > 0 && (
              <>
                <h3>Źródła i dalsza lektura</h3>
                <ul>
                  {l.sources.map((r) => (
                    <li key={r.url}>
                      <a href={r.url} target="_blank" rel="noreferrer">
                        {r.title}
                      </a>
                      {r.note ? <span className="muted small"> · {r.note}</span> : null}
                    </li>
                  ))}
                </ul>
              </>
            )}
            {!done && (
              <button
                className="primary"
                onClick={() => {
                  addEvent("lesson_done", { lesson: id });
                  go(`modul/${l.module}`);
                }}
              >
                <Icon name="check" size={17} /> Zalicz lekcję
              </button>
            )}
          </>
        )}
      </article>
      <div className="stepnav">
        <button disabled={s === 0} onClick={() => nav(s - 1)}>
          <Icon name="left" size={16} /> Wstecz
        </button>
        <span className="muted small num">
          {s + 1}/{total}
        </span>
        <button className="primary" disabled={s === last} onClick={() => nav(s + 1)}>
          Dalej <Icon name="right" size={16} />
        </button>
      </div>
    </>
  );
}
