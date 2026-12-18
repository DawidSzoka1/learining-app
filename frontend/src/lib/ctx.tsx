import { createContext, useContext, useEffect, useMemo, useState } from "react";
import { derive, type Derived } from "./derive";
import { getEvents, useBundle, useVersion } from "./store";

const Ctx = createContext<Derived | null>(null);

export function DerivedProvider({ children }: { children: React.ReactNode }) {
  const v = useVersion();
  const b = useBundle();
  const d = useMemo(() => derive(getEvents(), b), [v, b]);
  return <Ctx.Provider value={d}>{children}</Ctx.Provider>;
}

export function useDerived(): Derived {
  const d = useContext(Ctx);
  if (!d) throw new Error("brak stanu");
  return d;
}

export function useRoute(): string[] {
  const [hash, setHash] = useState(location.hash);
  useEffect(() => {
    const f = () => {
      setHash(location.hash);
      window.scrollTo(0, 0);
    };
    window.addEventListener("hashchange", f);
    return () => window.removeEventListener("hashchange", f);
  }, []);
  return hash.replace(/^#\/?/, "").split("/").filter(Boolean).map(decodeURIComponent);
}

export function go(path: string): void {
  location.hash = "#/" + path;
}
