import { useState } from "react";
import { Section } from "@/components/site/Section";
import { Tabs, TabsList, TabsTrigger, TabsContent } from "@/components/ui/tabs";
import { FLOW_NEW, FLOW_UPDATE, TONE_BG, type FlowNode } from "@/data";
import { useT } from "@/i18n";
import { Rich } from "@/i18n/rich";

function Arrow() {
  return (
    <svg
      aria-hidden="true"
      viewBox="0 0 28 12"
      className="h-3 w-7 shrink-0 rotate-90 self-center text-ink-2 md:rotate-0"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.5"
    >
      <path d="M0 6h25M20 1l5 5-5 5" />
    </svg>
  );
}

function Diagram({ nodes, label }: { nodes: FlowNode[]; label: string }) {
  const { t } = useT();
  const [sel, setSel] = useState(0);
  const cur = nodes[sel] ?? nodes[0];
  const curText = t.how.flow[cur.id];
  return (
    <div>
      <div role="group" aria-label={label} className="flex flex-col items-stretch gap-1 md:flex-row md:items-stretch md:gap-1">
        {nodes.map((n, i) => (
          <div key={n.id} className="flex flex-1 flex-col items-stretch gap-1 md:flex-row md:gap-1">
            <button
              type="button"
              data-node={n.id}
              aria-pressed={i === sel}
              onClick={() => setSel(i)}
              className={`flex min-h-24 flex-1 flex-col items-start justify-between gap-2 rounded-md border-[1.5px] border-ink-2 p-4 text-left outline-none transition-shadow hover:shadow-card aria-pressed:shadow-card aria-pressed:outline-2 aria-pressed:outline-offset-2 aria-pressed:outline-ink-2 ${TONE_BG[n.tone]}`}
            >
              <span className="text-[18px] leading-[1.35] font-medium">{t.how.flow[n.id].label}</span>
              <span className="text-[14px] leading-[1.45]">{t.how.flow[n.id].brief}</span>
            </button>
            {i < nodes.length - 1 ? <Arrow /> : null}
          </div>
        ))}
      </div>
      <div aria-live="polite" className="mt-6 grid gap-3 rounded-md bg-surface p-5 md:grid-cols-[1fr_auto] md:items-start md:gap-8">
        <div>
          <h3 className="mb-2 text-[18px] leading-[1.35] font-medium">
            {sel + 1}. {curText.label}
          </h3>
          <p className="max-w-[65ch]">{curText.text}</p>
        </div>
        <p className="rounded-md bg-paper px-4 py-3 md:max-w-[260px]">
          <span className="block text-steel">{t.how.output}</span>
          <b>{curText.out}</b>
        </p>
      </div>
    </div>
  );
}

export function Flow() {
  const { t } = useT();
  return (
    <Section id="how" eyebrow={t.how.eyebrow} title={<Rich text={t.how.title} />} lead={t.how.lead}>
      <Tabs defaultValue="new">
        <TabsList aria-label={t.how.modeLabel}>
          <TabsTrigger value="new">{t.how.tabNew}</TabsTrigger>
          <TabsTrigger value="update">{t.how.tabUpdate}</TabsTrigger>
        </TabsList>
        <TabsContent value="new" className="pt-2">
          <Diagram nodes={FLOW_NEW} label={t.how.flowNewLabel} />
        </TabsContent>
        <TabsContent value="update" className="pt-2">
          <Diagram nodes={FLOW_UPDATE} label={t.how.flowUpdateLabel} />
        </TabsContent>
      </Tabs>
    </Section>
  );
}
