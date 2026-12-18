// Kalendarz: siatka miesiąca z aktywnością, powtórkami i planem + szczegóły wybranego dnia.
import { useEffect, useMemo, useRef, useState } from "react";
import { Icon } from "../components/Icon";
import {
  MONTHS,
  MONTHS_GEN,
  WD,
  WD_FULL,
  addDaysLocal,
  dayStats,
  daysBetween,
  forecast,
  level,
  weekStart,
} from "../lib/activity";
import { useDerived } from "../lib/ctx";
import { tasksDue } from "../lib/derive";
import { Md } from "../lib/md";
import { addEvent, getEvents, localDay, useBundle, useVersion } from "../lib/store";
import type { Plan, PlanMonth, PlanWeek } from "../lib/types";
import "./calendar.css";

const DAY_RE = /^\d{4}-\d{2}-\d{2}$/;
const FAR_FUTURE = new Date(8640000000000000);

function validDay(s?: string): s is string {
  if (!s || !DAY_RE.test(s)) return false;
  const [y, m, d] = s.split("-").map(Number);
  const x = new Date(y, m - 1, d);
  return x.getFullYear() === y && x.getMonth() === m - 1 && x.getDate() === d;
}

/** Przesuwa identyfikator miesiąca YYYY-MM o n miesięcy. */
function shiftMonth(ym: string, n: number): string {
  const [y, m] = ym.split("-").map(Number);
  const x = new Date(y, m - 1 + n, 1);
  return `${x.getFullYear()}-${String(x.getMonth() + 1).padStart(2, "0")}`;
}

function weekdayIdx(day: string): number {
  const [y, m, d] = day.split("-").map(Number);
  return (new Date(y, m - 1, d).getDay() + 6) % 7;
}

function plural(n: number, one: string, few: string, many: string): string {
  if (n === 1) return one;
  const r10 = n % 10;
  const r100 = n % 100;
  return r10 >= 2 && r10 <= 4 && (r100 < 12 || r100 > 14) ? few : many;
}

function longDate(day: string): string {
  const [y, m, d] = day.split("-").map(Number);
  return `${WD_FULL[weekdayIdx(day)]}, ${d} ${MONTHS_GEN[m - 1]} ${y}`;
}

function relative(day: string, today: string): string {
  const n = daysBetween(today, day);
  if (n === 0) return "dziś";
  if (n === 1) return "jutro";
  if (n === -1) return "wczoraj";
  if (n > 0) return `za ${n} dni`;
  return `${-n} dni temu`;
}

// ---- eksport do kalendarza w telefonie (iCalendar, RFC 5545)

function icsEscape(s: string): string {
  return s.replace(/\\/g, "\\\\").replace(/;/g, "\\;").replace(/,/g, "\\,").replace(/\r?\n/g, "\\n");
}

