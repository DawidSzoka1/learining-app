import { DerivedProvider, useRoute } from "./lib/ctx";
import { Today } from "./pages/Today";
import { Tracks, TrackPage, ModulePage } from "./pages/Learn";
import { LessonPage } from "./pages/Lesson";
import { Review } from "./pages/Review";
import { Practice, TaskPage, ProjectPage } from "./pages/Practice";
import { Courses } from "./pages/Courses";
import { PlanPage } from "./pages/Plan";
import { More, Settings, GuidePage } from "./pages/More";
import { Progress } from "./pages/Progress";
import { CalendarPage } from "./pages/Calendar";
import { Icon } from "./components/Icon";
import { SaveStatus } from "./components/SaveStatus";
import { useDerived } from "./lib/ctx";
import { dueCards } from "./lib/derive";

function Page() {
  const [p, a, b] = useRoute();
  switch (p) {
    case undefined:
      return <Today />;
    case "nauka":
      return a ? <TrackPage id={a} /> : <Tracks />;
    case "modul":
      return <ModulePage id={a} />;
    case "lekcja":
      return <LessonPage id={a} step={b ? Number(b) : 0} />;
    case "powtorki":
      return <Review mode={a} />;
    case "praktyka":
      return <Practice />;
    case "zadanie":
      return <TaskPage id={a} />;
    case "projekt":
      return <ProjectPage id={a} />;
    case "kursy":
      return <Courses />;
    case "plan":
      return <PlanPage />;
    case "wiecej":
      return <More />;
    case "ustawienia":
      return <Settings />;
    case "postep":
      return <Progress />;
    case "kalendarz":
      return <CalendarPage day={a} />;
    case "poradnik":
      return <GuidePage id={a} />;
    default:
      return <Today />;
  }
}

const SIDE: [string, string, string][] = [
  ["", "home", "Dziś"],
  ["nauka", "book", "Nauka"],
  ["powtorki", "repeat", "Powtórki"],
  ["praktyka", "terminal", "Praktyka"],
  ["kalendarz", "calendar", "Kalendarz"],
  ["postep", "chart", "Postęp"],
];
const SIDE2: [string, string, string][] = [
  ["plan", "flag", "Plan do 2028"],
  ["kursy", "cap", "Kursy"],
  ["wiecej", "book", "Poradniki"],
  ["ustawienia", "gear", "Ustawienia"],
];
const OWNER: Record<string, string> = { modul: "nauka", lekcja: "nauka", zadanie: "praktyka", projekt: "praktyka", poradnik: "wiecej" };

function Side() {
  const [p] = useRoute();
  const d = useDerived();
  const due = dueCards(d).length;
  const cur = OWNER[p ?? ""] ?? p ?? "";
  const link = ([k, icon, label]: [string, string, string]) => (
    <a key={k} href={"#/" + k} className={"nav" + (cur === k ? " on" : "")}>
      <Icon name={icon} size={18} />
      {label}
      {k === "powtorki" && due > 0 && <span className="count">{due}</span>}
    </a>
  );
  return (
    <aside className="side">
      <div className="brand">
        <i>N</i> Nauka 2028
      </div>
      {SIDE.map(link)}
      <div className="sep" />
      {SIDE2.map(link)}
      <div className="grow" />
      <SaveStatus compact />
    </aside>
  );
}

function Nav() {
  const [p] = useRoute();
  const d = useDerived();
  const due = dueCards(d).length;
  const tabs: [string, string, string][] = [
    ["", "home", "Dziś"],
    ["nauka", "book", "Nauka"],
    ["powtorki", "repeat", "Powtórki"],
    ["kalendarz", "calendar", "Kalendarz"],
    ["postep", "chart", "Postęp"],
  ];
  const cur = p ?? "";
  const active = (k: string) =>
    k === cur ||
    (k === "nauka" && ["modul", "lekcja", "praktyka", "zadanie", "projekt"].includes(cur)) ||
    (k === "" && ["wiecej", "kursy", "plan", "ustawienia", "poradnik"].includes(cur));
  return (
    <nav className="tabs">
      {tabs.map(([k, icon, label]) => (
        <a key={k} href={"#/" + k} className={active(k) ? "on" : ""}>
          <span className="tab-ic">
            <Icon name={icon} size={21} />
            {k === "powtorki" && due > 0 && <i className="badge">{due > 99 ? "99+" : due}</i>}
          </span>
          {label}
        </a>
      ))}
    </nav>
  );
}

const NARROW = new Set(["lekcja", "powtorki", "zadanie", "projekt", "poradnik", "ustawienia", "wiecej"]);

function Shell() {
  const [p] = useRoute();
  return (
    <div className="shell">
      <Side />
      <main className={NARROW.has(p ?? "") ? "narrow" : p === "kalendarz" ? "cal2" : ""}>
        <Page />
      </main>
      <Nav />
    </div>
  );
}

export function App() {
  return (
    <DerivedProvider>
      <Shell />
    </DerivedProvider>
  );
}
