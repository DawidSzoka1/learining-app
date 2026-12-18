// Wyliczanie stanu z logu zdarzeń: karty FSRS, ukończone lekcje, zadania do powtórki, plan, kursy.

import { DefaultScheduler, Rating } from "ts-fsrs";
import type { Bundle, Ev } from "./types";
import { addDays, localDay } from "./store";

type Scheduler = Awaited<ReturnType<typeof DefaultScheduler>>;
type Card = ReturnType<Scheduler["newCard"]>;
let scheduler: Scheduler | null = null;

export async function initScheduler(): Promise<void> {
  // FSRS z celem 90% zapamiętania (domyślny i zalecany przez autorów FSRS). Bez losowego rozrzutu,
  // żeby telefon i komputer z tego samego logu wyliczały identyczne terminy.
  scheduler = await DefaultScheduler({ desiredRetention: 0.9, enableFuzz: false, maximumInterval: 365 });
}

export const GRADE = { again: Rating.Again, hard: Rating.Hard, good: Rating.Good, easy: Rating.Easy } as const;

export type CardState = { card: Card; reviews: number; lapses: number; due: Date; lastGrade?: number };

export type Derived = {
  lessonsDone: Map<string, string>;
  cards: Map<string, CardState>;
  tasksDone: Map<string, { count: number; last: string; hints: number }>;
  tasksGaveUp: Map<string, string>;
  checks: Map<string, boolean>; // plan i kamienie milowe projektów
  courses: Map<string, string>; // id → planned | active | done
  externalDone: Map<string, string>;
  activeDays: Set<string>;
  reviewsToday: number;
};

export function derive(events: Ev[], b: Bundle): Derived {
  const d: Derived = {
    lessonsDone: new Map(),
    cards: new Map(),
    tasksDone: new Map(),
    tasksGaveUp: new Map(),
    checks: new Map(),
    courses: new Map(),
    externalDone: new Map(),
    activeDays: new Set(),
    reviewsToday: 0,
  };
  const s = scheduler!;
  const today = localDay();
  const sorted = [...events].sort((a, c) => (a.t < c.t ? -1 : a.t > c.t ? 1 : 0));
  const ensure = (itemId: string, t: string): CardState | null => {
    if (!b.items[itemId]) return null; // element usunięty z treści
    let c = d.cards.get(itemId);
    if (!c) {
      const card = s.newCard({ now: new Date(t) });
      c = { card, reviews: 0, lapses: 0, due: new Date(t) };
      d.cards.set(itemId, c);
    }
    return c;
  };
  for (const e of sorted) {
    d.activeDays.add(localDay(e.t));
    switch (e.type) {
      case "review": {
        const c = ensure(e.item as string, e.t);
        if (!c) break;
        const grade = e.grade as number;
        // eslint-disable-next-line @typescript-eslint/no-explicit-any
        const r = s.review({ card: c.card as any, grade: grade as any, now: new Date(e.t) });
        c.card = r.card as unknown as Card;
        c.reviews++;
        if (grade === Rating.Again) c.lapses++;
        c.lastGrade = grade;
        c.due = new Date(r.card.dueAt);
        if (localDay(e.t) === today && e.source === "review") d.reviewsToday++;
        break;
      }
      case "lesson_done": {
        const lid = e.lesson as string;
        d.lessonsDone.set(lid, e.t);
        for (const it of Object.values(b.items)) if (it.lesson === lid && it.mobile) ensure(it.id, e.t);
        break;
      }
      case "task_done": {
        const id = e.task as string;
        const prev = d.tasksDone.get(id);
        d.tasksDone.set(id, { count: (prev?.count ?? 0) + 1, last: e.t, hints: (e.hints as number) ?? 0 });
        d.tasksGaveUp.delete(id);
        break;
      }
      case "gave_up":
        d.tasksGaveUp.set(e.task as string, e.t);
        break;
      case "check":
        d.checks.set(e.key as string, Boolean(e.done));
        break;
      case "course":
        d.courses.set(e.course as string, e.status as string);
        break;
      case "external_done":
        if (e.done === false) d.externalDone.delete(e.url as string);
        else d.externalDone.set(e.url as string, e.t);
        break;
    }
  }
  return d;
}

export function dueCards(d: Derived, now = new Date()): string[] {
  return [...d.cards.entries()]
    .filter(([, c]) => c.due <= now)
    .sort((a, c) => a[1].due.getTime() - c[1].due.getTime())
    .map(([id]) => id);
}

/** Zadania z kodem do ponownego rozwiązania (powtórka po 3 i 7 dniach albo po „poddaję się”). */
export function tasksDue(d: Derived, b: Bundle, now = new Date()): { id: string; due: Date; why: string }[] {
  const out: { id: string; due: Date; why: string }[] = [];
  for (const [id, t] of d.tasksGaveUp) out.push({ id, due: addDays(t, 1), why: "po podejrzeniu rozwiązania" });
  for (const [id, info] of d.tasksDone) {
    const task = b.tasks[id];
    const days = task?.review_after_days ?? [3, 7];
    if (info.count <= days.length) {
      out.push({ id, due: addDays(info.last, days[info.count - 1]), why: `powtórka nr ${info.count}` });
    }
  }
  return out.filter((x) => x.due <= now).sort((a, c) => a.due.getTime() - c.due.getTime());
}

export function streak(d: Derived): number {
  let n = 0;
  const day = new Date();
  if (!d.activeDays.has(localDay(day))) day.setDate(day.getDate() - 1); // dziś jeszcze nic: liczymy od wczoraj
  while (d.activeDays.has(localDay(day))) {
    n++;
    day.setDate(day.getDate() - 1);
  }
  return n;
}

/** Kolejna lekcja: pierwsza nieukończona w kolejności ścieżek, modułów i lekcji, z prerekwizytami. */
export function nextLessons(d: Derived, b: Bundle, trackOrder: string[]): string[] {
  const out: string[] = [];
  for (const tid of trackOrder) {
    const track = b.tracks.find((t) => t.id === tid);
    if (!track) continue;
    for (const mid of track.modules) {
      const m = b.modules[mid];
      const next = m.lessons.find((l) => !d.lessonsDone.has(l));
      if (next) {
        out.push(next);
        break;
      }
    }
  }
  return out;
}

export function moduleProgress(d: Derived, b: Bundle, mid: string): { lessons: number; tasks: number; total: number } {
  const m = b.modules[mid];
  const lessons = m.lessons.filter((l) => d.lessonsDone.has(l)).length;
  const tasks = m.tasks.filter((t) => d.tasksDone.has(t)).length;
  return { lessons, tasks, total: m.lessons.length + m.tasks.length };
}
