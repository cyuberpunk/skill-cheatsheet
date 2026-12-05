import { useT } from "@/i18n";

export function SkipLink() {
  const { t } = useT();
  return (
    <a
      href="#main"
      className="absolute -top-20 left-4 z-50 rounded-4xl bg-ink px-4 py-2 text-paper no-underline focus:top-3"
    >
      {t.ui.skip}
    </a>
  );
}
