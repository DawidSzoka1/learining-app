import { marked } from "marked";
import { useMemo } from "react";

marked.setOptions({ gfm: true, breaks: false });

// Treść pochodzi z własnego repozytorium (zwalidowana przy budowaniu), więc renderujemy HTML bez sanitizacji.
export function Md({ text, inline = false }: { text: string; inline?: boolean }) {
  const html = useMemo(
    () => (inline ? (marked.parseInline(text, { async: false }) as string) : (marked.parse(text, { async: false }) as string)),
    [text, inline],
  );
  return inline ? <span className="md" dangerouslySetInnerHTML={{ __html: html }} /> : <div className="md" dangerouslySetInnerHTML={{ __html: html }} />;
}

export function shuffle<T>(arr: T[], seed: string): T[] {
  // deterministyczne tasowanie na podstawie id: ta sama kolejność przy ponownym renderze
  let h = 2166136261;
  for (const ch of seed) h = Math.imul(h ^ ch.charCodeAt(0), 16777619);
  const a = [...arr];
  for (let i = a.length - 1; i > 0; i--) {
    h = Math.imul(h ^ (h >>> 13), 1274126177);
    const j = Math.abs(h) % (i + 1);
    [a[i], a[j]] = [a[j], a[i]];
  }
  return a;
}
