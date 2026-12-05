import { GitHubMark } from "@/components/site/GitHub";
import { Brand } from "@/components/site/Header";
import { REPO_URL } from "@/data";
import { useT } from "@/i18n";

export function Footer() {
  const { t } = useT();
  const [before, after] = t.footer.code.split("{link}");
  const label = "github.com/cyuberpunk/skill-cheatsheet";
  return (
    <footer className="mt-24 bg-surface py-12 md:mt-32">
      <div className="mx-auto grid max-w-[1120px] gap-6 px-5 md:grid-cols-[1fr_auto] md:px-8">
        <div className="grid gap-3">
          <Brand />
          <p className="max-w-[60ch] text-steel">{t.footer.about}</p>
          <p className="flex max-w-[60ch] flex-wrap items-center gap-x-1.5 text-steel">
            <span>{before}</span>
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
            <span>{after}</span>
          </p>
        </div>
        <p className="text-steel md:max-w-[300px] md:text-right">{t.footer.built}</p>
      </div>
    </footer>
  );
}
