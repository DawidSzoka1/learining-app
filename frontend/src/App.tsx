import { DerivedProvider, useRoute } from "./lib/ctx";
import { Today } from "./pages/Today";
import { Tracks, TrackPage, ModulePage } from "./pages/Learn";
import { LessonPage } from "./pages/Lesson";
import { Review } from "./pages/Review";
import { Practice, TaskPage, ProjectPage } from "./pages/Practice";
import { Courses } from "./pages/Courses";
import { PlanPage } from "./pages/Plan";
import { More, Settings, GuidePage, Stats } from "./pages/More";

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
      return <Stats />;
    case "poradnik":
      return <GuidePage id={a} />;
    default:
      return <Today />;
  }
}

function Nav() {
  const [p] = useRoute();
  const tabs: [string, string, string][] = [
    ["", "🏠", "Dziś"],
    ["nauka", "📚", "Nauka"],
    ["powtorki", "🔁", "Powtórki"],
    ["praktyka", "💻", "Praktyka"],
    ["wiecej", "☰", "Więcej"],
  ];
  const active = (k: string) =>
    k === (p ?? "") ||
    (k === "nauka" && ["modul", "lekcja"].includes(p ?? "")) ||
    (k === "praktyka" && ["zadanie", "projekt"].includes(p ?? "")) ||
    (k === "wiecej" && ["kursy", "plan", "ustawienia", "postep", "poradnik"].includes(p ?? ""));
  return (
    <nav className="tabs">
      {tabs.map(([k, icon, label]) => (
        <a key={k} href={"#/" + k} className={active(k) ? "on" : ""}>
          <span>{icon}</span>
          {label}
        </a>
      ))}
    </nav>
  );
}

export function App() {
  return (
    <DerivedProvider>
      <main>
        <Page />
      </main>
      <Nav />
    </DerivedProvider>
  );
}
