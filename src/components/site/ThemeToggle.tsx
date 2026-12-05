import { Moon, Sun } from "reicon-react";
import { useLayoutEffect, useState } from "react";
import { useT } from "@/i18n";
import { applyTheme, persistTheme, readTheme, type Theme } from "@/lib/theme";

export function ThemeToggle() {
  const { t } = useT();
  const [theme, setTheme] = useState<Theme | null>(null);

  useLayoutEffect(() => {
    const current = readTheme();
    applyTheme(current);
    setTheme(current);
    const media = window.matchMedia("(prefers-color-scheme: dark)");
    const onChange = () => {
      try {
        const stored = localStorage.getItem("theme");
        if (stored === "light" || stored === "dark") return;
      } catch {
        return;
      }
      const next: Theme = media.matches ? "dark" : "light";
      applyTheme(next);
      setTheme(next);
    };
    media.addEventListener("change", onChange);
    return () => media.removeEventListener("change", onChange);
  }, []);

  const label =
    theme === "dark" ? t.ui.themeToLight : theme === "light" ? t.ui.themeToDark : t.ui.themeToggle;

  return (
    <button
      type="button"
      data-theme-toggle
      aria-label={label}
      title={label}
      onClick={() => {
        const next: Theme = theme === "dark" ? "light" : "dark";
        persistTheme(next);
        setTheme(next);
      }}
      className="flex size-10 shrink-0 items-center justify-center rounded-4xl text-ink hover:bg-surface"
    >
      <Sun size={18} aria-hidden="true" className="hidden dark:block" />
      <Moon size={18} aria-hidden="true" className="block dark:hidden" />
    </button>
  );
}