/** Usuwa znaczniki markdownu, których kalendarz w telefonie i tak nie wyświetli. */
function plainText(md: string): string {
  return md
    .replace(/\[([^\]]+)\]\([^)]+\)/g, "$1")
    .replace(/\*\*|__|`/g, "")
    .replace(/\s+/g, " ")
    .trim();
}

/** Łamie wiersz tak, żeby żaden nie przekraczał 75 oktetów (UTF-8), bez rozcinania znaków. */
function icsFold(line: string): string {
  const enc = new TextEncoder();
  const out: string[] = [];
  let cur = "";
  let bytes = 0;
  let limit = 75;
  for (const ch of line) {
    const n = enc.encode(ch).length;
    if (bytes + n > limit) {
      out.push(cur);
      cur = "";
      bytes = 0;
      limit = 74; // kolejne wiersze zaczynają się od spacji
    }
    cur += ch;
    bytes += n;
  }
  out.push(cur);
  return out.join("\r\n ");
}

function buildIcs(plan: Plan): string {
  const stamp = new Date().toISOString().replace(/[-:]/g, "").replace(/\.\d+Z$/, "Z");
  const compact = (day: string) => day.replace(/-/g, "");
  const safeId = (s: string) => s.replace(/[^A-Za-z0-9-]/g, "-");
  const lines: string[] = [
    "BEGIN:VCALENDAR",
    "VERSION:2.0",
    "PRODID:-//Plan nauki//Kalendarz//PL",
    "CALSCALE:GREGORIAN",
    "METHOD:PUBLISH",
    `X-WR-CALNAME:${icsEscape(plan.title ?? "Plan nauki")}`,
  ];
  const event = (uid: string, day: string, summary: string, description?: string) => {
    lines.push(
      "BEGIN:VEVENT",
      `UID:${uid}@plan-nauki`,
      `DTSTAMP:${stamp}`,
      `DTSTART;VALUE=DATE:${compact(day)}`,
      `DTEND;VALUE=DATE:${compact(addDaysLocal(day, 1))}`,
      `SUMMARY:${icsEscape(summary)}`,
    );
    if (description) lines.push(`DESCRIPTION:${icsEscape(description)}`);
    lines.push("TRANSP:TRANSPARENT", "END:VEVENT");
  };
  for (const m of plan.milestones ?? []) {
    if (!validDay(m.date)) continue;
    const text = plainText(m.text);
    event(`kamien-${m.date}`, m.date, `Kamień milowy: ${text}`, text);
  }
  for (const mo of plan.months ?? []) {
    for (const w of mo.weeks ?? []) {
      if (!validDay(w.start)) continue;
      for (const it of w.items) {
        const text = plainText(it.text);
        const desc = `Plan na tydzień od ${w.start}${w.label ? ` (${w.label})` : ""}. ${plainText(mo.title)}`;
        event(`tydzien-${w.start}-${safeId(it.id)}`, w.start, text, desc);
      }
    }
  }
  lines.push("END:VCALENDAR");
  return lines.map(icsFold).join("\r\n") + "\r\n";
}

function downloadIcs(plan: Plan): void {
  const blob = new Blob([buildIcs(plan)], { type: "text/calendar;charset=utf-8" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = "plan-nauki.ics";
  document.body.appendChild(a);
  a.click();
  a.remove();
  setTimeout(() => URL.revokeObjectURL(url), 10000);
}

// ---- strona

function CheckRow({ k, text }: { k: string; text: string }) {
  const d = useDerived();
  const on = d.checks.get(k) ?? false;
  return (
    <li>
      <label className={"cal-check" + (on ? " cal-on" : "")}>
        <input type="checkbox" checked={on} onChange={() => addEvent("check", { key: k, done: !on })} />
        <span>
          <Md text={text} inline />
        </span>
      </label>
    </li>
  );
}

export function CalendarPage({ day }: { day?: string }) {
  const b = useBundle();
  const d = useDerived();
  const v = useVersion();
  const plan = b.plan;
  const today = localDay();

  const propDay = validDay(day) ? day : undefined;
  const [selected, setSelected] = useState<string>(propDay ?? today);
  const [view, setView] = useState<string>((propDay ?? today).slice(0, 7));
  useEffect(() => {
    // wejście z linku z innej strony (#/kalendarz/<dzień>)
    if (propDay) {
      setSelected(propDay);
      setView(propDay.slice(0, 7));
    }
  }, [propDay]);

  // eslint-disable-next-line react-hooks/exhaustive-deps
  const stats = useMemo(() => dayStats(getEvents()), [v]);
  const due = useMemo(() => forecast(d, 400), [d]);

  const taskDue = useMemo(() => {
    // zadania z kodem do powtórki, pogrupowane według dnia (zaległe liczone na dziś)
    const m = new Map<string, { id: string; why: string }[]>();
    for (const t of tasksDue(d, b, FAR_FUTURE)) {
      const k = localDay(t.due) < today ? today : localDay(t.due);
      const list = m.get(k) ?? [];
      list.push({ id: t.id, why: t.why });
      m.set(k, list);
    }
    return m;
  }, [d, b, today]);

  const planIdx = useMemo(() => {
    const months = new Map<string, PlanMonth>();
    const weeks = new Map<string, PlanWeek>();
    const milestones = new Map<string, string[]>();
    for (const m of plan.months ?? []) {
      months.set(m.id, m);
      for (const w of m.weeks ?? []) weeks.set(w.start, w);
    }
    for (const ms of plan.milestones ?? []) milestones.set(ms.date, [...(milestones.get(ms.date) ?? []), ms.text]);
    return { months, weeks, milestones };
  }, [plan]);

  const [minMonth, maxMonth] = useMemo(() => {
    const cur = today.slice(0, 7);
    let min = cur < "2026-12" ? cur : "2026-12";
    let max = cur > "2028-06" ? cur : "2028-06";
    const consider = (ym?: string) => {
      if (!ym || !/^\d{4}-\d{2}$/.test(ym)) return;
      if (ym < min) min = ym;
      if (ym > max) max = ym;
    };
    for (const id of planIdx.months.keys()) consider(id);
    for (const ms of planIdx.milestones.keys()) consider(ms.slice(0, 7));
    consider(plan.end?.slice(0, 7));
    for (const k of stats.keys()) if (k.slice(0, 7) < min) min = k.slice(0, 7);
    return [min, max];
  }, [today, planIdx, plan.end, stats]);

  const cells = useMemo(() => {
    const [y, m] = view.split("-").map(Number);
    const first = `${view}-01`;
    const last = localDay(new Date(y, m, 0));
    const start = weekStart(first);
    const n = Math.ceil((daysBetween(start, last) + 1) / 7) * 7;
    return Array.from({ length: n }, (_, i) => addDaysLocal(start, i));
  }, [view]);

  const select = (x: string) => {
    setSelected(x);
    if (x.slice(0, 7) !== view) setView(x.slice(0, 7));
    // replaceState: adres do odświeżenia i udostępnienia, bez przewijania strony na górę
    history.replaceState(null, "", `#/kalendarz/${x}`);
  };
  const canPrev = view > minMonth;
  const canNext = view < maxMonth;
  const move = (n: number) => {
    const next = shiftMonth(view, n);
    if (next < minMonth || next > maxMonth) return;
    setView(next);
  };

  const touch = useRef<{ x: number; y: number } | null>(null);
  const onTouchStart = (e: React.TouchEvent) => {
    const t = e.touches[0];
    touch.current = { x: t.clientX, y: t.clientY };
  };
  const onTouchEnd = (e: React.TouchEvent) => {
    const s = touch.current;
    touch.current = null;
    if (!s) return;
    const t = e.changedTouches[0];
    const dx = t.clientX - s.x;
    const dy = t.clientY - s.y;
    if (Math.abs(dx) > 60 && Math.abs(dx) > 2 * Math.abs(dy)) move(dx < 0 ? 1 : -1);
  };

  const [vy, vm] = view.split("-").map(Number);
  const month = planIdx.months.get(view);

  // ---- szczegóły wybranego dnia
  const st = stats.get(selected);
  const isPast = selected < today;
  const isToday = selected === today;
  const wStart = weekStart(selected);
  const week = planIdx.weeks.get(wStart);
  const msTexts = planIdx.milestones.get(selected) ?? [];
  const wdName = WD_FULL[weekdayIdx(selected)];
  const rhythm = (plan.rhythm ?? []).find((r) => r.day.trim().toLowerCase().startsWith(wdName.slice(0, 3)));
  const reviewsDue = due.get(selected) ?? 0;
  const tasksThatDay = taskDue.get(selected) ?? [];
  const lessonIds = st ? [...new Set(st.lessons)] : [];
  const taskIds = st ? [...new Set(st.tasks)] : [];
  const didAnything = !!st && (st.reviews > 0 || lessonIds.length > 0 || taskIds.length > 0 || st.checks > 0 || st.external > 0);
  const weekDone = week ? week.items.filter((g) => d.checks.get(`week:${week.start}:${g.id}`)).length : 0;
  const goalsDone = month ? month.goals.filter((g) => d.checks.get(`plan:${month.id}:${g.id}`)).length : 0;
  const taskTitle = (id: string) => b.tasks[id]?.title ?? b.projects[id]?.title ?? id;
  const taskHref = (id: string) => (b.tasks[id] ? `#/zadanie/${id}` : b.projects[id] ? `#/projekt/${id}` : "#/praktyka");

  return (
    <>
      <header className="top">
        <a href="#/" className="back" aria-label="Wróć">
          ←
        </a>
        <h1>Kalendarz</h1>
        {(view !== today.slice(0, 7) || !isToday) && (
          <button type="button" className="btn cal-today-btn" onClick={() => select(today)}>
            Dziś
          </button>
        )}
      </header>

      <section className="card cal-card">
        <div className="cal-head">
          <button type="button" className="cal-nav" onClick={() => move(-1)} disabled={!canPrev} aria-label="Poprzedni miesiąc">
            <Icon name="left" />
          </button>
          <div className="cal-title" aria-live="polite">
            <b>
              {MONTHS[vm - 1]} {vy}
            </b>
            {month?.light && <span className="cal-chip">sesja / tryb lekki</span>}
          </div>
          <button type="button" className="cal-nav" onClick={() => move(1)} disabled={!canNext} aria-label="Następny miesiąc">
            <Icon name="right" />
          </button>
        </div>

        <div className="cal-grid cal-wd" aria-hidden>
          {WD.map((w) => (
            <div key={w}>{w}</div>
          ))}
        </div>
        <div className="cal-grid" onTouchStart={onTouchStart} onTouchEnd={onTouchEnd}>
          {cells.map((x) => {
            const s = stats.get(x);
            const lv = level(s);
            const done = !!s && (s.lessons.length > 0 || s.tasks.length > 0);
            const rev = x >= today ? due.get(x) ?? 0 : 0;
            const flag = planIdx.milestones.has(x);
            const wk = planIdx.weeks.has(x);
            const cls =
              `cal-day cal-l${lv}` +
              (x.slice(0, 7) !== view ? " cal-out" : "") +
              (x === today ? " cal-today" : "") +
              (x === selected ? " cal-sel" : "") +
              (wk ? " cal-wk" : "");
            const label =
              longDate(x) +
              (x === today ? ", dziś" : "") +
              (done ? ", coś zrobione" : "") +
              (rev ? `, ${rev} ${plural(rev, "powtórka", "powtórki", "powtórek")}` : "") +
              (flag ? ", kamień milowy" : "") +
              (wk ? ", początek zaplanowanego tygodnia" : "");
            return (
              <button type="button" key={x} className={cls} onClick={() => select(x)} aria-label={label} aria-pressed={x === selected}>
                <span className="cal-num">{Number(x.slice(8))}</span>
                <span className="cal-marks">
                  {done && <Icon name="check" size={11} className="cal-m-ok" />}
                  {rev > 0 && <span className="cal-m-rev">{rev > 99 ? "99+" : rev}</span>}
                  {flag && <Icon name="flag" size={11} className="cal-m-flag" />}
                </span>
              </button>
            );
          })}
        </div>

        <div className="cal-legend small muted">
          <span className="cal-lg">
            <span className="cal-scale" aria-hidden>
              <i className="cal-l1" />
              <i className="cal-l2" />
              <i className="cal-l3" />
              <i className="cal-l4" />
            </span>
            aktywność
          </span>
          <span className="cal-lg">
            <Icon name="check" size={12} className="cal-m-ok" /> lekcja lub zadanie
          </span>
          <span className="cal-lg">
            <span className="cal-m-rev">3</span> powtórki
          </span>
          <span className="cal-lg">
            <Icon name="flag" size={12} className="cal-m-flag" /> kamień milowy
          </span>
          <span className="cal-lg">
            <span className="cal-wk-mark" aria-hidden /> początek tygodnia z planu
          </span>
        </div>
      </section>

      <section className="card cal-detail">
        <div className="cal-d-head">
          <h2>{longDate(selected)}</h2>
          <span className={"cal-chip" + (isToday ? " cal-chip-on" : "")}>{relative(selected, today)}</span>
        </div>

        {msTexts.map((t) => (
          <div key={t} className="cal-ms">
            <Icon name="flag" size={18} />
            <div>
              <div className="cal-ms-t">Kamień milowy</div>
              <Md text={t} inline />
            </div>
          </div>
        ))}

        {(isPast || isToday) && (
          <div className="cal-block">
            <h3>{isToday ? "Zrobione dziś" : "Co zostało zrobione"}</h3>
            {didAnything && st ? (
              <>
                <div className="cal-stats">
                  {st.reviews > 0 && (
                    <div className="cal-stat">
                      <b>{st.reviews}</b>
                      <span>
                        {plural(st.reviews, "powtórka", "powtórki", "powtórek")} · {Math.round((st.correct / st.reviews) * 100)}%
                        dobrze
                      </span>
                    </div>
                  )}
                  {st.checks > 0 && (
                    <div className="cal-stat">
                      <b>{st.checks}</b>
                      <span>{plural(st.checks, "odhaczony cel", "odhaczone cele", "odhaczonych celów")}</span>
                    </div>
                  )}
                  {st.external > 0 && (
                    <div className="cal-stat">
                      <b>{st.external}</b>
                      <span>{plural(st.external, "zadanie zewnętrzne", "zadania zewnętrzne", "zadań zewnętrznych")}</span>
                    </div>
                  )}
                  {st.minutes > 0 && (
                    <div className="cal-stat">
                      <b>~{st.minutes}</b>
                      <span>min aktywności</span>
                    </div>
                  )}
                </div>
                {(lessonIds.length > 0 || taskIds.length > 0) && (
                  <ul className="cal-list">
                    {lessonIds.map((id) => (
                      <li key={"l" + id}>
                        <a href={b.lessons[id] ? `#/lekcja/${id}` : "#/nauka"} className="cal-item">
                          <Icon name="book" size={18} className="cal-i-ok" />
                          <span>
                            <span className="cal-kind">Lekcja</span>
                            {b.lessons[id]?.title ?? id}
                          </span>
                        </a>
                      </li>
                    ))}
                    {taskIds.map((id) => (
                      <li key={"t" + id}>
                        <a href={taskHref(id)} className="cal-item">
                          <Icon name="code" size={18} className="cal-i-ok" />
                          <span>
                            <span className="cal-kind">Zadanie</span>
                            {taskTitle(id)}
                          </span>
                        </a>
                      </li>
                    ))}
                  </ul>
                )}
              </>
            ) : (
              <p className="muted cal-empty">
                {isToday
                  ? "Dziś jeszcze nic nie zapisano. Nawet 10 minut powtórek się liczy."
                  : "Tego dnia nic nie zapisano. Dzień przerwy też jest częścią planu."}
              </p>
            )}
          </div>
        )}

        {!isPast && (
          <div className="cal-block">
            <h3>{isToday ? "Do zrobienia dziś" : "Co czeka tego dnia"}</h3>
            {reviewsDue > 0 ? (
              <a href={isToday ? "#/powtorki" : undefined} className="cal-item">
                <Icon name="repeat" size={18} className="cal-i-acc" />
                <span>
                  <b>{reviewsDue}</b> {plural(reviewsDue, "powtórka", "powtórki", "powtórek")}
                  {isToday ? " czeka na ciebie" : " według obecnego harmonogramu"}
                </span>
              </a>
            ) : (
              <p className="muted cal-empty">
                {isToday
                  ? "Na dziś nie ma zaległych powtórek. Dobra robota."
                  : "Na ten dzień nie ma jeszcze zaplanowanych powtórek. Pojawią się, gdy przerobisz kolejne lekcje."}
              </p>
            )}
            {tasksThatDay.length > 0 && (
              <ul className="cal-list">
                {tasksThatDay.map((t) => (
                  <li key={t.id}>
                    <a href={taskHref(t.id)} className="cal-item">
                      <Icon name="code" size={18} className="cal-i-acc" />
                      <span>
                        <span className="cal-kind">Zadanie do ponownego rozwiązania · {t.why}</span>
                        {taskTitle(t.id)}
                      </span>
                    </a>
                  </li>
                ))}
              </ul>
            )}
          </div>
        )}

        {!isPast && rhythm && (
          <div className="cal-block">
            <h3>Rytm tygodnia: {wdName}</h3>
            <p className="cal-rhythm">
              <Md text={rhythm.what} inline />
            </p>
          </div>
        )}
        {!isPast && !rhythm && (plan.rhythm?.length ?? 0) > 0 && (
          <div className="cal-block">
            <h3>Rytm tygodnia: {wdName}</h3>
            <p className="muted cal-empty">Dzień wolny w rytmie tygodnia. Odpoczynek pomaga zapamiętywać.</p>
          </div>
        )}

        <div className="cal-block">
          <h3>
            Plan na tydzień od {Number(wStart.slice(8))} {MONTHS_GEN[Number(wStart.slice(5, 7)) - 1]}
            {week?.label ? <span className="cal-chip">{week.label}</span> : null}
          </h3>
          {week ? (
            <>
              <div className="cal-progress">
                <div className="bar">
                  <div style={{ width: `${week.items.length ? (weekDone / week.items.length) * 100 : 0}%` }} />
                </div>
                <span className="small muted">
                  {weekDone}/{week.items.length}
                </span>
              </div>
              <ul className="cal-checks">
                {week.items.map((g) => (
                  <CheckRow key={g.id} k={`week:${week.start}:${g.id}`} text={g.text} />
                ))}
              </ul>
            </>
          ) : (
            <p className="muted cal-empty">
              Ten tydzień nie jest jeszcze rozpisany na punkty. Trzymaj się rytmu tygodnia i celów miesiąca.
            </p>
          )}
        </div>
      </section>

      <section className="card cal-month">
        <div className="cal-d-head">
          <h2>Ten miesiąc w planie</h2>
          {month?.light && <span className="cal-chip">sesja / tryb lekki</span>}
        </div>
        {month ? (
          <>
            <p className="cal-m-title">
              <b>{month.title}</b>
            </p>
            <p className="muted">
              <Md text={month.focus} inline />
            </p>
            {month.goals.length > 0 ? (
              <>
                <div className="cal-progress">
                  <div className="bar">
                    <div style={{ width: `${(goalsDone / month.goals.length) * 100}%` }} />
                  </div>
                  <span className="small muted">
                    {goalsDone}/{month.goals.length}
                  </span>
                </div>
                <ul className="cal-checks">
                  {month.goals.map((g) => (
                    <CheckRow key={g.id} k={`plan:${month.id}:${g.id}`} text={g.text} />
                  ))}
                </ul>
              </>
            ) : (
              <p className="muted cal-empty">Na ten miesiąc nie ma osobnych celów.</p>
            )}
          </>
        ) : (
          <p className="muted cal-empty">
            {MONTHS[vm - 1]} {vy} nie ma jeszcze swojej części w planie. Spokojnie, kalendarz i tak pokaże twoją aktywność.
          </p>
        )}
      </section>

      {((plan.milestones?.length ?? 0) > 0 || planIdx.weeks.size > 0) && (
        <section className="card cal-export">
          <button type="button" className="btn primary cal-ics" onClick={() => downloadIcs(plan)}>
            <Icon name="download" size={18} />
            <span>Dodaj plan do kalendarza w telefonie</span>
          </button>
          <p className="small muted">
            Pobierze się plik .ics z kamieniami milowymi i punktami tygodni jako wydarzeniami całodniowymi. Otwórz go, a
            telefon zaproponuje dodanie ich do kalendarza.
          </p>
        </section>
      )}
    </>
  );
}
