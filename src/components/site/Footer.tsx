import { DotBuddy } from "@/components/site/DotBuddy";
import { GitHubMark } from "@/components/site/GitHub";
import { Brand } from "@/components/site/Header";
import { REPO_URL } from "@/data";
import { useT } from "@/i18n";

export function Footer() {
  const { t } = useT();
  const [before, after] = t.footer.code.split("{link}");
  const label = "github.com/cyuberpunk/skill-cheatsheet";
  return (
    <footer className="mt-16 bg-surface py-10 md:mt-24 md:py-12">
      <div className="mx-auto grid max-w-[1120px] items-center gap-8 px-5 md:grid-cols-[minmax(0,1fr)_auto] md:px-8">
        <div className="grid gap-3">
          <Brand />
          <p className="max-w-[65ch] text-steel">{t.footer.about}</p>
          <p className="text-steel">{t.footer.legal}</p>
          <p className="max-w-[65ch] text-steel">
            {before}
            <a
              href={REPO_URL}
              target="_blank"
              rel="noreferrer"
              data-github="footer"
              className="inline-flex items-center gap-1.5 text-ink underline decoration-2 underline-offset-4"
            >
              <GitHubMark size={16} />
              {label}
            </a>
            {after}
          </p>
        </div>
        <div className="hidden justify-self-end md:block">
          <DotBuddy size="footer" />
        </div>
      </div>
    </footer>
  );
}
