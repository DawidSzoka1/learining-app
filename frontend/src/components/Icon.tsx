// Proste ikony SVG (styl obrysowy, 24×24), bez zewnętrznych bibliotek.
const P: Record<string, string> = {
  home: "M3 10.5 12 3l9 7.5V20a1 1 0 0 1-1 1h-5v-6H9v6H4a1 1 0 0 1-1-1z",
  book: "M4 4.5A2.5 2.5 0 0 1 6.5 2H20v17H6.5A2.5 2.5 0 0 0 4 21.5zM4 21.5A2.5 2.5 0 0 1 6.5 19H20",
  repeat: "M17 2l4 4-4 4M3 11v-1a4 4 0 0 1 4-4h14M7 22l-4-4 4-4M21 13v1a4 4 0 0 1-4 4H3",
  calendar: "M8 2v4M16 2v4M3 9h18M5 4h14a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2z",
  chart: "M3 3v18h18M7 15l4-4 3 3 6-7",
  laptop: "M4 5h16v10H4zM2 19h20",
  menu: "M4 6h16M4 12h16M4 18h16",
  flame: "M12 22c4 0 7-2.7 7-7 0-3-2-5.5-3.5-7-.3 2-1.5 3-2.5 3 0-3-1.5-6-4-8 0 3-2 5-3.5 7S5 13 5 15c0 4.3 3 7 7 7z",
  check: "M5 12.5l4.5 4.5L19 7",
  clock: "M12 7v5l3 2M12 21a9 9 0 1 1 0-18 9 9 0 0 1 0 18z",
  cloud: "M7 18h10a4 4 0 0 0 .5-7.97A6 6 0 0 0 6 9.5 4.25 4.25 0 0 0 7 18z",
  phone: "M8 2h8a2 2 0 0 1 2 2v16a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2zM11 18h2",
  trophy: "M8 21h8M12 17v4M7 4h10v5a5 5 0 0 1-10 0zM17 5h3v2a3 3 0 0 1-3 3M7 5H4v2a3 3 0 0 0 3 3",
  target: "M12 21a9 9 0 1 1 0-18 9 9 0 0 1 0 18zM12 16a4 4 0 1 1 0-8 4 4 0 0 1 0 8zM12 12h.01",
  right: "M9 6l6 6-6 6",
  left: "M15 6l-6 6 6 6",
  cap: "M2 9l10-5 10 5-10 5zM6 11v5c3 2 9 2 12 0v-5",
  gear: "M12 15a3 3 0 1 0 0-6 3 3 0 0 0 0 6zM19.4 15a1.7 1.7 0 0 0 .3 1.8l.1.1a2 2 0 1 1-2.8 2.8l-.1-.1a1.7 1.7 0 0 0-1.8-.3 1.7 1.7 0 0 0-1 1.5V21a2 2 0 1 1-4 0v-.1a1.7 1.7 0 0 0-1.1-1.5 1.7 1.7 0 0 0-1.8.3l-.1.1a2 2 0 1 1-2.8-2.8l.1-.1a1.7 1.7 0 0 0 .3-1.8 1.7 1.7 0 0 0-1.5-1H3a2 2 0 1 1 0-4h.1a1.7 1.7 0 0 0 1.5-1.1 1.7 1.7 0 0 0-.3-1.8l-.1-.1a2 2 0 1 1 2.8-2.8l.1.1a1.7 1.7 0 0 0 1.8.3H9a1.7 1.7 0 0 0 1-1.5V3a2 2 0 1 1 4 0v.1a1.7 1.7 0 0 0 1 1.5 1.7 1.7 0 0 0 1.8-.3l.1-.1a2 2 0 1 1 2.8 2.8l-.1.1a1.7 1.7 0 0 0-.3 1.8V9a1.7 1.7 0 0 0 1.5 1H21a2 2 0 1 1 0 4h-.1a1.7 1.7 0 0 0-1.5 1z",
  flag: "M4 22V4M4 4h13l-2 4 2 4H4",
  code: "M8 8l-4 4 4 4M16 8l4 4-4 4M14 4l-4 16",
  download: "M12 3v12M7 10l5 5 5-5M5 21h14",
  terminal: "M4 5h16a1 1 0 0 1 1 1v12a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1V6a1 1 0 0 1 1-1zM7 10l3 2.5L7 15M13 15h4",
  layers: "M12 3l9 5-9 5-9-5zM3 13l9 5 9-5M3 17.5l9 5 9-5",
  chat: "M21 12a8 8 0 0 1-11.6 7.1L4 20l1-4.6A8 8 0 1 1 21 12z",
  lock: "M6 11h12v9H6zM8.5 11V8a3.5 3.5 0 0 1 7 0v3",
  external: "M14 4h6v6M20 4l-9 9M18 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h5",
  compass: "M12 21a9 9 0 1 1 0-18 9 9 0 0 1 0 18zM15.5 8.5l-2 5-5 2 2-5z",
  braces: "M8 4c-2 0-3 1-3 3v2c0 1.5-1 2.5-2 3 1 .5 2 1.500 2 3v2c0 2 1 3 3 3M16 4c2 0 3 1 3 3v2c0 1.5 1 2.500 2 3-1 .5-2 1.500-2 3v2c0 2-1 3-3 3",
  alert: "M12 9v4M12 17h.01M10.3 3.9 1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0z",
};

