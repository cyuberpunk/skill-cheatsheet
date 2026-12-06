import { useEffect, useRef } from "react";

// Decorative ASCII wave field, drawn on a canvas so it never shifts layout.
// Inspired by the look of unvalley/ascii-sky (MIT). This file is original and
// does not include that project's source.

const GLYPHS = " .:;~-=+*#%";
const PASTELS = ["#ffe8a3", "#bcdcf7", "#c3ebd2", "#f8cbdc", "#dcd1f6"];
const FPS = 20;
const FRAME_MS = 1000 / FPS;

function isDark() {
  return document.documentElement.classList.contains("dark");
}

function field(x: number, y: number, t: number) {
  const w1 = Math.sin(x * 0.13 + t * 0.75 + y * 0.04);
  const w2 = Math.sin(x * 0.07 - t * 0.38 + y * 0.17);
  const w3 = Math.sin(x * 0.21 + y * 0.29 - t * 0.22);
  const band = 0.62 + 0.38 * Math.sin(y * 0.23 + t * 0.14);
  return ((w1 * 0.46 + w2 * 0.34 + w3 * 0.2) * band + 1) / 2;
}

function hash(x: number, y: number) {
  return (x * 73856093) ^ (y * 19349663);
}

function draw(
  ctx: CanvasRenderingContext2D,
  w: number,
  h: number,
  dpr: number,
  t: number,
  dark: boolean,
) {
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  ctx.clearRect(0, 0, w, h);
  const cw = 11;
  const ch = 16;
  const cols = Math.ceil(w / cw) + 1;
  const rows = Math.ceil(h / ch) + 1;
  ctx.font = "12px ui-monospace, SFMono-Regular, Menlo, Consolas, monospace";
  ctx.textBaseline = "top";
  const ink = dark ? "#f3f3f3" : "#646f79";
  const a0 = dark ? 0.1 : 0.12;
  const a1 = dark ? 0.28 : 0.32;

  for (let y = 0; y < rows; y++) {
    for (let x = 0; x < cols; x++) {
      const v = field(x, y, t);
      if (v < 0.38) continue;
      const gi = Math.min(GLYPHS.length - 1, Math.floor(((v - 0.38) / 0.62) * (GLYPHS.length - 1)));
      const chs = GLYPHS[gi];
      if (chs === " ") continue;
      const a = a0 + (a1 - a0) * v;
      const pastel = (hash(x, y) & 255) < 7 && v > 0.58;
      if (pastel) {
        ctx.globalAlpha = Math.min(0.42, a + 0.12);
        ctx.fillStyle = PASTELS[(hash(x, y) >>> 8) % PASTELS.length];
      } else {
        ctx.globalAlpha = a;
        ctx.fillStyle = ink;
      }
      ctx.fillText(chs, x * cw, y * ch);
    }
  }
  ctx.globalAlpha = 1;
}

export function AsciiWave({ className = "" }: { className?: string }) {
  const wrapRef = useRef<HTMLDivElement>(null);
  const canvasRef = useRef<HTMLCanvasElement>(null);

  useEffect(() => {
    const wrap = wrapRef.current;
    const canvas = canvasRef.current;
    if (!wrap || !canvas) return;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;

    const reduceMq = window.matchMedia("(prefers-reduced-motion: reduce)");
    let reduce = reduceMq.matches;
    let visible = true;
    let hidden = document.hidden;
    let raf = 0;
    let last = 0;
    let start = performance.now();
    let dark = isDark();

    const resize = () => {
      const r = wrap.getBoundingClientRect();
      const w = Math.max(1, Math.round(r.width));
      const h = Math.max(1, Math.round(r.height));
      const dpr = Math.min(2, window.devicePixelRatio || 1);
      if (canvas.width !== Math.round(w * dpr) || canvas.height !== Math.round(h * dpr)) {
        canvas.width = Math.round(w * dpr);
        canvas.height = Math.round(h * dpr);
        canvas.style.width = `${w}px`;
        canvas.style.height = `${h}px`;
      }
      return { w, h, dpr };
    };

    const frame = (t: number) => {
      const { w, h, dpr } = resize();
      draw(ctx, w, h, dpr, t, dark);
    };

    const tick = (now: number) => {
      raf = 0;
      if (reduce || !visible || hidden) return;
      if (now - last < FRAME_MS) {
        raf = requestAnimationFrame(tick);
        return;
      }
      last = now;
      frame((now - start) / 1000);
      raf = requestAnimationFrame(tick);
    };

    const play = () => {
      if (reduce || !visible || hidden || raf) return;
      raf = requestAnimationFrame(tick);
    };

    const stop = () => {
      if (raf) cancelAnimationFrame(raf);
      raf = 0;
    };

    const paintStatic = () => {
      stop();
      start = performance.now();
      last = 0;
      frame(0);
    };

    const onVis = () => {
      hidden = document.hidden;
      if (hidden) stop();
      else play();
    };
    const onReduce = () => {
      reduce = reduceMq.matches;
      if (reduce) paintStatic();
      else play();
    };
    const onTheme = () => {
      dark = isDark();
      if (reduce) paintStatic();
    };

    const io = new IntersectionObserver(
      (entries) => {
        visible = entries.some((e) => e.isIntersecting);
        if (visible) play();
        else stop();
      },
      { threshold: 0 },
    );
    io.observe(wrap);

    const ro = new ResizeObserver(() => {
      if (reduce || !visible || hidden) paintStatic();
    });
    ro.observe(wrap);

    const mo = new MutationObserver(onTheme);
    mo.observe(document.documentElement, { attributes: true, attributeFilter: ["class"] });

    document.addEventListener("visibilitychange", onVis);
    reduceMq.addEventListener("change", onReduce);

    paintStatic();
    if (!reduce) play();

    return () => {
      stop();
      io.disconnect();
      ro.disconnect();
      mo.disconnect();
      document.removeEventListener("visibilitychange", onVis);
      reduceMq.removeEventListener("change", onReduce);
    };
  }, []);

  return (
    <div
      ref={wrapRef}
      aria-hidden="true"
      className={`pointer-events-none overflow-hidden ${className}`}
    >
      <canvas ref={canvasRef} className="block h-full w-full" />
    </div>
  );
}
