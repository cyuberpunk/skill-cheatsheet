import { useT } from "@/i18n";

// Alias untuk /how-it-work. Ada juga aturan 301 di public/_redirects untuk Cloudflare.
export function AliasPage() {
  const { t, to } = useT();
  const target = to("/how-it-work");
  return (
    <main id="main" className="mx-auto grid min-h-[50vh] max-w-[640px] content-center gap-4 px-6 py-16">
      <h1 className="text-[26px] leading-[1.2] font-light md:text-[32px]">{t.alias.title}</h1>
      <p>
        {t.alias.before}{" "}
        <a href={target} className="underline decoration-2 underline-offset-4">
          {target}
        </a>
        {t.alias.after}
      </p>
    </main>
  );
}
