import type { ReactNode } from "react";

// Teks kamus boleh memuat tag sederhana: <m>, <m2> sampai <m5> (stabilo), <b>, <u>, <c> (kode).
// Tidak ada tag bersarang. Hanya string dari kamus lokal yang lewat sini, bukan input pengguna.
const TAG = /<(m|m2|m3|m4|m5|b|u|c)>(.*?)<\/\1>/g;

const MARK_CLASS: Record<string, string | undefined> = {
  m: undefined,
  m2: "m2",
  m3: "m3",
  m4: "m4",
  m5: "m5",
};

export function Rich({ text }: { text: string }): ReactNode {
  const out: ReactNode[] = [];
  let last = 0;
  let i = 0;
  for (const m of text.matchAll(TAG)) {
    const at = m.index ?? 0;
    if (at > last) out.push(text.slice(last, at));
    const tag = m[1];
    const inner = m[2];
    const key = `r${i++}`;
    if (tag === "b") out.push(<b key={key}>{inner}</b>);
    else if (tag === "u") out.push(<u key={key}>{inner}</u>);
    else if (tag === "c") out.push(<code key={key}>{inner}</code>);
    else out.push(<mark key={key} className={MARK_CLASS[tag]}>{inner}</mark>);
    last = at + m[0].length;
  }
  if (last < text.length) out.push(text.slice(last));
  return <>{out}</>;
}

// Versi teks polos untuk atribut dan <title>.
export function plain(text: string): string {
  return text.replace(/<\/?(m|m2|m3|m4|m5|b|u|c)>/g, "");
}
