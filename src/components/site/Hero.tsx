import { CopyCmd } from "@/components/site/CopyCmd";
import { AsciiWave } from "@/components/site/AsciiWave";
import { RepoButton } from "@/components/site/GitHub";
import { buttonVariants } from "@/components/ui/button";
import { NPX_CMD, STATS } from "@/data";
import { RotatingWord } from "@/components/site/RotatingWord";
import { Rich } from "@/i18n/rich";
import { useT } from "@/i18n";

export function Hero() {
  const { t } = useT();
  return (
    <section id="top" className="pt-10 md:pt-16">
      <div className="relative">
        <AsciiWave className="absolute inset-0 [mask-image:linear-gradient(180deg,rgba(0,0,0,0.28),rgba(0,0,0,0.55))] md:[mask-image:linear-gradient(90deg,transparent_0%,rgba(0,0,0,0.16)_34%,rgba(0,0,0,0.7)_62%,#000_100%)]" />
        <div className="relative mx-auto max-w-[1120px] px-5 md:px-8">
          <div>
            <h1 className="max-w-[20ch] text-[32px] leading-[1.15] font-light tracking-[-0.02em] md:text-[44px]">
              <span className="sr-only">{t.hero.titleFull}</span>
              <span aria-hidden="true">
                <Rich text={t.hero.title} />
                <span className="rw-line block whitespace-nowrap">
                  {t.hero.titleIn} <RotatingWord />
                </span>
              </span>
            </h1>
            <p className="mt-5 max-w-[65ch] text-[18px] leading-[1.45] text-steel">
              <Rich text={t.hero.lead} />
            </p>

            <div className="mt-7 max-w-[640px]">
              <div className="flex flex-wrap items-center gap-3" data-hero-cta>
                <a href="#install" data-cta="install" className={buttonVariants({ variant: "default" })}>
                  {t.hero.install}
                </a>
                <RepoButton variant="outline" />
              </div>
              <div className="mt-6">
                <CopyCmd cmd={NPX_CMD} label={t.hero.installLabel} />
              </div>
            </div>
            <p className="mt-3 text-[14px] leading-[1.45] text-steel md:whitespace-nowrap">
              <Rich text={t.hero.note} />
            </p>
          </div>
        </div>
      </div>

      <div className="mx-auto mt-10 max-w-[1120px] px-5 md:px-8 md:mt-12">
        <dl className="m-0 grid grid-cols-2 gap-3 md:grid-cols-4">
          {STATS.map((s, i) => (
            <div
              key={s.key}
              className={`flex flex-col-reverse gap-1 rounded-md px-4 py-3.5 md:px-5 md:py-4 ${["bg-sun", "bg-sky", "bg-mint", "bg-rose"][i]}`}
            >
              <dt className="order-2 text-ink">{t.hero.stats[s.key]}</dt>
              <dd className="m-0 text-[32px] leading-none font-light tabular-nums md:text-[40px]">{s.n}</dd>
            </div>
          ))}
        </dl>
        <p className="mt-3 text-[14px] leading-[1.45] text-steel">{t.hero.statsCaption}</p>
      </div>
    </section>
  );
}
