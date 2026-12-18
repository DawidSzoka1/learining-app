// Stan aplikacji = log zdarzeń (append-only) w IndexedDB. Wszystko inne jest z niego wyliczane.
// Ten sam format zdarzeń zapisuje CLI na komputerze (cli/learn_cli/progress.py), więc logi da się scalać.

import { get, set } from "idb-keyval";
import { useSyncExternalStore } from "react";
import type { Bundle, Ev } from "./types";

let events: Ev[] = [];
let version = 0;
const listeners = new Set<() => void>();

export type Settings = {
  device: string;
  gistToken?: string;
  gistId?: string;
  lastSync?: string;
  lastSyncError?: string;
  newPerDay: number; // limit nowych lekcji dziennie w podpowiedziach (nie blokuje)
};

const SETTINGS_KEY = "learn.settings";

export function loadSettings(): Settings {
  const raw = localStorage.getItem(SETTINGS_KEY);
  const base: Settings = {
    device: /Android|iPhone|iPad/i.test(navigator.userAgent) ? "telefon" : "komputer",
    newPerDay: 1,
  };
  return raw ? { ...base, ...JSON.parse(raw) } : base;
}

export function saveSettings(s: Settings): void {
  localStorage.setItem(SETTINGS_KEY, JSON.stringify(s));
  bump();
}

function bump(): void {
  version++;
  listeners.forEach((l) => l());
}

export async function initStore(): Promise<void> {
  events = ((await get("events")) as Ev[] | undefined) ?? [];
  try {
    await navigator.storage?.persist?.();
  } catch {
    /* przeglądarka może odmówić; dane i tak zostają */
  }
  bump();
}

function uuid(): string {
  if (crypto.randomUUID) return crypto.randomUUID();
  const b = crypto.getRandomValues(new Uint8Array(16));
  b[6] = (b[6] & 0x0f) | 0x40;
  b[8] = (b[8] & 0x3f) | 0x80;
  const h = [...b].map((x) => x.toString(16).padStart(2, "0")).join("");
  return `${h.slice(0, 8)}-${h.slice(8, 12)}-${h.slice(12, 16)}-${h.slice(16, 20)}-${h.slice(20)}`;
}

let syncHook: (() => void) | null = null;
export function onEventAdded(fn: () => void): void {
  syncHook = fn;
}

export function addEvent(type: string, payload: Record<string, unknown> = {}): Ev {
  const ev: Ev = { id: uuid(), t: new Date().toISOString(), dev: loadSettings().device, type, ...payload };
  events = [...events, ev];
  void set("events", events);
  bump();
  syncHook?.();
  return ev;
}

/** Scala zdarzenia z innego urządzenia. Zwraca liczbę nowych. */
export function mergeEvents(incoming: Ev[]): number {
  const known = new Set(events.map((e) => e.id));
  const fresh = incoming.filter((e) => e && e.id && !known.has(e.id));
  if (fresh.length) {
    events = [...events, ...fresh].sort((a, b) => (a.t < b.t ? -1 : a.t > b.t ? 1 : a.id < b.id ? -1 : 1));
    void set("events", events);
    bump();
  }
  return fresh.length;
}

export function getEvents(): Ev[] {
  return events;
}

export async function replaceEvents(list: Ev[]): Promise<void> {
  events = [...list];
  await set("events", events);
  bump();
}

export function useVersion(): number {
  return useSyncExternalStore(
    (cb) => {
      listeners.add(cb);
      return () => listeners.delete(cb);
    },
    () => version,
  );
}

// ---- treść

let bundle: Bundle | null = null;
export async function loadBundle(): Promise<Bundle> {
  const r = await fetch("./content.json", { cache: "no-cache" });
  bundle = (await r.json()) as Bundle;
  return bundle;
}
export function useBundle(): Bundle {
  if (!bundle) throw new Error("brak treści");
  return bundle;
}

// ---- daty

export function localDay(d: Date | string = new Date()): string {
  const x = typeof d === "string" ? new Date(d) : d;
  return `${x.getFullYear()}-${String(x.getMonth() + 1).padStart(2, "0")}-${String(x.getDate()).padStart(2, "0")}`;
}
export function addDays(iso: string, days: number): Date {
  return new Date(new Date(iso).getTime() + days * 86400000);
}
