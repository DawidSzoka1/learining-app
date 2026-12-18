import { useDerived } from "../lib/ctx";
import { dueCards, nextLessons, streak, tasksDue } from "../lib/derive";
import { addEvent, getEvents, localDay, useBundle } from "../lib/store";
import { addDaysLocal, dayStats, daysBetween, level, MONTHS_GEN, WD, weekStart } from "../lib/activity";
import { Md } from "../lib/md";
import { Icon, Ring, trackColor } from "../components/Icon";
import { SaveStatus } from "../components/SaveStatus";

const DAYS = ["niedziela", "poniedziałek", "wtorek", "środa", "czwartek", "piątek", "sobota"];

export function currentMonthId(): string {
  return localDay().slice(0, 7);
}

export function Today() {
  const b = useBundle();
  const d = useDerived();
  const today = localDay();
  const due = dueCards(d).length;
  const tDue = tasksDue(d, b);
  const next = nextLessons(d, b, b.tracks.map((t) => t.id)).slice(0, 3);
  const month = b.plan.months?.find((m) => m.id === currentMonthId()) ?? b.plan.months?.[0];
  const now = new Date();
  const dayName = DAYS[now.getDay()];
  const rhythm = b.plan.rhythm?.find((r) => r.day.toLowerCase().startsWith(dayName.slice(0, 3)));
  const st = streak(d);
  const stats = dayStats(getEvents());
  const ts = stats.get(today);
  const firstRun = d.lessonsDone.size === 0 && d.cards.size === 0;

  // cel dnia: powtórki (wszystkie zaległe) + 1 lekcja albo zadanie
  const reviewedToday = d.reviewsToday;
  const goalTotal = reviewedToday + due + 1;
  const goalDone = reviewedToday + ((ts?.lessons.length ?? 0) + (ts?.tasks.length ?? 0) > 0 ? 1 : 0);

  const ws = weekStart(today);
  const week = Array.from({ length: 7 }, (_, i) => addDaysLocal(ws, i));
  const weekItems = month?.weeks?.filter((w) => w.start <= today).slice(-1)[0];
  const end = b.plan.end ?? "2028-06-30";
  const left = daysBetween(today, end);
  const nextMs = b.plan.milestones?.find((m) => m.date >= today);

  return (
    <>
      <header className="hero">
        <div className="hero-top">
          <div>
            <div className="hero-date">
              {dayName}, {now.getDate()} {MONTHS_GEN[now.getMonth()]}
            </div>
            <h1>{greeting(now)}</h1>
          </div>
          <a href="#/wiecej" className="iconbtn light" aria-label="Więcej">
            <Icon name="menu" />
          </a>
        </div>
        <div className="hero-body">
          <Ring value={goalDone} total={goalTotal} size={92} stroke={9} color="#fff">
            <div className="ring-num">{Math.round((100 * goalDone) / goalTotal)}%</div>
            <div className="ring-lbl">cel dnia</div>
          </Ring>
          <div className="hero-stats">
            <div>
              <Icon name="flame" size={18} /> <b>{st}</b> {st === 1 ? "dzień" : "dni"} z rzędu
            </div>
            <div>
              <Icon name="repeat" size={18} /> <b>{reviewedToday}</b> powtórek dziś
            </div>
            <div>
              <Icon name="flag" size={18} /> <b>{left}</b> dni do czerwca 2028
            </div>
          </div>
        </div>
        <div className="weekstrip">
          {week.map((day, i) => (
            <a key={day} href={`#/kalendarz/${day}`} className={"wd" + (day === today ? " today" : "") + (day > today ? " future" : "")}>
              <span>{WD[i]}</span>
              <i className={"lv" + level(stats.get(day))}>{Number(day.slice(8))}</i>
            </a>
          ))}
        </div>
      </header>

      <SaveStatusRow />

      {firstRun && (
        <section className="card accent">
          <h2>Zacznij tutaj</h2>
          <p>
            Najpierw krótka lekcja o tym, jak się uczyć z tej aplikacji (20 min). Pytania z każdej lekcji same trafiają do
            powtórek.
          </p>
          <a className="btn primary" href="#/nauka/start">
            Jak się uczyć <Icon name="right" size={16} />
          </a>
        </section>
      )}

      <h2 className="sec">Na dziś</h2>
      <div className="todo">
        <a href="#/powtorki" className={"todo-i" + (due === 0 ? " done" : "")}>
          <span className="todo-ic" style={{ background: "#6366f1" }}>
            <Icon name={due === 0 ? "check" : "repeat"} />
          </span>
          <span className="todo-t">
            <b>Powtórki</b>
            <small>{due > 0 ? `${due} ${plural(due, "pytanie", "pytania", "pytań")} · ok. ${Math.max(2, Math.round(due * 0.4))} min` : "wszystko powtórzone"}</small>
          </span>
          {due > 0 && <span className="pill">{due}</span>}
        </a>
        {next.slice(0, 1).map((lid) => {
          const l = b.lessons[lid];
          const m = b.modules[l.module];
          return (
            <a key={lid} href={`#/lekcja/${lid}`} className="todo-i">
              <span className="todo-ic" style={{ background: trackColor(m.track) }}>
                <Icon name="book" />
              </span>
              <span className="todo-t">
                <b>{l.title}</b>
                <small>
                  {m.title} · ok. {l.estimated_minutes} min
                </small>
              </span>
              <Icon name="right" size={18} className="chev" />
            </a>
          );
        })}
        {tDue.slice(0, 2).map((t) => (
          <a key={t.id} href={`#/zadanie/${t.id}`} className="todo-i">
            <span className="todo-ic" style={{ background: "#0ea5e9" }}>
              <Icon name="code" />
            </span>
            <span className="todo-t">
              <b>{b.tasks[t.id]?.title ?? t.id}</b>
              <small>na komputerze · {t.why}</small>
            </span>
            <Icon name="right" size={18} className="chev" />
          </a>
        ))}
        {rhythm && (
          <div className="todo-i static">
            <span className="todo-ic" style={{ background: "#f59e0b" }}>
              <Icon name="calendar" />
            </span>
            <span className="todo-t">
              <b>Rytm: {rhythm.day.toLowerCase()}</b>
              <small>
                <Md text={rhythm.what} inline />
              </small>
            </span>
          </div>
        )}
      </div>

      {next.length > 1 && (
        <>
          <h2 className="sec">Następne lekcje</h2>
          <div className="hscroll">
            {next.slice(1).map((lid) => {
              const l = b.lessons[lid];
              const m = b.modules[l.module];
              return (
                <a key={lid} href={`#/lekcja/${lid}`} className="minicard" style={{ borderTopColor: trackColor(m.track) }}>
                  <small>{b.tracks.find((t) => t.id === m.track)?.title}</small>
                  <b>{l.title}</b>
                  <small className="muted">ok. {l.estimated_minutes} min</small>
                </a>
              );
            })}
          </div>
        </>
      )}

      {weekItems && (
        <section className="card">
          <h2>
            <Icon name="target" /> Ten tydzień{weekItems.label ? ` · ${weekItems.label}` : ""}
          </h2>
          <ul className="checks">
            {weekItems.items.map((g) => {
              const key = `week:${weekItems.start}:${g.id}`;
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
        </section>
      )}

      {month && (
        <section className="card">
          <div className="row between nomargin">
            <h2>
              <Icon name="flag" /> {month.title}
            </h2>
          </div>
          <p className="muted small">{month.focus}</p>
          <MonthGoals monthId={month.id} goals={month.goals} />
          <a href="#/plan" className="more">
            Cały plan do czerwca 2028 <Icon name="right" size={16} />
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
            <div className="small muted">Najbliższy kamień milowy · {new Date(nextMs.date).toLocaleDateString("pl-PL")}</div>
            <Md text={nextMs.text} inline />
          </div>
        </section>
      )}
    </>
  );
}

function MonthGoals({ monthId, goals }: { monthId: string; goals: { id: string; text: string }[] }) {
  const d = useDerived();
  const done = goals.filter((g) => d.checks.get(`plan:${monthId}:${g.id}`)).length;
  return (
    <>
      <div className="bar">
        <div style={{ width: `${(100 * done) / Math.max(1, goals.length)}%` }} />
      </div>
      <div className="small muted">
        {done}/{goals.length} celów miesiąca
      </div>
      <ul className="checks">
        {goals.map((g) => {
          const key = `plan:${monthId}:${g.id}`;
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

function SaveStatusRow() {
  return (
    <div className="saveline">
      <SaveStatus compact />
    </div>
  );
}

function greeting(d: Date): string {
  const h = d.getHours();
  return h < 5 ? "Dobrej nocy" : h < 12 ? "Dzień dobry" : h < 18 ? "Cześć" : "Dobry wieczór";
}

export function plural(n: number, one: string, few: string, many: string): string {
  if (n === 1) return one;
  const t = n % 10;
  const h = n % 100;
  return t >= 2 && t <= 4 && (h < 12 || h > 14) ? few : many;
}
