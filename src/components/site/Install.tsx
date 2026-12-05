import { CopyCmd } from "@/components/site/CopyCmd";
import { Section } from "@/components/site/Section";
import { Tabs, TabsList, TabsTrigger, TabsContent } from "@/components/ui/tabs";
import { INSTALL_CMDS, INSTALL_KEYS, PROMPT_REPO } from "@/data";
import { useT } from "@/i18n";
import { Rich } from "@/i18n/rich";

export function Install() {
  const { t } = useT();
  return (
    <Section id="install" eyebrow={t.install.eyebrow} title={<Rich text={t.install.title} />} lead={t.install.lead}>
      <div className="grid gap-8 lg:grid-cols-[1.3fr_1fr]">
        <Tabs defaultValue="plugin" className="rounded-md bg-paper p-5 shadow-card md:p-6">
          <TabsList aria-label={t.install.tabsLabel}>
            {INSTALL_KEYS.map((k) => (
              <TabsTrigger key={k} value={k}>
                {t.install.methods[k].title}
              </TabsTrigger>
            ))}
          </TabsList>
          {INSTALL_KEYS.map((k) => (
            <TabsContent key={k} value={k} className="grid gap-4 pt-2">
              {INSTALL_CMDS[k].map((cmd, i) => (
                <CopyCmd key={cmd} cmd={cmd} label={t.install.methods[k].steps[i]} iconOnly outlined />
              ))}
              <p className="text-steel">{t.install.methods[k].note}</p>
            </TabsContent>
          ))}
        </Tabs>

        <div className="grid content-start gap-4 rounded-xl border-[1.5px] border-ink-2 bg-surface p-5 md:p-6 [&_code]:bg-paper">
          <h3 className="text-[18px] leading-[1.35] font-medium">{t.install.askTitle}</h3>
          <CopyCmd cmd={t.install.prompt.replace("{url}", PROMPT_REPO)} onSurface iconOnly />
          <p>
            <Rich text={t.install.askText} />
          </p>
          <p className="text-steel">
            <Rich text={t.install.askNeeds} />
          </p>
        </div>
      </div>
    </Section>
  );
}
