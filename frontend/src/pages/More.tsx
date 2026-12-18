import { useState } from "react";
import { useDerived } from "../lib/ctx";
import { dueCards, GRADE, streak } from "../lib/derive";
import { getEvents, loadSettings, localDay, mergeEvents, saveSettings, useBundle, useVersion } from "../lib/store";
import { createGist, syncNow } from "../lib/sync";
import { Md } from "../lib/md";
import { Bar } from "./Learn";

export function More() {
  const b = useBundle();
  return (
    <>
      <header className="top">
        <h1>Więcej</h1>
      </header>
      <a className="card link" href="#/plan">
        <h3>🗓️ Plan do czerwca 2028</h3>
        <p className="muted small">Miesiące, cele, kamienie milowe i rytm tygodnia.</p>
      </a>
      <a className="card link" href="#/kursy">
        <h3>🎓 Darmowe kursy i certyfikaty</h3>
        <p className="muted small">{b.courses.length} sprawdzonych kursów, przypisanych do miesięcy planu.</p>
      </a>
      <a className="card link" href="#/postep">
        <h3>📈 Postęp</h3>
        <p className="muted small">Statystyki, skuteczność powtórek, aktywność.</p>
      </a>
      <section className="card">
        <h3>📖 Poradniki</h3>
        <ul className="links">
          {b.guides.map((g) => (
            <li key={g.id}>
              <a href={`#/poradnik/${g.id}`}>{g.title}</a>
            </li>
          ))}
        </ul>
      </section>
      <a className="card link" href="#/ustawienia">
        <h3>⚙️ Ustawienia i synchronizacja</h3>
      </a>
    </>
  );
}

export function GuidePage({ id }: { id: string }) {
  const b = useBundle();
  const g = b.guides.find((x) => x.id === id);
  if (!g) return <p>Nie ma takiego poradnika.</p>;
  return (
    <>
      <header className="top">
        <a href="#/wiecej" className="back">
          ←
        </a>
      </header>
      <article className="lesson">
        <Md text={g.md} />
      </article>
    </>
  );
}

export function Stats() {
  const b = useBundle();
  const d = useDerived();
  useVersion();
  const evs = getEvents();
  const since = Date.now() - 30 * 86400000;
  const rev = evs.filter((e) => e.type === "review" && e.source === "review" && new Date(e.t).getTime() > since);
  const ok = rev.filter((e) => e.grade !== GRADE.again).length;
  const lessonsTotal = Object.keys(b.lessons).length;
  const tasksTotal = Object.keys(b.tasks).length;
  const days: string[] = [];
  for (let i = 55; i >= 0; i--) days.push(localDay(new Date(Date.now() - i * 86400000)));
  const perDay = new Map<string, number>();
  for (const e of evs) perDay.set(localDay(e.t), (perDay.get(localDay(e.t)) ?? 0) + 1);
  const algoProjects = Object.values(b.projects).filter((p) => p.kind === "algo");
  return (
    <>
      <header className="top">
        <a href="#/wiecej" className="back">
          ←
        </a>
        <h1>Postęp</h1>
      </header>
      <section className="card grid2">
        <div>
          <div className="big">{streak(d)}</div>
          <div className="muted small">dni z rzędu</div>
        </div>
        <div>
          <div className="big">{rev.length ? Math.round((100 * ok) / rev.length) + "%" : "–"}</div>
          <div className="muted small">pamiętane w powtórkach (30 dni)</div>
        </div>
        <div>
          <div className="big">
            {d.lessonsDone.size}/{lessonsTotal}
          </div>
          <div className="muted small">lekcje</div>
        </div>
        <div>
          <div className="big">
            {[...d.tasksDone.keys()].filter((k) => b.tasks[k]).length}/{tasksTotal}
          </div>
          <div className="muted small">zadania z kodem</div>
        </div>
        <div>
          <div className="big">{d.externalDone.size}</div>
          <div className="muted small">zadania LeetCode/NeetCode</div>
        </div>
        <div>
          <div className="big">
            {algoProjects.filter((p) => d.tasksDone.has(p.id)).length}/{algoProjects.length}
          </div>
          <div className="muted small">projekty algorytmiczne</div>
        </div>
        <div>
          <div className="big">{d.cards.size}</div>
          <div className="muted small">pytań w powtórkach</div>
        </div>
        <div>
          <div className="big">{dueCards(d).length}</div>
          <div className="muted small">do powtórki teraz</div>
        </div>
      </section>
      <section className="card">
        <h2>Aktywność (8 tygodni)</h2>
        <div className="heat">
          {days.map((x) => {
            const n = perDay.get(x) ?? 0;
            return <span key={x} title={`${x}: ${n}`} className={"h" + (n === 0 ? 0 : n < 10 ? 1 : n < 30 ? 2 : 3)} />;
          })}
        </div>
      </section>
      <section className="card">
        <h2>Ścieżki</h2>
        {b.tracks
          .filter((t) => t.modules.length)
          .map((t) => {
            const ls = t.modules.flatMap((m) => b.modules[m].lessons);
            const n = ls.filter((l) => d.lessonsDone.has(l)).length;
            return (
              <div key={t.id} className="trackstat">
                <div className="small">
                  {t.icon} {t.title} · {n}/{ls.length}
                </div>
                <Bar value={n} total={ls.length} />
              </div>
            );
          })}
      </section>
    </>
  );
}

