import { useMemo } from "react";
import { useDerived } from "../lib/ctx";
import { dueCards, moduleProgress, streak } from "../lib/derive";
import { addEvent, getEvents, localDay, useBundle, useVersion } from "../lib/store";
import { addDaysLocal, dayStats, daysBetween, forecast, level, MONTHS, weekStart } from "../lib/activity";
import { Icon, Ring, trackColor } from "../components/Icon";
import { SaveStatus } from "../components/SaveStatus";
import { Md } from "../lib/md";

export function Progress() {
  const b = useBundle();
  const d = useDerived();
  const v = useVersion();
  const stats = useMemo(() => dayStats(getEvents()), [v]);
  const today = localDay();

  const lessonsTotal = Object.keys(b.lessons).length;
  const tasksTotal = Object.keys(b.tasks).length;
  const tasksDone = [...d.tasksDone.keys()].filter((k) => b.tasks[k]).length;
  const algo = Object.values(b.projects).filter((p) => p.kind === "algo");
  const projDone = algo.filter((p) => d.tasksDone.has(p.id)).length;
  const extTotal = Object.values(b.modules).reduce((n, m) => n + m.external.length, 0);
  const mature = [...d.cards.values()].filter((c) => c.due.getTime() - Date.now() > 21 * 86400000).length;

  // 30 dni skuteczności
  let rev = 0;
  let ok = 0;
  for (let i = 0; i < 30; i++) {
    const s = stats.get(addDaysLocal(today, -i));
    if (s) {
      rev += s.reviews;
      ok += s.correct;
    }
  }
  const activeDays30 = Array.from({ length: 30 }, (_, i) => addDaysLocal(today, -i)).filter((x) => stats.has(x)).length;

  return (
    <>
      <header className="top">
        <h1>Postęp</h1>
        <a href="#/wiecej" className="iconbtn only-mobile" aria-label="Więcej">
          <Icon name="menu" />
        </a>
      </header>

      <section className="statgrid">
        <Stat icon="flame" color="#f97316" value={streak(d)} label="dni z rzędu" />
        <Stat icon="calendar" color="#6366f1" value={`${activeDays30}/30`} label="dni nauki w miesiącu" />
        <Stat icon="target" color="#22c55e" value={rev ? `${Math.round((100 * ok) / rev)}%` : "–"} label="trafność powtórek (30 dni)" />
        <Stat icon="repeat" color="#0ea5e9" value={dueCards(d).length} label="powtórek czeka" />
      </section>

      <section className="card">
        <h2>Całość do czerwca 2028</h2>
        <div className="rings">
          <RingStat value={d.lessonsDone.size} total={lessonsTotal} label="lekcje" color="var(--accent)" />
          <RingStat value={tasksDone} total={tasksTotal} label="zadania" color="var(--accent)" />
          <RingStat value={projDone} total={algo.length} label="projekty" color="var(--accent)" />
          <RingStat value={d.externalDone.size} total={extTotal} label="LeetCode" color="var(--accent)" />
        </div>
        <p className="small muted">
          W powtórkach masz <b>{d.cards.size}</b> pytań, z czego <b>{mature}</b> pamiętasz już na dłużej niż 3 tygodnie.
        </p>
      </section>

      <section className="card">
        <h2>Aktywność dzień po dniu</h2>
        <Heatmap stats={stats} />
      </section>

      <div className="grid2" style={{ marginTop: 14 }}>
        <section className="card">
          <h2>Powtórki tydzień po tygodniu</h2>
          <WeeklyChart stats={stats} />
        </section>
        <section className="card">
          <h2>Powtórki na najbliższe 2 tygodnie</h2>
          <Forecast />
        </section>
      </div>

      <h2 className="sec">Ścieżki i moduły</h2>
      <div className="grid2">
      {b.tracks
        .filter((t) => t.modules.length)
        .map((t) => (
          <section key={t.id} className="card trackcard" style={{ borderLeftColor: trackColor(t.id) }}>
            <a href={`#/nauka/${t.id}`} className="tc-head">
              <b>{t.title}</b>
              <Icon name="right" size={16} className="chev" />
            </a>
            {t.modules.map((mid) => {
              const m = b.modules[mid];
              const p = moduleProgress(d, b, mid);
              const done = p.lessons + p.tasks;
              return (
                <a key={mid} href={`#/modul/${mid}`} className="modrow">
                  <span className="modname">{m.title}</span>
                  <span className="modbar">
                    <span style={{ width: `${(100 * done) / Math.max(1, p.total)}%`, background: trackColor(t.id) }} />
                  </span>
                  <span className="modnum">
                    {done}/{p.total}
                  </span>
                </a>
              );
            })}
          </section>
        ))}
      </div>

      <h2 className="sec">Kamienie milowe</h2>
      <section className="card" style={{ marginTop: 0 }}>
        <Milestones />
      </section>

      <SaveStatus />
    </>
  );
}

export function Milestones() {
  const b = useBundle();
  const d = useDerived();
  const today = localDay();
  return (
    <ol className="timeline">
      {(b.plan.milestones ?? []).map((m) => {
        const key = `ms:${m.date}`;
        const on = d.checks.get(key) ?? false;
        const left = daysBetween(today, m.date);
        return (
          <li key={m.date} className={on ? "done" : left < 0 ? "late" : ""}>
            <button className="tl-dot" onClick={() => addEvent("check", { key, done: !on })} aria-label="Oznacz jako osiągnięty">
              {on && <Icon name="check" size={13} />}
            </button>
            <div>
              <div className="when">
                {new Date(m.date).toLocaleDateString("pl-PL")} · {on ? "zrobione" : left >= 0 ? `za ${left} dni` : `${-left} dni po terminie`}
              </div>
              <Md text={m.text} inline />
            </div>
          </li>
        );
      })}
    </ol>
  );
}

