import { Brand } from "@/components/site/Header";
import { buttonVariants } from "@/components/ui/button";
import { dicts } from "@/i18n";
import { Rich } from "@/i18n/rich";

// Satu 404.html melayani semua path yang tidak ada, jadi halaman ini memuat dua bahasa.
export function NotFound() {
  const en = dicts.en.notFound;
  const id = dicts.id.notFound;
  return (
    <main className="mx-auto grid min-h-screen max-w-[640px] content-center gap-8 px-6 py-16">
      <a href="/" className="no-underline">
        <Brand />
      </a>
      <section lang="en" className="grid gap-4">
        <h1 className="text-[32px] leading-[1.15] font-light tracking-[-0.02em] md:text-[44px]">
          <Rich text={en.title} />
        </h1>
        <p className="text-steel">{en.text}</p>
        <div>
          <a href="/" className={buttonVariants({ variant: "default" })}>
            {en.home}
          </a>
        </div>
      </section>
      <section lang="id" className="grid gap-4 border-t border-surface pt-8">
        <h2 className="text-[26px] leading-[1.2] font-light tracking-[-0.015em]">
          <Rich text={id.title} />
        </h2>
        <p className="text-steel">{id.text}</p>
        <div>
          <a href="/id" className={buttonVariants({ variant: "outline" })}>
            {id.home}
          </a>
        </div>
      </section>
    </main>
  );
}
