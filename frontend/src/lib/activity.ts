// Statystyki dzienne z logu zdarzeń: do kalendarza, wykresów i strony postępu.
import type { Ev } from "./types";
import type { Derived } from "./derive";
import { GRADE } from "./derive";
import { localDay } from "./store";

export type DayStat = {
  reviews: number;
  correct: number;
  lessons: string[];
  tasks: string[];
  checks: number;
  external: number;
  minutes: number; // przybliżenie: liczba minut z jakąkolwiek aktywnością
};

export function dayStats(events: Ev[]): Map<string, DayStat> {
  const m = new Map<string, DayStat>();
  const minuteSets = new Map<string, Set<string>>();
  for (const e of events) {
    const day = localDay(e.t);
    let s = m.get(day);
    if (!s) {
      s = { reviews: 0, correct: 0, lessons: [], tasks: [], checks: 0, external: 0, minutes: 0 };
      m.set(day, s);
      minuteSets.set(day, new Set());
    }
    const d = new Date(e.t);
    minuteSets.get(day)!.add(`${d.getHours()}:${d.getMinutes()}`);
    switch (e.type) {
      case "review":
        s.reviews++;
        if (e.grade !== GRADE.again) s.correct++;
        break;
      case "lesson_done":
        s.lessons.push(e.lesson as string);
        break;
      case "task_done":
        s.tasks.push(e.task as string);
        break;
      case "check":
        if (e.done) s.checks++;
        break;
      case "external_done":
        if (e.done !== false) s.external++;
        break;
    }
  }
  for (const [day, set] of minuteSets) m.get(day)!.minutes = set.size;
  return m;
}

/** Poziom aktywności dnia 0–4 do mapy cieplnej. */
export function level(s?: DayStat): number {
  if (!s) return 0;
  const pts = s.reviews + 10 * s.lessons.length + 15 * s.tasks.length + 2 * s.checks + 5 * s.external;
  return pts === 0 ? 0 : pts < 10 ? 1 : pts < 25 ? 2 : pts < 50 ? 3 : 4;
}

/** Ile powtórek przypada na każdy z najbliższych dni (zaległe liczone na dziś). */
export function forecast(d: Derived, days = 42): Map<string, number> {
  const out = new Map<string, number>();
  const today = localDay();
  const end = new Date();
  end.setDate(end.getDate() + days);
  for (const c of d.cards.values()) {
    if (c.due > end) continue;
    const k = c.due <= new Date() ? today : localDay(c.due);
    out.set(k, (out.get(k) ?? 0) + 1);
  }
  return out;
}

export function addDaysLocal(day: string, n: number): string {
  const [y, mo, da] = day.split("-").map(Number);
  const x = new Date(y, mo - 1, da + n);
  return localDay(x);
}

/** Poniedziałek tygodnia, w którym leży dzień. */
export function weekStart(day: string): string {
  const [y, mo, da] = day.split("-").map(Number);
  const x = new Date(y, mo - 1, da);
  const dow = (x.getDay() + 6) % 7;
  return addDaysLocal(day, -dow);
}

export const MONTHS = ["styczeń", "luty", "marzec", "kwiecień", "maj", "czerwiec", "lipiec", "sierpień", "wrzesień",
  "październik", "listopad", "grudzień"];
export const MONTHS_GEN = ["stycznia", "lutego", "marca", "kwietnia", "maja", "czerwca", "lipca", "sierpnia", "września",
  "października", "listopada", "grudnia"];
export const WD = ["Pn", "Wt", "Śr", "Cz", "Pt", "So", "Nd"];
export const WD_FULL = ["poniedziałek", "wtorek", "środa", "czwartek", "piątek", "sobota", "niedziela"];

export function daysBetween(a: string, b: string): number {
  const [y1, m1, d1] = a.split("-").map(Number);
  const [y2, m2, d2] = b.split("-").map(Number);
  return Math.round((Date.UTC(y2, m2 - 1, d2) - Date.UTC(y1, m1 - 1, d1)) / 86400000);
}
