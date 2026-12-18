import { useState } from "react";
import { getEvents, loadSettings, localDay, mergeEvents, saveSettings, useBundle, useVersion } from "../lib/store";
import { createGist, syncNow } from "../lib/sync";
import { Md } from "../lib/md";
import { Icon } from "../components/Icon";
import { SaveStatus } from "../components/SaveStatus";

export function More() {
  const b = useBundle();
  const items: [string, string, string, string, string][] = [
    ["#/praktyka", "laptop", "#0ea5e9", "Praktyka na komputerze", "Zadania z kodem i projekty łączące algorytmy"],
    ["#/plan", "flag", "#f59e0b", "Plan do czerwca 2028", "Miesiące, cele, kamienie milowe i rytm tygodnia"],
    ["#/kursy", "cap", "#22c55e", "Darmowe kursy i certyfikaty", `${b.courses.length} sprawdzonych kursów`],
    ["#/ustawienia", "gear", "#64748b", "Ustawienia i kopia w chmurze", "Synchronizacja telefonu z komputerem, eksport"],
  ];
  return (
    <>
      <header className="top">
        <a href="#/" className="back">
          <Icon name="left" />
        </a>
        <h1>Więcej</h1>
      </header>
      <div className="menu">
        {items.map(([href, icon, color, title, sub]) => (
          <a key={href} href={href} className="menu-i">
            <span className="todo-ic" style={{ background: color }}>
              <Icon name={icon} />
            </span>
            <span className="todo-t">
              <b>{title}</b>
              <small>{sub}</small>
            </span>
            <Icon name="right" size={18} className="chev" />
          </a>
        ))}
      </div>
      <h2 className="sec">Poradniki</h2>
      <div className="menu">
        {b.guides.map((g) => (
          <a key={g.id} href={`#/poradnik/${g.id}`} className="menu-i">
            <span className="todo-t">
              <b>{g.title}</b>
            </span>
            <Icon name="right" size={18} className="chev" />
          </a>
        ))}
      </div>
      <SaveStatus />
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
          <Icon name="left" />
        </a>
      </header>
      <article className="lesson">
        <Md text={g.md} />
      </article>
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
          <Icon name="left" />
        </a>
        <h1>Ustawienia</h1>
      </header>
      <SaveStatus />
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
