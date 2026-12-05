import { Section } from "@/components/site/Section";
import { Accordion, AccordionContent, AccordionItem, AccordionTrigger } from "@/components/ui/accordion";
import { useT } from "@/i18n";
import { Rich } from "@/i18n/rich";

export function Faq() {
  const { t } = useT();
  return (
    <Section id="faq" eyebrow={t.faq.eyebrow} title={<Rich text={t.faq.title} />}>
      <div className="max-w-[820px]">
        <Accordion>
          {t.faq.items.map((f) => (
            <AccordionItem key={f.q} value={f.q}>
              <AccordionTrigger>{f.q}</AccordionTrigger>
              <AccordionContent>
                <p className="max-w-[65ch]">{f.a}</p>
              </AccordionContent>
            </AccordionItem>
          ))}
        </Accordion>
      </div>
    </Section>
  );
}
