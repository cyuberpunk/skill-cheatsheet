import { CopyCmd } from "@/components/site/CopyCmd";
import { RepoButton } from "@/components/site/GitHub";
import { buttonVariants } from "@/components/ui/button";
import { NPX_CMD, STATS } from "@/data";
import { RotatingWord } from "@/components/site/RotatingWord";
import { Rich } from "@/i18n/rich";
import { useT } from "@/i18n";

export function Hero() {
  const { t } = useT();
  return (
    <section id="top" className="pt-12 md:pt-20">
      <div className="mx-auto max-w-[1120px] px-5 md:px-8">
        <p className="mb-5 inline-flex rounded-4xl bg-lilac px-3.5 py-1.5">{t.hero.badge}</p>
        <h1 className="max-w-[20ch] text-[34px] leading-[1.12] font-light tracking-[-0.02em] md:text-[52px]">
          <span className="sr-only">{t.hero.titleFull}</span>
          <span aria-hidden="true">
            <Rich text={t.hero.title} />
            <span className="rw-line block whitespace-nowrap">
              {t.hero.titleIn} <RotatingWord />
            </span>
          </span>
        </h1>
        <p className="mt-6 max-w-[58ch] text-lg text-steel">
          <Rich text={t.hero.lead} />
        </p>

        <div className="mt-8 max-w-[640px]">
          <div className="flex flex-wrap items-center gap-3" data-hero-cta>
            <a href="#install" data-cta="install" className={buttonVariants({ variant: "default" })}>
              {t.hero.install}
            </a>
            <RepoButton variant="outline" />
          </div>
          <div className="mt-6">
            <CopyCmd cmd={NPX_CMD} label={t.hero.installLabel} />
          </div>
          <p className="mt-4 text-steel">
            <Rich text={t.hero.note} />
          </p>
        </div>
      </div>

      <div className="mx-auto mt-12 max-w-[1120px] px-5 md:px-8">
        <dl className="m-0 grid grid-cols-2 gap-3 md:grid-cols-4">
          {STATS.map((s, i) => (
            <div
              key={s.key}
              className={`flex flex-col-reverse gap-1 rounded-md px-5 py-4 ${["bg-sun", "bg-sky", "bg-mint", "bg-rose"][i]}`}
            >
              <dt className="order-2 text-ink">{t.hero.stats[s.key]}</dt>
              <dd className="m-0 text-[34px] leading-none font-light tabular-nums">{s.n}</dd>
            </div>
          ))}
        </dl>
        <p className="mt-3 text-steel">{t.hero.statsCaption}</p>
      </div>
    </section>
  );
}
