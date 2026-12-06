import { AsciiWave } from "@/components/site/AsciiWave";
import { GitHubMark } from "@/components/site/GitHub";
import { Brand } from "@/components/site/Header";
import { REPO_URL } from "@/data";
import { useT } from "@/i18n";

export function Footer() {
  const { t } = useT();
  const [before, after] = t.footer.code.split("{link}");
  const label = "github.com/cyuberpunk/skill-cheatsheet";
  return (
    <footer className="relative mt-16 overflow-x-clip bg-surface py-10 md:mt-24 md:py-12">
      <AsciiWave className="absolute inset-0 [mask-image:linear-gradient(180deg,rgba(0,0,0,0.3),rgba(0,0,0,0.55))] md:[mask-image:linear-gradient(90deg,transparent_0%,rgba(0,0,0,0.18)_36%,rgba(0,0,0,0.75)_70%,#000_100%)]" />
      <div className="relative mx-auto max-w-[1120px] px-5 md:px-8">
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
      </div>
    </footer>
  );
}
