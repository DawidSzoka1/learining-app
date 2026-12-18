import { Icon, St } from "../components/Icon";
import { useDerived } from "../lib/ctx";
import { useBundle } from "../lib/store";
import { Md } from "../lib/md";
import { Checks, currentMonthId } from "./Today";
import { Milestones } from "./Progress";

export function PlanPage() {
  const b = useBundle();
  const d = useDerived();
  const plan = b.plan;
  const cur = currentMonthId();
  const todayName = ["nie", "pon", "wto", "śro", "czw", "pią", "sob"][new Date().getDay()];
  return (
    <>
      <header className="top">
        <a href="#/wiecej" className="back">
          <Icon name="left" />
        </a>
        <h1>{plan.title ?? "Plan"}</h1>
      </header>
      <div className="cols even">
        <div>
          <h2 className="sec">Miesiąc po miesiącu</h2>
          {(plan.months ?? []).map((m) => {
            const doneN = m.goals.filter((g) => d.checks.get(`plan:${m.id}:${g.id}`)).length;
            return (
              <details key={m.id} className={"grp" + (m.id === cur ? " current" : "")} open={m.id === cur}>
                <summary>
                  <St done={doneN === m.goals.length} part={doneN / Math.max(1, m.goals.length)} />
                  <span style={{ flex: 1 }}>{m.title}</span>
                  {m.id === cur && <span className="tag acc">teraz</span>}
                  {m.light && <span className="tag">sesja</span>}
                  <span className="muted small num">
                    {doneN}/{m.goals.length}
                  </span>
                  <Icon name="right" size={16} className="chev" />
                </summary>
                <div className="body">
                  <p className="muted small">{m.focus}</p>
                  <Checks items={m.goals} prefix={`plan:${m.id}`} />
                  {m.weeks?.map((w) => (
                    <div key={w.start} className="week">
                      <div className="wk">
                        Tydzień od {new Date(w.start).toLocaleDateString("pl-PL")} {w.label ? `· ${w.label}` : ""}
                      </div>
                      <Checks items={w.items} prefix={`week:${w.start}`} />
                    </div>
                  ))}
                </div>
              </details>
            );
          })}
        </div>
        <div>
          {plan.rhythm && (
            <>
              <h2 className="sec">Rytm tygodnia</h2>
              <section className="card rhythm" style={{ marginTop: 0 }}>
                {plan.rhythm.map((r) => (
                  <div key={r.day} className={r.day.toLowerCase().startsWith(todayName) ? "today" : ""}>
                    <span className="d">{r.day}</span>
                    <Md text={r.what} inline />
                  </div>
                ))}
              </section>
            </>
          )}
          {plan.milestones && (
            <>
              <h2 className="sec">Kamienie milowe</h2>
              <section className="card" style={{ marginTop: 0 }}>
                <Milestones />
              </section>
            </>
          )}
        </div>
      </div>
    </>
  );
}
