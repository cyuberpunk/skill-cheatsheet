import { useEffect, useRef, useState } from "react";
import { AnimatePresence, motion, useReducedMotion } from "motion/react";
import { HERO_WORDS } from "@/data";

const INTERVAL_MS = 2200;
const SPRING = { type: "spring", stiffness: 230, damping: 27, mass: 0.9 } as const;

// The language word at the end of the hero headline. It is decorative: the h1 carries a stable sentence for
// assistive tech, and this whole element is aria-hidden with aria-live off.
// Layout: every word stacks in one inline-grid cell, the box width follows the current word through a CSS
// transition, and widths come from an invisible ruler that holds all words in their own fonts.
export function RotatingWord() {
  const reduce = useReducedMotion();
  const [i, setI] = useState(0);
  const [widths, setWidths] = useState<number[] | null>(null);
  const ruler = useRef<HTMLSpanElement>(null);

  useEffect(() => {
    if (reduce) return;
    let id: number | undefined;
    const stop = () => {
      if (id !== undefined) window.clearInterval(id);
      id = undefined;
    };
    const start = () => {
      stop();
      id = window.setInterval(() => setI((v) => (v + 1) % HERO_WORDS.length), INTERVAL_MS);
    };
    const onVis = () => (document.hidden ? stop() : start());
    start();
    document.addEventListener("visibilitychange", onVis);
    return () => {
      stop();
      document.removeEventListener("visibilitychange", onVis);
    };
  }, [reduce]);

  useEffect(() => {
    const el = ruler.current;
    if (!el) return;
    const measure = () => setWidths(Array.from(el.children).map((c) => c.getBoundingClientRect().width));
    measure();
    void document.fonts?.ready.then(measure);
    document.fonts?.addEventListener?.("loadingdone", measure);
    const ro = new ResizeObserver(measure);
    ro.observe(document.documentElement);
    return () => {
      document.fonts?.removeEventListener?.("loadingdone", measure);
      ro.disconnect();
    };
  }, []);

  const word = HERO_WORDS[reduce ? 0 : i];
  const w = widths ? widths[reduce ? 0 : i] : undefined;
  // The closing period is positioned with a transform, so the width change never reflows a text node (no layout shift).
  return (
    <span className="rw-wrap" aria-hidden="true" aria-live="off">
    <span className="rw" style={w === undefined ? undefined : { width: w }}>
      <AnimatePresence initial={false}>
        <motion.span
          key={word.text}
          lang={word.lang}
          className={`rw-word rw-${word.font}`}
          initial={{ opacity: 0, y: "0.55em", filter: "blur(7px)" }}
          animate={{ opacity: 1, y: 0, filter: "blur(0px)" }}
          exit={{ opacity: 0, y: "-0.55em", filter: "blur(7px)" }}
          transition={SPRING}
        >
          {word.text}
        </motion.span>
      </AnimatePresence>
      <span ref={ruler} className="rw-ruler">
        {HERO_WORDS.map((w) => (
          <span key={w.text} lang={w.lang} className={`rw-word rw-${w.font}`}>
            {w.text}
          </span>
        ))}
      </span>
    </span>
    <span className="rw-dot" style={w === undefined ? { visibility: "hidden" } : { transform: `translateX(${w}px)` }}>
      .
    </span>
    </span>
  );
}