export function Icon({ name, size = 20, className }: { name: string; size?: number; className?: string }) {
  return (
    <svg
      className={"ico " + (className ?? "")}
      width={size}
      height={size}
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth={1.75}
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden
    >
      <path d={P[name] ?? P.target} />
    </svg>
  );
}

/** Pierścień postępu. value/total; środek: dowolna treść. */
export function Ring({
  value,
  total,
  size = 64,
  stroke = 7,
  color = "var(--accent)",
  children,
}: {
  value: number;
  total: number;
  size?: number;
  stroke?: number;
  color?: string;
  children?: React.ReactNode;
}) {
  const r = (size - stroke) / 2;
  const c = 2 * Math.PI * r;
  const pct = total > 0 ? Math.min(1, value / total) : 0;
  return (
    <div className="ring" style={{ width: size, height: size }}>
      <svg width={size} height={size}>
        <circle cx={size / 2} cy={size / 2} r={r} stroke="var(--track)" strokeWidth={stroke} fill="none" />
        {pct > 0 && <circle
          cx={size / 2}
          cy={size / 2}
          r={r}
          stroke={color}
          strokeWidth={stroke}
          fill="none"
          strokeLinecap="round"
          strokeDasharray={`${c * pct} ${c}`}
          transform={`rotate(-90 ${size / 2} ${size / 2})`}
        />}
      </svg>
      <div className="ring-c">{children}</div>
    </div>
  );
}

/** Kolory ścieżek (spójne w całej aplikacji). */
export const TRACK_ICON: Record<string, string> = {
  start: "compass",
  algorithms: "code",
  cs: "terminal",
  devops: "cloud",
  python: "braces",
  "system-design": "layers",
  interview: "chat",
};
export const trackIcon = (id: string) => TRACK_ICON[id] ?? "book";

export const TRACK_COLOR: Record<string, string> = {
  start: "#0f8f83",
  algorithms: "#1f4fd8",
  cs: "#b7791f",
  devops: "#0e7fb8",
  python: "#2f8f4e",
  "system-design": "#b8438a",
  interview: "#7a55c7",
};
export const trackColor = (id: string) => TRACK_COLOR[id] ?? "#64748b";

/** Kwadrat z ikoną ścieżki w jej kolorze. */
export function TrackSq({ id, size = 36 }: { id: string; size?: number }) {
  const c = trackColor(id);
  return (
    <span className="sq" style={{ width: size, height: size, color: c, background: `color-mix(in srgb, ${c} 13%, transparent)` }}>
      <Icon name={trackIcon(id)} size={Math.round(size * 0.52)} />
    </span>
  );
}

/** Kółko stanu: puste, częściowe albo zrobione. */
export function St({ done, part }: { done?: boolean; part?: number }) {
  if (done)
    return (
      <span className="st done">
        <Icon name="check" size={13} />
      </span>
    );
  if (part && part > 0) return <span className="st part" style={{ ["--p" as string]: `${Math.round(part * 100)}%` }} />;
  return <span className="st" />;
}