export function Settings() {
  useVersion();
  const s = loadSettings();
  const [token, setToken] = useState(s.gistToken ?? "");
  const [gist, setGist] = useState(s.gistId ?? "");
  const [msg, setMsg] = useState("");
  return (
    <>
      <header className="top">
        <a href="#/wiecej" className="back">
          ←
        </a>
        <h1>Ustawienia</h1>
      </header>
      <section className="card">
        <h2>To urządzenie</h2>
        <label className="field">
          Nazwa (widoczna w logu zdarzeń)
          <input value={s.device} onChange={(e) => saveSettings({ ...loadSettings(), device: e.target.value })} />
        </label>
        <p className="small muted">
          Postęp jest zapisany w tej przeglądarce (IndexedDB) i działa bez internetu. Zdarzeń w logu: {getEvents().length}.
        </p>
      </section>
      <section className="card">
        <h2>Synchronizacja (opcjonalna, darmowa)</h2>
        <p className="small">
          Telefon i komputer wymieniają postęp przez <b>prywatny GitHub Gist</b>. Nie potrzeba serwera ani włączonego
          komputera. Instrukcja krok po kroku: <a href="#/poradnik/synchronizacja">Synchronizacja</a>.
        </p>
        <label className="field">
          GitHub token (uprawnienie: gist)
          <input type="password" value={token} onChange={(e) => setToken(e.target.value)} autoComplete="off" />
        </label>
        <label className="field">
          ID gista
          <input value={gist} onChange={(e) => setGist(e.target.value)} placeholder="puste = utwórz nowy" />
        </label>
        <div className="row">
          <button
            className="primary"
            onClick={async () => {
              try {
                let id = gist.trim();
                if (!id) {
                  id = await createGist(token.trim());
                  setGist(id);
                }
                saveSettings({ ...loadSettings(), gistToken: token.trim(), gistId: id });
                setMsg(await syncNow());
              } catch (e) {
                setMsg(String(e));
              }
            }}
          >
            Zapisz i synchronizuj
          </button>
          <button
            onClick={() => {
              setToken("");
              setGist("");
              saveSettings({ ...loadSettings(), gistToken: undefined, gistId: undefined });
            }}
          >
            Wyłącz
          </button>
        </div>
        {msg && <p>{msg}</p>}
        <p className="small muted">
          Ostatnio: {s.lastSync ? new Date(s.lastSync).toLocaleString("pl-PL") : "nigdy"}
          {s.lastSyncError ? ` · błąd: ${s.lastSyncError}` : ""}
        </p>
      </section>
      <section className="card">
        <h2>Kopia zapasowa</h2>
        <div className="row">
          <button
            onClick={() => {
              const blob = new Blob([JSON.stringify({ events: getEvents() })], { type: "application/json" });
              const a = document.createElement("a");
              a.href = URL.createObjectURL(blob);
              a.download = `nauka-postep-${localDay()}.json`;
              a.click();
            }}
          >
            Pobierz postęp (JSON)
          </button>
          <label className="btn">
            Wczytaj z pliku
            <input
              type="file"
              accept="application/json"
              hidden
              onChange={async (e) => {
                const f = e.target.files?.[0];
                if (!f) return;
                const data = JSON.parse(await f.text());
                setMsg(`Dodano ${mergeEvents(data.events ?? [])} zdarzeń.`);
              }}
            />
          </label>
        </div>
        <p className="small muted">Wczytanie scala logi (nic nie nadpisuje ani nie dubluje).</p>
      </section>
    </>
  );
}
