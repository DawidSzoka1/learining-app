import { Icon } from "../components/Icon";
import { useState } from "react";
import { useDerived } from "../lib/ctx";
import { addEvent, useBundle } from "../lib/store";

const CERT = { free: "darmowy certyfikat", paid: "certyfikat płatny", none: "bez certyfikatu" } as const;
const AREA: Record<string, string> = { algorithms: "algorytmy", cs: "systemy", devops: "DevOps", python: "Python i bazy", "system-design": "system design", interview: "rozmowy" };
const STATUS: [string, string][] = [
  ["", "nie zacząłem"],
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
        <h1>Darmowe kursy</h1>
      </header>
      <p className="lead">
        Wszystkie kursy są darmowe. Przy każdym jest napisane, czy certyfikat też jest darmowy, i kiedy sprawdziłem
        warunki. Zasady dostawców potrafią się zmienić: przed zapisem rzuć okiem na stronę kursu.
      </p>
      <div className="chips">
        <button className={onlyCert ? "on" : ""} onClick={() => setOnlyCert(!onlyCert)}>
          Tylko z darmowym certyfikatem
        </button>
        <select value={area} onChange={(e) => setArea(e.target.value)}>
          <option value="">wszystkie obszary</option>
          {areas.map((a) => (
            <option key={a} value={a}>
              {AREA[a] ?? a}
            </option>
          ))}
        </select>
      </div>
      <div className="grid2" style={{ marginTop: 14 }}>
        {list.map((c) => (
          <section key={c.id} className="card course">
            <div>
              <h3>
                <a href={c.url} target="_blank" rel="noreferrer">
                  {c.title} <Icon name="external" size={14} />
                </a>
              </h3>
              <div className="prov">{c.provider}</div>
            </div>
            <div className="tags">
              <span className={"tag " + (c.certificate === "free" ? "ok" : "")}>{CERT[c.certificate]}</span>
              <span className="tag">{AREA[c.area] ?? c.area}</span>
              <span className="tag">{c.level}</span>
              <span className="tag">od {c.when}</span>
              {c.priority === "optional" && <span className="tag">opcjonalny</span>}
            </div>
            <p>{c.why}</p>
            <div className="note">
              <b>Certyfikat:</b> {c.certificate_note}
              <br />
              <b>Czas:</b> {c.hours}
            </div>
            <details>
              <summary>Jak to sprawdziłem</summary>
              <p className="small muted">{c.verified}</p>
            </details>
            <div className="foot">
              <span className="small muted">Mój status</span>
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
      </div>
    </>
  );
}
