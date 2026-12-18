import { useEffect, useState } from "react";
import { getEvents, loadSettings, useVersion } from "../lib/store";
import { Icon } from "./Icon";

function ago(iso: string): string {
  const s = (Date.now() - new Date(iso).getTime()) / 1000;
  if (s < 90) return "przed chwilą";
  if (s < 3600) return `${Math.round(s / 60)} min temu`;
  if (s < 86400) return `${Math.round(s / 3600)} h temu`;
  return `${Math.round(s / 86400)} dni temu`;
}

/** Gdzie jest zapisany postęp: zawsze widoczna informacja + ostrzeżenie, gdy jest tylko na jednym urządzeniu. */
export function SaveStatus({ compact = false }: { compact?: boolean }) {
  useVersion();
  const s = loadSettings();
  const [persisted, setPersisted] = useState<boolean | null>(null);
  useEffect(() => {
    navigator.storage?.persisted?.().then(setPersisted).catch(() => setPersisted(null));
  }, []);
  const n = getEvents().length;
  const synced = Boolean(s.gistToken && s.gistId);
  if (compact)
    return (
      <a href="#/ustawienia" className={"savechip " + (synced && !s.lastSyncError ? "ok" : "warn")}>
        <Icon name={synced ? "cloud" : "phone"} size={14} />
        {synced
          ? s.lastSyncError
            ? "Błąd synchronizacji"
            : `Kopia w chmurze${s.lastSync ? " · " + ago(s.lastSync) : ""}`
          : "Postęp tylko na tym urządzeniu · włącz kopię"}
      </a>
    );
  return (
    <section className="card savecard">
      <h2>
        <Icon name="cloud" /> Gdzie jest Twój postęp
      </h2>
      <div className="saverow">
        <Icon name="phone" />
        <div>
          <b>Na tym urządzeniu</b> ({s.device}): {n} zapisanych zdarzeń. Działa bez internetu.
          {persisted === false && (
            <div className="small muted">
              Przeglądarka może kiedyś wyczyścić dane. Zainstaluj aplikację na ekranie głównym i włącz kopię w chmurze.
            </div>
          )}
        </div>
      </div>
      <div className="saverow">
        <Icon name="cloud" />
        <div>
          {synced ? (
            <>
              <b>Kopia w chmurze</b> (prywatny GitHub Gist):{" "}
              {s.lastSyncError ? (
                <span className="bad">błąd: {s.lastSyncError}</span>
              ) : s.lastSync ? (
                `zsynchronizowano ${ago(s.lastSync)}`
              ) : (
                "jeszcze nie było synchronizacji"
              )}
            </>
          ) : (
            <>
              <b>Brak kopii w chmurze.</b> Jeśli wyczyścisz dane przeglądarki albo zmienisz telefon, postęp zniknie.{" "}
              <a href="#/ustawienia">Włącz synchronizację (2 min, za darmo) →</a>
            </>
          )}
        </div>
      </div>
    </section>
  );
}
