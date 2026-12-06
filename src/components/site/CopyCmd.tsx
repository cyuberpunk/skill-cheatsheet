import { useRef, useState } from "react";
import { Check, Copy } from "reicon-react";
import { Button } from "@/components/ui/button";
import { useT } from "@/i18n";

async function writeClipboard(text: string) {
  try {
    await navigator.clipboard.writeText(text);
    return;
  } catch {
    const ta = document.createElement("textarea");
    ta.value = text;
    ta.setAttribute("readonly", "");
    ta.style.position = "fixed";
    ta.style.opacity = "0";
    document.body.appendChild(ta);
    ta.select();
    document.execCommand("copy");
    document.body.removeChild(ta);
  }
}

export function CopyCmd({
  cmd,
  label,
  onSurface = false,
  iconOnly = false,
  outlined = false,
}: {
  cmd: string;
  label?: string;
  onSurface?: boolean;
  iconOnly?: boolean;
  outlined?: boolean;
}) {
  const { t } = useT();
  const [done, setDone] = useState(false);
  const timer = useRef<ReturnType<typeof setTimeout> | null>(null);

  async function copy() {
    await writeClipboard(cmd);
    setDone(true);
    if (timer.current) clearTimeout(timer.current);
    timer.current = setTimeout(() => setDone(false), 1800);
  }

  return (
    <div className={outlined ? "grid gap-2 rounded-xl border-[1.5px] border-ink-2 p-4" : "grid gap-2"}>
      {label ? <span className="text-steel">{label}</span> : null}
      <div className="flex flex-col items-start gap-2 sm:flex-row sm:items-center">
        <pre
          data-cmd
          className={`m-0 w-full min-w-0 flex-1 overflow-x-auto rounded-md ${onSurface ? "bg-paper" : "bg-surface"} px-4 py-3 text-[14px] leading-[1.5] whitespace-pre-wrap break-words`}
        >
          {cmd}
        </pre>
        <Button
          type="button"
          variant="outline"
          size={iconOnly ? "icon" : "sm"}
          data-copy
          onClick={copy}
          aria-label={done ? t.ui.copied : t.ui.copy}
          className={iconOnly ? "size-11 min-h-11 rounded-full" : "min-h-12 rounded-md sm:self-stretch"}
        >
          {done ? <Check size={16} aria-hidden="true" /> : <Copy size={16} aria-hidden="true" />}
          {iconOnly ? null : <span>{done ? t.ui.copied : t.ui.copy}</span>}
        </Button>
      </div>
      <span className="sr-only" role="status">
        {done ? t.ui.copiedStatus : ""}
      </span>
    </div>
  );
}
