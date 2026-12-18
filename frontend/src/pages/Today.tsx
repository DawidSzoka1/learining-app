import { useMemo } from "react";
import { useDerived } from "../lib/ctx";
import { dueCards, nextLessons, streak, tasksDue } from "../lib/derive";
import { addEvent, getEvents, localDay, useBundle, useVersion } from "../lib/store";
import { addDaysLocal, dayStats, daysBetween, level, MONTHS_GEN, WD, weekStart } from "../lib/activity";
import { Md } from "../lib/md";
import { Icon, TrackSq } from "../components/Icon";
import { SaveStatus } from "../components/SaveStatus";

const DAYS = ["niedziela", "poniedziałek", "wtorek", "środa", "czwartek", "piątek", "sobota"];

export function currentMonthId(): string {
  return localDay().slice(0, 7);
}

export function Today() {
  const b = useBundle();
  const d = useDerived();
  const v = useVersion();
  const today = localDay();
  const due = dueCards(d).length;
  const tDue = tasksDue(d, b);
  const next = nextLessons(d, b, b.tracks.map((t) => t.id)).slice(0, 3);
  const month = b.plan.months?.find((m) => m.id === currentMonthId()) ?? b.plan.months?.[0];
  const now = new Date();
  const dayName = DAYS[now.getDay()];
  const rhythm = b.plan.rhythm?.find((r) => r.day.toLowerCase().startsWith(dayName.slice(0, 3)));
  const st = streak(d);
  const stats = useMemo(() => dayStats(getEvents()), [v]);
  const firstRun = d.lessonsDone.size === 0 && d.cards.size === 0;
  const ws = weekStart(today);
  const week = Array.from({ length: 7 }, (_, i) => addDaysLocal(ws, i));
  const weekItems = month?.weeks?.find((w) => w.start === ws);
  const left = daysBetween(today, b.plan.end ?? "2028-06-30");
  const nextMs = b.plan.milestones?.find((m) => m.date >= today);
  const first = next[0] ? b.lessons[next[0]] : undefined;

  return (
    <>
      <header className="top">
        <div style={{ flex: 1 }}>
          <div className="eyebrow">
            {dayName}, {now.getDate()} {MONTHS_GEN[now.getMonth()]}
          </div>
          <h1>Dziś</h1>
        </div>
        <a href="#/postep" className="streakchip" title="dni nauki z rzędu">
          <Icon name="flame" size={15} /> {st} {plural(st, "dzień", "dni", "dni")}
        </a>
        <a href="#/wiecej" className="iconbtn only-mobile" aria-label="Więcej">
          <Icon name="menu" />
        </a>
      </header>

      <div className="cols">
        <div>
          {firstRun ? (
            <section className="nextup">
              <div className="eyebrow">Zacznij tutaj</div>
              <h2>Jak się uczyć z tej aplikacji</h2>
              <p>Krótka lekcja o metodzie (20 min). Pytania z każdej lekcji same trafiają potem do powtórek.</p>
              <a className="btn" href="#/nauka/start">
                Otwórz lekcję <Icon name="right" size={16} />
              </a>
            </section>
          ) : due > 0 ? (
            <section className="nextup">
              <div className="eyebrow">Najpierw to</div>
              <h2>
                {due} {plural(due, "powtórka czeka", "powtórki czekają", "powtórek czeka")}
              </h2>
              <p>Około {Math.max(2, Math.round(due * 0.4))} minut. To najskuteczniejsza część nauki, więc zrób ją przed nową lekcją.</p>
              <a className="btn" href="#/powtorki">
                Zacznij powtórki <Icon name="right" size={16} />
              </a>
            </section>
          ) : first ? (
            <section className="nextup calm">
              <div className="eyebrow">Powtórki zrobione · następna lekcja</div>
              <h2>{first.title}</h2>
              <p>
                {b.modules[first.module].title} · ok. {first.estimated_minutes} min
              </p>
              <a className="btn" href={`#/lekcja/${first.id}`}>
                Otwórz lekcję <Icon name="right" size={16} />
              </a>
            </section>
          ) : null}

          <h2 className="sec">Na dziś</h2>
          <div className="rows">
            {next.map((lid) => {
              const l = b.lessons[lid];
              const m = b.modules[l.module];
              return (
                <a key={lid} href={`#/lekcja/${lid}`} className="rowi">
                  <TrackSq id={m.track} />
                  <span className="rowi-t">
                    <b>{l.title}</b>
                    <small>
                      Lekcja · {m.title} · {l.estimated_minutes} min
                    </small>
                  </span>
                  <Icon name="right" size={18} className="chev" />
                </a>
              );
            })}
            {tDue.slice(0, 3).map((t) => (
              <a key={t.id} href={`#/zadanie/${t.id}`} className="rowi">
                <span className="sq">
                  <Icon name="terminal" size={19} />
                </span>
                <span className="rowi-t">
                  <b>{b.tasks[t.id]?.title ?? t.id}</b>
                  <small>Zadanie na komputerze · {t.why}</small>
                </span>
                <Icon name="right" size={18} className="chev" />
              </a>
            ))}
            {rhythm && (
              <div className="rowi">
                <span className="sq n">{WD[(now.getDay() + 6) % 7]}</span>
                <span className="rowi-t">
                  <small>
                    <Md text={rhythm.what} inline />
                  </small>
                </span>
              </div>
            )}
          </div>

          {weekItems && (
            <>
              <h2 className="sec">Plan na ten tydzień{weekItems.label ? ` · ${weekItems.label}` : ""}</h2>
              <section className="card" style={{ marginTop: 0 }}>
                <Checks items={weekItems.items} prefix={`week:${weekItems.start}`} />
              </section>
            </>
          )}
        </div>

        <div>
          <section className="card">
            <div className="week7">
              {week.map((day, i) => (
                <a key={day} href={`#/kalendarz/${day}`} className={(day === today ? "today" : "") + (day > today ? " future" : "")}>
                  {WD[i]}
                  <b>{Number(day.slice(8))}</b>
                  <i className={"lv" + level(stats.get(day))} />
                </a>
              ))}
            </div>
            <div className="kpis">
              <div>
                <b>{d.reviewsToday}</b>
                <small>powtórek dziś</small>
              </div>
              <div>
                <b>{st}</b>
                <small>dni z rzędu</small>
              </div>
              <div>
                <b>{left}</b>
                <small>dni do czerwca 2028</small>
              </div>
            </div>
          </section>

          {month && (
            <section className="card">
              <h2>{month.title}</h2>
              <p className="muted small">{month.focus}</p>
              <Checks items={month.goals} prefix={`plan:${month.id}`} bar />
              <a href="#/plan" className="more">
                Cały plan <Icon name="right" size={15} />
              </a>
            </section>
          )}

          {nextMs && (
            <section className="card milestone">
              <div className="ms-days">
                <b>{daysBetween(today, nextMs.date)}</b>
                <small>dni</small>
              </div>
              <div>
                <div className="small muted">Kamień milowy · {new Date(nextMs.date).toLocaleDateString("pl-PL")}</div>
                <Md text={nextMs.text} inline />
              </div>
            </section>
          )}

          <div className="saveline only-mobile">
            <SaveStatus compact />
          </div>
        </div>
      </div>
    </>
  );
}

export function Checks({ items, prefix, bar }: { items: { id: string; text: string }[]; prefix: string; bar?: boolean }) {
  const d = useDerived();
  const done = items.filter((g) => d.checks.get(`${prefix}:${g.id}`)).length;
  return (
    <>
      {bar && (
        <div className="pbar">
          <div className="bar">
            <div style={{ width: `${(100 * done) / Math.max(1, items.length)}%` }} />
          </div>
          <span>
            {done}/{items.length}
          </span>
        </div>
      )}
      <ul className="checks">
        {items.map((g) => {
          const key = `${prefix}:${g.id}`;
          const on = d.checks.get(key) ?? false;
          return (
            <li key={g.id} className={on ? "on" : ""}>
              <label>
                <input type="checkbox" checked={on} onChange={() => addEvent("check", { key, done: !on })} />
                <Md text={g.text} inline />
              </label>
            </li>
          );
        })}
      </ul>
    </>
  );
}

export function plural(n: number, one: string, few: string, many: string): string {
  if (n === 1) return one;
  const t = n % 10;
  const h = n % 100;
  return t >= 2 && t <= 4 && (h < 12 || h > 14) ? few : many;
}
