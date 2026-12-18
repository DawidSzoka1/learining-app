import "@fontsource/ibm-plex-sans/latin-400.css";
import "@fontsource/ibm-plex-sans/latin-ext-400.css";
import "@fontsource/ibm-plex-sans/latin-500.css";
import "@fontsource/ibm-plex-sans/latin-ext-500.css";
import "@fontsource/ibm-plex-sans/latin-600.css";
import "@fontsource/ibm-plex-sans/latin-ext-600.css";
import "@fontsource/ibm-plex-mono/latin-400.css";
import "@fontsource/ibm-plex-mono/latin-ext-400.css";
import "@fontsource/ibm-plex-mono/latin-500.css";
import "@fontsource/ibm-plex-mono/latin-ext-500.css";
import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { App } from "./App";
import { initScheduler } from "./lib/derive";
import { initStore, loadBundle, onEventAdded } from "./lib/store";
import { scheduleSync, syncNow } from "./lib/sync";
import "./styles.css";

async function boot() {
  const root = createRoot(document.getElementById("root")!);
  try {
    await Promise.all([initStore(), loadBundle(), initScheduler()]);
  } catch (e) {
    root.render(<p style={{ padding: 16 }}>Nie udało się wczytać treści: {String(e)}</p>);
    return;
  }
  onEventAdded(scheduleSync);
  root.render(
    <StrictMode>
      <App />
    </StrictMode>,
  );
  void syncNow();
  window.addEventListener("online", () => void syncNow());
  document.addEventListener("visibilitychange", () => {
    if (document.visibilityState === "visible") void syncNow();
  });
}
void boot();
