import { Icon } from "../components/Icon";
import { useState } from "react";
import { useDerived } from "../lib/ctx";
import { addEvent, useBundle } from "../lib/store";

const CERT = { free: "🎓 darmowy certyfikat", paid: "certyfikat płatny (kurs darmowy)", none: "bez certyfikatu" } as const;
const STATUS: [string, string][] = [
  ["", "—"],
  ["planned", "w planie"],
  ["active", "w trakcie"],
  ["done", "ukończony"],
];

export function Courses() {
  const b = useBundle();
  const d = useDerived();
  const [onlyCert, setOnlyCert] = useState(false);
  const [area, setArea] = useState("");
  const areas = [...new Set(b.courses.map((c) => c.area))];
  const list = b.courses
    .filter((c) => (!onlyCert || c.certificate === "free") && (!area || c.area === area))
    .sort((a, c) => (a.when < c.when ? -1 : a.when > c.when ? 1 : 0));
  return (
    <>
      <header className="top">
        <a href="#/wiecej" className="back">
          <Icon name="left" />
        </a>
        <h1>Kursy (darmowe)</h1>
      </header>
      <p className="pad small muted">
        Wszystkie kursy są darmowe. Przy każdym jest napisane, czy certyfikat też jest darmowy, i kiedy sprawdziłem
        warunki. Zasady dostawców potrafią się zmienić: przed zapisem rzuć okiem na stronę kursu.
      </p>
      <div className="chips">
        <button className={onlyCert ? "on" : ""} onClick={() => setOnlyCert(!onlyCert)}>
          🎓 tylko z darmowym certyfikatem
        </button>
        <select value={area} onChange={(e) => setArea(e.target.value)}>
          <option value="">wszystkie obszary</option>
          {areas.map((a) => (
            <option key={a}>{a}</option>
          ))}
        </select>
      </div>
      {list.map((c) => (
        <section key={c.id} className={"card" + (c.priority === "optional" ? " dim2" : "")}>
          <h3>
            <a href={c.url} target="_blank" rel="noreferrer">
              {c.title}
            </a>
          </h3>
          <div className="small muted">
            {c.provider} · {c.area} · {c.hours} · {c.level} · w planie: {c.when}
            {c.priority === "optional" ? " · opcjonalny" : ""}
          </div>
          <div className={"cert " + c.certificate}>{CERT[c.certificate]}</div>
          <p className="small">{c.certificate_note}</p>
          <p>{c.why}</p>
          <div className="row between">
            <span className="small muted">sprawdzone: {c.verified}</span>
            <select value={d.courses.get(c.id) ?? ""} onChange={(e) => addEvent("course", { course: c.id, status: e.target.value })}>
              {STATUS.map(([v, l]) => (
                <option key={v} value={v}>
                  {l}
                </option>
              ))}
            </select>
          </div>
        </section>
      ))}
    </>
  );
}
