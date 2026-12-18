// Typy paczki treści (generowanej przez `learn content build`, patrz cli/learn_cli/content.py).

export type Option = { text: string; correct: boolean; why?: string };

export type Item = {
  id: string;
  type:
    | "quiz_single"
    | "quiz_multi"
    | "true_false"
    | "cloze"
    | "match"
    | "order"
    | "flashcard"
    | "find_bug"
    | "code_output";
  lesson: string;
  explanation?: string;
  difficulty: number;
  tags: string[];
  mobile: boolean;
  question?: string;
  code?: string;
  language?: string;
  options?: Option[];
  statement?: string;
  answer?: boolean | string;
  why?: string;
  text?: string;
  accept?: Record<string, string[]>;
  pairs?: { left: string; right: string }[];
  steps?: string[];
  front?: string;
  back?: string;
  bug_lines?: number[];
  fix?: string;
  distractors?: string[];
};

export type Block =
  | { kind: "md"; md: string }
  | { kind: "item"; id: string }
  | { kind: "task"; id: string };

export type Lesson = {
  id: string;
  module: string;
  title: string;
  estimated_minutes: number;
  objectives: string[];
  intro: Block[];
  steps: { title: string; blocks: Block[] }[];
  tasks: string[];
  sources?: Resource[];
};

export type Resource = { title: string; url: string; kind: string; free: boolean; note?: string };
export type External = { title: string; url: string; site: string; difficulty: string; note?: string };

export type Module = {
  id: string;
  title: string;
  track: string;
  order: number;
  description: string;
  prerequisites: string[];
  estimated_hours: number;
  resources: Resource[];
  external: External[];
  lessons: string[];
  tasks: string[];
};

export type Task = {
  id: string;
  title: string;
  difficulty: string;
  pattern?: string;
  entrypoints: string[];
  complexity: Record<string, string>;
  hints: string[];
  review_after_days: number[];
  statement: string;
  lesson: string;
  module: string;
};

export type Project = {
  id: string;
  title: string;
  kind: "algo" | "portfolio" | "build";
  level: string;
  after_modules: string[];
  estimated_hours: number;
  summary: string;
  statement: string;
  milestones: { id: string; text: string; hint?: string }[];
  hints: string[];
  techniques_revealed: string[];
};

export type Course = {
  id: string;
  title: string;
  provider: string;
  url: string;
  area: string;
  certificate: "free" | "paid" | "none";
  certificate_note: string;
  hours: string;
  level: string;
  when: string;
  why: string;
  verified: string;
  priority: "core" | "optional";
};

export type PlanGoal = { id: string; text: string; ref?: string };
export type PlanWeek = { start: string; label?: string; items: PlanGoal[] };
export type PlanMonth = {
  id: string; // YYYY-MM
  title: string;
  focus: string;
  light?: boolean;
  goals: PlanGoal[];
  weeks?: PlanWeek[];
  counter?: number;
};
export type Plan = {
  title?: string;
  end?: string;
  rhythm?: { day: string; what: string }[];
  months?: PlanMonth[];
  milestones?: { date: string; text: string }[];
};

export type Track = { id: string; title: string; description: string; icon: string; modules: string[] };
export type Guide = { id: string; title: string; md: string };

export type Bundle = {
  format: number;
  tracks: Track[];
  modules: Record<string, Module>;
  lessons: Record<string, Lesson>;
  items: Record<string, Item>;
  tasks: Record<string, Task>;
  projects: Record<string, Project>;
  courses: Course[];
  plan: Plan;
  guides: Guide[];
};

// ---- zdarzenia (wspólny format z cli/learn_cli/progress.py)

export type Ev = { id: string; t: string; dev: string; type: string; [k: string]: unknown };
