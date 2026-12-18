// Interaktywne pytania: quiz, prawda/fałsz, luki, dopasowanie, kolejność, fiszka, znajdź błąd, wynik kodu.

import { useMemo, useState } from "react";
import { Md, shuffle } from "../lib/md";
import type { Item } from "../lib/types";

export type Result = { correct: boolean; selfGraded?: boolean };

function norm(s: string): string {
  return s.toLowerCase().replace(/[`"'„”]/g, "").replace(/\s+/g, " ").trim();
}

function Explain({ item }: { item: Item }) {
  if (!item.explanation) return null;
  return (
    <div className="explain">
      <Md text={item.explanation} />
    </div>
  );
}

function Code({ code }: { code: string }) {
  return (
    <pre className="code">
      <code>{code}</code>
    </pre>
  );
}

export function ItemView({ item, onResult, seed }: { item: Item; onResult: (r: Result) => void; seed: string }) {
  const [done, setDone] = useState<Result | null>(null);
  const finish = (r: Result) => {
    if (done) return;
    setDone(r);
    onResult(r);
  };
  const key = item.id + seed;
  switch (item.type) {
    case "quiz_single":
    case "code_output":
      return <Single item={item} done={done} finish={finish} seed={key} />;
    case "quiz_multi":
      return <Multi item={item} done={done} finish={finish} seed={key} />;
    case "true_false":
      return <TrueFalse item={item} done={done} finish={finish} />;
    case "cloze":
      return <Cloze item={item} done={done} finish={finish} />;
    case "match":
      return <Match item={item} done={done} finish={finish} seed={key} />;
    case "order":
      return <Order item={item} done={done} finish={finish} seed={key} />;
    case "flashcard":
      return <Flash item={item} done={done} finish={finish} />;
    case "find_bug":
      return <FindBug item={item} done={done} finish={finish} />;
  }
}

type P = { item: Item; done: Result | null; finish: (r: Result) => void; seed?: string };

function Verdict({ r }: { r: Result | null }) {
  if (!r || r.selfGraded) return null;
  return <div className={r.correct ? "verdict ok" : "verdict bad"}>{r.correct ? "Dobrze ✓" : "Źle ✗"}</div>;
}

function Single({ item, done, finish, seed }: P) {
  const opts = useMemo(() => {
    const base =
      item.type === "code_output"
        ? [{ text: item.answer as string, correct: true }, ...(item.distractors ?? []).map((t) => ({ text: t, correct: false }))]
        : item.options!;
    return shuffle<{ text: string; correct: boolean; why?: string }>(base, seed!);
  }, [item, seed]);
  const [pick, setPick] = useState<number | null>(null);
  const isCode = item.type === "code_output";
  return (
    <div className="item">
      <div className="q">
        <Md text={item.question ?? ""} />
      </div>
      {item.code && <Code code={item.code} />}
      <div className="opts">
        {opts.map((o, i) => {
          const cls = done ? (o.correct ? "opt right" : pick === i ? "opt wrong" : "opt") : "opt";
          return (
            <button
              key={i}
              className={cls}
              disabled={!!done}
              onClick={() => {
                setPick(i);
                finish({ correct: o.correct });
              }}
            >
              {isCode ? <code className="pre">{o.text}</code> : <Md text={o.text} inline />}
              {done && o.why && (o.correct || pick === i) && (
                <div className="why">
                  <Md text={o.why} inline />
                </div>
              )}
            </button>
          );
        })}
      </div>
      <Verdict r={done} />
      {done && isCode && item.why && (
        <div className="explain">
          <Md text={item.why} />
        </div>
      )}
      {done && <Explain item={item} />}
    </div>
  );
}

function Multi({ item, done, finish, seed }: P) {
  const opts = useMemo(() => shuffle(item.options!, seed!), [item, seed]);
  const [sel, setSel] = useState<Set<number>>(new Set());
  return (
    <div className="item">
      <div className="q">
        <Md text={item.question ?? ""} />
        <div className="hint">Zaznacz wszystkie poprawne.</div>
      </div>
      {item.code && <Code code={item.code} />}
      <div className="opts">
        {opts.map((o, i) => {
          const on = sel.has(i);
          let cls = on ? "opt on" : "opt";
          if (done) cls = o.correct ? (on ? "opt right" : "opt missed") : on ? "opt wrong" : "opt";
          return (
            <button
              key={i}
              className={cls}
              disabled={!!done}
              onClick={() => {
                const n = new Set(sel);
                if (on) n.delete(i);
                else n.add(i);
                setSel(n);
              }}
            >
              <span className="box">{on ? "☑" : "☐"}</span> <Md text={o.text} inline />
              {done && o.why && (
                <div className="why">
                  <Md text={o.why} inline />
                </div>
              )}
            </button>
          );
        })}
      </div>
      {!done && (
        <button className="primary" onClick={() => finish({ correct: opts.every((o, i) => o.correct === sel.has(i)) })}>
          Sprawdź
        </button>
      )}
      <Verdict r={done} />
      {done && <Explain item={item} />}
    </div>
  );
}

function TrueFalse({ item, done, finish }: P) {
  const [pick, setPick] = useState<boolean | null>(null);
  return (
    <div className="item">
      <div className="q">
        <span className="tag">Prawda czy fałsz?</span>
        <Md text={item.statement ?? ""} />
      </div>
      {item.code && <Code code={item.code} />}
      <div className="row">
        {[true, false].map((v) => (
          <button
            key={String(v)}
            disabled={!!done}
            className={done ? (item.answer === v ? "opt right" : pick === v ? "opt wrong" : "opt") : "opt"}
            onClick={() => {
              setPick(v);
              finish({ correct: item.answer === v });
            }}
          >
            {v ? "Prawda" : "Fałsz"}
          </button>
        ))}
      </div>
      <Verdict r={done} />
      {done && (
        <div className="explain">
          <Md text={item.why ?? ""} />
        </div>
      )}
      {done && <Explain item={item} />}
    </div>
  );
}

function Cloze({ item, done, finish }: P) {
  const parts = useMemo(() => {
    const re = /\{\{(c\d+)::(.+?)\}\}/g;
    const out: ({ t: string } | { gap: string; answer: string; idx: number })[] = [];
    let last = 0;
    let m: RegExpExecArray | null;
    let idx = 0;
    while ((m = re.exec(item.text!))) {
      out.push({ t: item.text!.slice(last, m.index) });
      out.push({ gap: m[1], answer: m[2], idx: idx++ });
      last = re.lastIndex;
    }
    out.push({ t: item.text!.slice(last) });
    return out;
  }, [item]);
  const gaps = parts.filter((p): p is { gap: string; answer: string; idx: number } => "gap" in p);
  const [vals, setVals] = useState<string[]>(gaps.map(() => ""));
  const ok = (g: { gap: string; answer: string }, v: string) =>
    [g.answer, ...(item.accept?.[g.gap] ?? [])].some((a) => norm(a) === norm(v));
  return (
    <div className="item">
      <div className="q cloze">
        <span className="tag">Uzupełnij luki</span>
        <p>
          {parts.map((p, i) =>
            "gap" in p ? (
              <span key={i} className="gapwrap">
                <input
                  className={done ? (ok(p, vals[p.idx]) ? "gap right" : "gap wrong") : "gap"}
                  value={vals[p.idx]}
                  disabled={!!done}
                  autoCapitalize="off"
                  autoCorrect="off"
                  spellCheck={false}
                  onChange={(e) => setVals(vals.map((v, j) => (j === p.idx ? e.target.value : v)))}
                />
                {done && !ok(p, vals[p.idx]) && <span className="answer">{p.answer}</span>}
              </span>
            ) : (
              <Md key={i} text={p.t} inline />
            ),
          )}
        </p>
      </div>
      {!done && (
        <button className="primary" onClick={() => finish({ correct: gaps.every((g) => ok(g, vals[g.idx])) })}>
          Sprawdź
        </button>
      )}
      <Verdict r={done} />
      {done && <Explain item={item} />}
    </div>
  );
}

function Match({ item, done, finish, seed }: P) {
  const rights = useMemo(() => shuffle(item.pairs!.map((p) => p.right), seed!), [item, seed]);
  const [sel, setSel] = useState<string[]>(item.pairs!.map(() => ""));
  return (
    <div className="item">
      <div className="q">
        <Md text={item.question ?? "Dopasuj pary"} />
      </div>
      <div className="match">
        {item.pairs!.map((p, i) => (
          <div key={i} className="pair">
            <div className="left">
              <Md text={p.left} inline />
            </div>
            <select
              disabled={!!done}
              value={sel[i]}
              className={done ? (sel[i] === p.right ? "right" : "wrong") : ""}
              onChange={(e) => setSel(sel.map((v, j) => (j === i ? e.target.value : v)))}
            >
              <option value="">wybierz…</option>
              {rights.map((r) => (
                <option key={r} value={r}>
                  {r}
                </option>
              ))}
            </select>
            {done && sel[i] !== p.right && <div className="answer">{p.right}</div>}
          </div>
        ))}
      </div>
      {!done && (
        <button className="primary" disabled={sel.some((s) => !s)} onClick={() => finish({ correct: item.pairs!.every((p, i) => sel[i] === p.right) })}>
          Sprawdź
        </button>
      )}
      <Verdict r={done} />
      {done && <Explain item={item} />}
    </div>
  );
}

function Order({ item, done, finish, seed }: P) {
  const [list, setList] = useState<string[]>(() => {
    let s = shuffle(item.steps!, seed!);
    if (s.every((x, i) => x === item.steps![i])) s = [...s.slice(1), s[0]];
    return s;
  });
  const move = (i: number, d: number) => {
    const j = i + d;
    if (j < 0 || j >= list.length) return;
    const n = [...list];
    [n[i], n[j]] = [n[j], n[i]];
    setList(n);
  };
  return (
    <div className="item">
      <div className="q">
        <Md text={item.question ?? ""} />
        <div className="hint">Ułóż strzałkami od pierwszego do ostatniego.</div>
      </div>
      <ol className="order">
        {list.map((s, i) => (
          <li key={s} className={done ? (s === item.steps![i] ? "right" : "wrong") : ""}>
            <span className="otext">
              <Md text={s} inline />
            </span>
            {!done && (
              <span className="arrows">
                <button onClick={() => move(i, -1)} aria-label="wyżej">
                  ↑
                </button>
                <button onClick={() => move(i, 1)} aria-label="niżej">
                  ↓
                </button>
              </span>
            )}
          </li>
        ))}
      </ol>
      {!done && (
        <button className="primary" onClick={() => finish({ correct: list.every((s, i) => s === item.steps![i]) })}>
          Sprawdź
        </button>
      )}
      <Verdict r={done} />
      {done && list.some((s, i) => s !== item.steps![i]) && (
        <div className="explain">
          <b>Poprawna kolejność:</b>
          <ol>
            {item.steps!.map((s) => (
              <li key={s}>
                <Md text={s} inline />
              </li>
            ))}
          </ol>
        </div>
      )}
      {done && <Explain item={item} />}
    </div>
  );
}

function Flash({ item, done, finish }: P) {
  const [shown, setShown] = useState(false);
  return (
    <div className="item">
      <div className="q">
        <span className="tag">Fiszka: odpowiedz w myślach</span>
        <Md text={item.front ?? ""} />
      </div>
      {!shown ? (
        <button className="primary" onClick={() => setShown(true)}>
          Pokaż odpowiedź
        </button>
      ) : (
        <>
          <div className="cardback">
            <Md text={item.back ?? ""} />
          </div>
          {!done && (
            <div className="row">
              <button className="opt wrong" onClick={() => finish({ correct: false, selfGraded: true })}>
                Nie wiedziałem
              </button>
              <button className="opt right" onClick={() => finish({ correct: true, selfGraded: true })}>
                Wiedziałem
              </button>
            </div>
          )}
        </>
      )}
      {done && <Explain item={item} />}
    </div>
  );
}

function FindBug({ item, done, finish }: P) {
  const lines = item.code!.replace(/\n$/, "").split("\n");
  const [sel, setSel] = useState<Set<number>>(new Set());
  const bugs = new Set(item.bug_lines);
  return (
    <div className="item">
      <div className="q">
        <Md text={item.question ?? "W której linii jest błąd?"} />
        <div className="hint">Dotknij linii z błędem{bugs.size > 1 ? " (jest ich kilka)" : ""}.</div>
      </div>
      <div className="bugcode">
        {lines.map((l, i) => {
          const n = i + 1;
          const on = sel.has(n);
          let cls = on ? "line on" : "line";
          if (done) cls = bugs.has(n) ? (on ? "line right" : "line missed") : on ? "line wrong" : "line";
          return (
            <button
              key={i}
              className={cls}
              disabled={!!done}
              onClick={() => {
                const s = new Set(sel);
                if (on) s.delete(n);
                else s.add(n);
                setSel(s);
              }}
            >
              <span className="ln">{n}</span>
              <code>{l || " "}</code>
            </button>
          );
        })}
      </div>
      {!done && (
        <button
          className="primary"
          disabled={sel.size === 0}
          onClick={() => finish({ correct: sel.size === bugs.size && [...sel].every((n) => bugs.has(n)) })}
        >
          Sprawdź
        </button>
      )}
      <Verdict r={done} />
      {done && (
        <div className="explain">
          <div>
            <b>Poprawka:</b> <code className="pre">{item.fix}</code>
          </div>
          <Md text={item.why ?? ""} />
        </div>
      )}
      {done && <Explain item={item} />}
    </div>
  );
}
