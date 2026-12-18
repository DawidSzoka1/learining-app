import { useMemo, useState } from "react";
import { Icon } from "../components/Icon";
import { ItemView, type Result } from "../components/ItemView";
import { useDerived } from "../lib/ctx";
import { dueCards, GRADE } from "../lib/derive";
import { addEvent, useBundle } from "../lib/store";

export function Review({ mode }: { mode?: string }) {
  const b = useBundle();
  const d = useDerived();
  const cram = mode === "luzem";
  // Kolejka ustalana raz na początku sesji (nie zmienia się po każdej ocenie).
  const [queue] = useState<string[]>(() => {
    if (!cram) return dueCards(d);
    const all = [...d.cards.keys()];
    for (let i = all.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      [all[i], all[j]] = [all[j], all[i]];
    }
    return all.slice(0, 20);
  });
  const [pos, setPos] = useState(0);
  const [res, setRes] = useState<Result | null>(null);
  const [stats, setStats] = useState({ ok: 0, bad: 0 });
  const id = queue[pos];
  const item = id ? b.items[id] : undefined;
  const seed = useMemo(() => String(Date.now()), [pos]); // inna kolejność odpowiedzi przy każdej powtórce

  const grade = (g: number) => {
    if (!cram) addEvent("review", { item: id, grade: g, source: "review" });
    setStats((s) => (g === GRADE.again ? { ...s, bad: s.bad + 1 } : { ...s, ok: s.ok + 1 }));
    setRes(null);
    setPos(pos + 1);
  };

  if (queue.length === 0)
    return (
      <>
        <header className="top">
          <h1>Powtórki</h1>
        </header>
        <section className="card empty">
          <span className="sq">
            <Icon name="check" size={24} />
          </span>
          <h2 style={{ justifyContent: "center" }}>Wszystko powtórzone</h2>
          <p>Na teraz nic nie czeka. Kolejne pytania wrócą w dniu, w którym zaczniesz je zapominać.</p>
          {d.cards.size > 0 ? (
            <>
              <p className="muted">
                Możesz zrobić dodatkowy przegląd 20 losowych pytań. Nie zmienia on harmonogramu (badania pokazują, że
                rozłożenie powtórek w czasie działa lepiej niż powtarzanie wszystkiego naraz).
              </p>
              <a className="btn" href="#/powtorki/luzem">
                Przegląd na luzie
              </a>
            </>
          ) : (
            <p className="muted">Pytania pojawią się tu po pierwszej lekcji.</p>
          )}
        </section>
      </>
    );

  if (!item)
    return (
      <>
        <header className="top">
          <h1>Koniec sesji</h1>
        </header>
        <section className="card empty">
          <span className="sq">
            <Icon name="check" size={24} />
          </span>
          <p>
            Dobrze: <b className="num">{stats.ok}</b> · do poprawy: <b className="num">{stats.bad}</b>
          </p>
          <p className="muted">Pytania „do poprawy” wrócą szybciej. Tak ma być: to one uczą najwięcej.</p>
          <a className="btn primary" href="#/">
            Wróć do „Dziś”
          </a>
        </section>
      </>
    );

  const lesson = b.lessons[item.lesson];
  return (
    <>
      <header className="top">
        <h1>{cram ? "Przegląd" : "Powtórka"}</h1>
        <div className="muted num">
          {pos + 1}/{queue.length}
        </div>
      </header>
      <div className="bar thin">
        <div style={{ width: `${(100 * pos) / queue.length}%` }} />
      </div>
      <section className="card">
        <div className="revmeta">{lesson ? `${b.modules[lesson.module]?.title} · ${lesson.title}` : ""}</div>
        <ItemView key={id + pos} item={item} seed={seed} onResult={setRes} />
      </section>
      {res && (
        <div className="grades">
          {!res.correct ? (
            <button className="primary" onClick={() => grade(GRADE.again)}>
              Dalej (wróci szybko)
            </button>
          ) : (
            <>
              <button onClick={() => grade(GRADE.hard)}>Trudne</button>
              <button className="primary" onClick={() => grade(GRADE.good)}>
                Dobrze
              </button>
              <button onClick={() => grade(GRADE.easy)}>Łatwe</button>
            </>
          )}
        </div>
      )}
    </>
  );
}
