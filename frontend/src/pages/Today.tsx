import { useDerived } from "../lib/ctx";
import { dueCards, nextLessons, streak, tasksDue } from "../lib/derive";
import { addEvent, localDay, useBundle } from "../lib/store";
import { Md } from "../lib/md";

const DAYS = ["niedziela", "poniedziałek", "wtorek", "środa", "czwartek", "piątek", "sobota"];

export function currentMonthId(): string {
  return localDay().slice(0, 7);
}

export function Today() {
  const b = useBundle();
  const d = useDerived();
  const due = dueCards(d).length;
  const tDue = tasksDue(d, b);
  const next = nextLessons(d, b, b.tracks.map((t) => t.id)).slice(0, 3);
  const month = b.plan.months?.find((m) => m.id === currentMonthId()) ?? b.plan.months?.[0];
  const dayName = DAYS[new Date().getDay()];
  const rhythm = b.plan.rhythm?.find((r) => r.day.toLowerCase().includes(dayName.slice(0, 3)));
  const st = streak(d);
  const firstRun = d.lessonsDone.size === 0 && d.cards.size === 0;
  return (
    <>
      <header className="top">
        <div>
          <h1>Dziś</h1>
          <div className="muted">
            {dayName}, {new Date().toLocaleDateString("pl-PL")}
          </div>
        </div>
        <div className="streak" title="dni z rzędu">
          🔥 {st}
        </div>
      </header>

      {firstRun && (
        <section className="card accent">
          <h2>Zacznij tutaj</h2>
          <p>
            Najpierw przeczytaj krótki poradnik o tym, jak się uczyć z tej aplikacji (10 min). Potem przejdź pierwszą
            lekcję: pytania z niej same trafią do powtórek.
          </p>
          <a className="btn primary" href="#/nauka/start">
            Jak się uczyć →
          </a>
        </section>
      )}

      <section className="card">
        <h2>🔁 Powtórki</h2>
        {due > 0 ? (
          <>
            <p>
              <b>{due}</b> {due === 1 ? "pytanie czeka" : "pytań czeka"} na powtórkę. Zrób je najpierw: to 5–15 minut i
              najskuteczniejsza część nauki.
            </p>
            <a className="btn primary" href="#/powtorki">
              Zacznij powtórkę
            </a>
          </>
        ) : (
          <p className="muted">
            Na dziś wszystko powtórzone{d.reviewsToday ? ` (${d.reviewsToday} dziś)` : ""}. Nowe pytania pojawią się po
            kolejnej lekcji.
          </p>
        )}
      </section>

      {rhythm && (
        <section className="card">
          <h2>📅 Dziś w planie tygodnia</h2>
          <Md text={rhythm.what} />
        </section>
      )}

      <section className="card">
        <h2>📚 Kolejne lekcje</h2>
        {next.length === 0 && <p className="muted">Wszystkie dostępne lekcje ukończone.</p>}
        <ul className="links">
          {next.map((lid) => {
            const l = b.lessons[lid];
            const m = b.modules[l.module];
            return (
              <li key={lid}>
                <a href={`#/lekcja/${lid}`}>
                  <b>{l.title}</b>
                  <span className="muted">
                    {" "}
                    · {m.title} · ok. {l.estimated_minutes} min
                  </span>
                </a>
              </li>
            );
          })}
        </ul>
      </section>

      <section className="card">
        <h2>💻 Na komputerze</h2>
        {tDue.length > 0 ? (
          <>
            <p>Zadania do ponownego rozwiązania (bez zaglądania do poprzedniego kodu):</p>
            <ul className="links">
              {tDue.slice(0, 5).map((t) => (
                <li key={t.id}>
                  <a href={`#/zadanie/${t.id}`}>{b.tasks[t.id]?.title ?? t.id}</a> <span className="muted">· {t.why}</span>
                </li>
              ))}
            </ul>
          </>
        ) : (
          <p className="muted">Brak zadań do powtórki. Nowe zadania są w lekcjach i w zakładce Praktyka.</p>
        )}
      </section>

      {month && (
        <section className="card">
          <h2>🎯 {month.title}</h2>
          <p className="muted">{month.focus}</p>
          <ul className="checks">
            {month.goals.map((g) => {
              const key = `plan:${month.id}:${g.id}`;
              const on = d.checks.get(key) ?? false;
              return (
                <li key={g.id}>
                  <label>
                    <input type="checkbox" checked={on} onChange={() => addEvent("check", { key, done: !on })} />
                    <Md text={g.text} inline />
                  </label>
                </li>
              );
            })}
          </ul>
          <a href="#/plan">Cały plan do czerwca 2028 →</a>
        </section>
      )}
    </>
  );
}
