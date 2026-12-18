// Synchronizacja przez prywatny GitHub Gist (darmowa). Plik learn-events.json = {events: [...]}.
// Scalanie to suma zbiorów po id zdarzenia, więc kolejność i powtórzenia nie mają znaczenia.

import { getEvents, loadSettings, mergeEvents, saveSettings } from "./store";
import type { Ev } from "./types";

const FILE = "learn-events.json";

function headers(token: string): HeadersInit {
  return {
    Authorization: `Bearer ${token}`,
    Accept: "application/vnd.github+json",
    "X-GitHub-Api-Version": "2022-11-28",
  };
}

async function pull(token: string, id: string): Promise<Ev[]> {
  const r = await fetch(`https://api.github.com/gists/${id}`, { headers: headers(token), cache: "no-store" });
  if (!r.ok) throw new Error(`GitHub ${r.status}: ${r.status === 401 ? "zły token" : r.status === 404 ? "nie ma takiego gista" : r.statusText}`);
  const j = await r.json();
  const f = j.files?.[FILE];
  if (!f) return [];
  let text: string = f.content;
  if (f.truncated) text = await (await fetch(f.raw_url, { cache: "no-store" })).text();
  return (JSON.parse(text || "{}").events ?? []) as Ev[];
}

async function push(token: string, id: string, events: Ev[]): Promise<void> {
  const r = await fetch(`https://api.github.com/gists/${id}`, {
    method: "PATCH",
    headers: { ...headers(token), "Content-Type": "application/json" },
    body: JSON.stringify({ files: { [FILE]: { content: JSON.stringify({ events }) } } }),
  });
  if (!r.ok) throw new Error(`GitHub ${r.status} przy zapisie`);
}

export async function createGist(token: string): Promise<string> {
  const r = await fetch("https://api.github.com/gists", {
    method: "POST",
    headers: { ...headers(token), "Content-Type": "application/json" },
    body: JSON.stringify({
      description: "learn-platform: postęp nauki (log zdarzeń)",
      public: false,
      files: { [FILE]: { content: JSON.stringify({ events: [] }) } },
    }),
  });
  if (!r.ok) throw new Error(`GitHub ${r.status}: nie udało się utworzyć gista (token ma uprawnienie gist?)`);
  return (await r.json()).id as string;
}

let running = false;
export async function syncNow(): Promise<string> {
  const s = loadSettings();
  if (!s.gistToken || !s.gistId) return "Synchronizacja nie jest skonfigurowana.";
  if (!navigator.onLine) return "Brak internetu: zsynchronizuję później.";
  if (running) return "Synchronizacja już trwa.";
  running = true;
  try {
    const remote = await pull(s.gistToken, s.gistId);
    const added = mergeEvents(remote);
    const all = getEvents();
    const remoteIds = new Set(remote.map((e) => e.id));
    const missing = all.filter((e) => !remoteIds.has(e.id)).length;
    if (missing) await push(s.gistToken, s.gistId, all);
    saveSettings({ ...loadSettings(), lastSync: new Date().toISOString(), lastSyncError: undefined });
    return `Zsynchronizowano: +${added} z innych urządzeń, ${missing} wysłanych.`;
  } catch (e) {
    const msg = e instanceof Error ? e.message : String(e);
    saveSettings({ ...loadSettings(), lastSyncError: msg });
    return `Błąd synchronizacji: ${msg}`;
  } finally {
    running = false;
  }
}

let timer: number | undefined;
export function scheduleSync(): void {
  const s = loadSettings();
  if (!s.gistToken || !s.gistId) return;
  window.clearTimeout(timer);
  timer = window.setTimeout(() => void syncNow(), 15000);
}
