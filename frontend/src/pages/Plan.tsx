import { Icon } from "../components/Icon";
import { useDerived } from "../lib/ctx";
import { addEvent, useBundle } from "../lib/store";
import { Md } from "../lib/md";
import { currentMonthId } from "./Today";

export function PlanPage() {
  const b = useBundle();
  const d = useDerived();
  const plan = b.plan;
  const cur = currentMonthId();
  const check = (key: string) => {
    const on = d.checks.get(key) ?? false;
    return <input type="checkbox" checked={on} onChange={() => addEvent("check", { key, done: !on })} />;
  };
  return (
    <>
      <header className="top">
        <a href="#/wiecej" className="back">
          <Icon name="left" />
        </a>
        <h1>{plan.title ?? "Plan"}</h1>
      </header>
      {plan.rhythm && (
        <section className="card">
          <h2>Rytm tygodnia</h2>
          <table className="tbl">
            <tbody>
              {plan.rhythm.map((r) => (
                <tr key={r.day}>
                  <th>{r.day}</th>
                  <td>
                    <Md text={r.what} inline />
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </section>
      )}
      {plan.milestones && (
        <section className="card">
          <h2>Kamienie milowe</h2>
          <ul className="checks">
            {plan.milestones.map((m) => (
              <li key={m.date + m.text}>
                <label>
                  {check(`ms:${m.date}`)}
                  <span>
                    <b>{m.date}</b> · <Md text={m.text} inline />
                  </span>
                </label>
              </li>
            ))}
          </ul>
        </section>
      )}
      {(plan.months ?? []).map((m) => {
        const doneN = m.goals.filter((g) => d.checks.get(`plan:${m.id}:${g.id}`)).length;
        return (
          <details key={m.id} className={"card month" + (m.id === cur ? " current" : "")} open={m.id === cur}>
            <summary>
              <b>{m.title}</b> {m.light ? "🎓" : ""}{" "}
              <span className="muted small">
                · {doneN}/{m.goals.length}
              </span>
            </summary>
            <p className="muted">{m.focus}</p>
            <ul className="checks">
              {m.goals.map((g) => (
                <li key={g.id}>
                  <label>
                    {check(`plan:${m.id}:${g.id}`)}
                    <Md text={g.text} inline />
                  </label>
                </li>
              ))}
            </ul>
            {m.weeks?.map((w) => (
              <div key={w.start} className="week">
                <div className="small">
                  <b>Tydzień od {w.start}</b> {w.label ? `· ${w.label}` : ""}
                </div>
                <ul className="checks">
                  {w.items.map((g) => (
                    <li key={g.id}>
                      <label>
                        {check(`week:${w.start}:${g.id}`)}
                        <Md text={g.text} inline />
                      </label>
                    </li>
                  ))}
                </ul>
              </div>
            ))}
          </details>
        );
      })}
    </>
  );
}