function Stat({ icon, color, value, label }: { icon: string; color: string; value: string | number; label: string }) {
  return (
    <div className="stat">
      <span className="stat-ic" style={{ color, background: `color-mix(in srgb, ${color} 15%, transparent)` }}>
        <Icon name={icon} size={18} />
      </span>
      <b>{value}</b>
      <small>{label}</small>
    </div>
  );
}

function RingStat({ value, total, label, color }: { value: number; total: number; label: string; color: string }) {
  return (
    <div className="ringstat">
      <Ring value={value} total={total} size={72} stroke={8} color={color}>
        <b>{total ? Math.round((100 * value) / total) : 0}%</b>
      </Ring>
      <small>
        {label}
        <br />
        <span className="muted">
          {value}/{total}
        </span>
      </small>
    </div>
  );
}

function Heatmap({ stats }: { stats: Map<string, ReturnType<typeof dayStats> extends Map<string, infer V> ? V : never> }) {
  const today = localDay();
  const weeks = window.innerWidth >= 1000 ? 52 : 26;
  const start = addDaysLocal(weekStart(today), -7 * (weeks - 1));
  const cols: string[][] = [];
  for (let w = 0; w < weeks; w++) cols.push(Array.from({ length: 7 }, (_, i) => addDaysLocal(start, 7 * w + i)));
  let total = 0;
  for (const s of stats.values()) total += s.minutes;
  return (
    <>
      <div className="heatwrap">
        <div className="heatdays">
          <span>Pn</span>
          <span />
          <span>Śr</span>
          <span />
          <span>Pt</span>
          <span />
          <span>Nd</span>
        </div>
        <div className="heatcols">
          {cols.map((c, i) => {
            const first = c[0];
            const showMonth = i === 0 || first.slice(5, 7) !== cols[i - 1][0].slice(5, 7);
            return (
              <div key={first} className="heatcol">
                <span className="heatm">{showMonth ? MONTHS[Number(first.slice(5, 7)) - 1].slice(0, 3) : ""}</span>
                {c.map((day) => (
                  <a
                    key={day}
                    href={`#/kalendarz/${day}`}
                    className={"hc lv" + (day > today ? "x" : level(stats.get(day))) + (day === today ? " today" : "")}
                    title={day}
                  />
                ))}
              </div>
            );
          })}
        </div>
      </div>
      <div className="row between small muted">
        <span>Łącznie ok. {Math.round(total / 60)} h aktywności</span>
        <span className="legend">
          mniej <i className="hc lv0" />
          <i className="hc lv1" />
          <i className="hc lv2" />
          <i className="hc lv3" />
          <i className="hc lv4" /> więcej
        </span>
      </div>
    </>
  );
}

function WeeklyChart({ stats }: { stats: Map<string, { reviews: number; correct: number }> }) {
  const today = localDay();
  const W = 8;
  const ws = weekStart(today);
  const data = Array.from({ length: W }, (_, i) => {
    const s0 = addDaysLocal(ws, -7 * (W - 1 - i));
    let r = 0;
    let c = 0;
    for (let k = 0; k < 7; k++) {
      const s = stats.get(addDaysLocal(s0, k));
      if (s) {
        r += s.reviews;
        c += s.correct;
      }
    }
    return { s0, r, pct: r ? c / r : null };
  });
  const max = Math.max(10, ...data.map((x) => x.r));
  const H = 120;
  const bw = 100 / W;
  const pts = data
    .map((x, i) => (x.pct === null ? null : `${i * bw + bw / 2},${H - x.pct * H}`))
    .filter(Boolean)
    .join(" ");
  return (
    <>
      <svg viewBox={`0 0 100 ${H + 16}`} className="chart" preserveAspectRatio="none">
        {[0.25, 0.5, 0.75].map((g) => (
          <line key={g} x1="0" x2="100" y1={H * g} y2={H * g} className="grid" />
        ))}
        {data.map((x, i) => (
          <rect key={x.s0} x={i * bw + bw * 0.2} width={bw * 0.6} y={H - (x.r / max) * H} height={(x.r / max) * H} rx="1.5" className="barr" />
        ))}
        {pts && <polyline points={pts} className="line" fill="none" />}
      </svg>
      <div className="chartx">
        {data.map((x) => (
          <span key={x.s0}>{Number(x.s0.slice(8))}.{x.s0.slice(5, 7)}</span>
        ))}
      </div>
      <div className="small muted">
        <span className="key barkey" /> liczba powtórek · <span className="key linekey" /> % pamiętanych
      </div>
    </>
  );
}

function Forecast() {
  const d = useDerived();
  const f = forecast(d, 14);
  const today = localDay();
  const days = Array.from({ length: 14 }, (_, i) => addDaysLocal(today, i));
  const max = Math.max(5, ...days.map((x) => f.get(x) ?? 0));
  return (
    <div className="fc">
      {days.map((x) => {
        const n = f.get(x) ?? 0;
        return (
          <a key={x} href={`#/kalendarz/${x}`} className="fc-col">
            <small>{n || ""}</small>
            <span style={{ height: `${(70 * n) / max}px` }} />
            <small className="muted">{x === today ? "dziś" : Number(x.slice(8))}</small>
          </a>
        );
      })}
    </div>
  );
}
