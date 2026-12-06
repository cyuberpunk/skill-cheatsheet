import { useEffect, useRef } from "react";

// Decorative ASCII wave field, drawn on a canvas so it never shifts layout.
// Inspired by the look of unvalley/ascii-sky (MIT). This file is original and
// does not include that project's source.

const GLYPHS = " .:;~-=+*#%";
const PASTELS = ["#ffe8a3", "#bcdcf7", "#c3ebd2", "#f8cbdc", "#dcd1f6"];
const FPS_IDLE = 20;
const FPS_LIVE = 30;
const RIPPLE_LIFE = 0.85;
const RIPPLE_SPEED = 340;
const POINTER_R = 110;

type Ptr = { x: number; y: number };
type Ripple = { x: number; y: number; t0: number };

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
  ptr: (Ptr & { s: number }) | null,
  now: number,
  ripples: Ripple[],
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
  const a0 = dark ? 0.12 : 0.14;
  const a1 = dark ? 0.34 : 0.38;
  const wide = w >= 640;

  for (let y = 0; y < rows; y++) {
    for (let x = 0; x < cols; x++) {
      let v = field(x, y, t);
      let ox = 0;
      let oy = 0;
      const cx = x * cw + cw * 0.5;
      const cy = y * ch + ch * 0.5;

      if (ptr && ptr.s > 0) {
        const dx = cx - ptr.x;
        const dy = cy - ptr.y;
        const dist = Math.hypot(dx, dy);
        if (dist < POINTER_R) {
          const u = 1 - dist / POINTER_R;
          const ease = u * u * (3 - 2 * u) * ptr.s;
          v += ease * 0.55;
          const n = dist < 0.001 ? 0 : (ease * 10) / dist;
          ox += dx * n;
          oy += dy * n;
        }
      }

      for (let i = 0; i < ripples.length; i++) {
        const rp = ripples[i];
        const age = now - rp.t0;
        if (age < 0 || age > RIPPLE_LIFE) continue;
        const fade = 1 - age / RIPPLE_LIFE;
        const radius = age * RIPPLE_SPEED;
        const dist = Math.hypot(cx - rp.x, cy - rp.y);
        const band = 22;
        const ring = Math.abs(dist - radius);
        if (ring < band) {
          const u = 1 - ring / band;
          v += u * u * fade * 0.85;
          const n = dist < 0.001 ? 0 : (u * fade * 6) / dist;
          ox += (cx - rp.x) * n;
          oy += (cy - rp.y) * n;
        }
      }

      let vis = wide ? 0.55 + 0.45 * (cx / w) : 0.72 + 0.28 * (cx / w);
      if (cy > h * 0.86) vis *= Math.max(0, 1 - (cy - h * 0.86) / (h * 0.14));
      if (vis <= 0) continue;
      if (v < 0.36) continue;
      const gi = Math.min(GLYPHS.length - 1, Math.floor(((v - 0.36) / 0.64) * (GLYPHS.length - 1)));
      const chs = GLYPHS[gi];
      if (chs === " ") continue;
      const a = (a0 + (a1 - a0) * Math.min(1, v)) * vis;
      const pastel = (hash(x, y) & 255) < 7 && v > 0.58;
      if (pastel) {
        ctx.globalAlpha = Math.min(0.48, a + 0.12);
        ctx.fillStyle = PASTELS[(hash(x, y) >>> 8) % PASTELS.length];
      } else {
        ctx.globalAlpha = a;
        ctx.fillStyle = ink;
      }
      ctx.fillText(chs, x * cw + ox, y * ch + oy);
    }
  }
  ctx.globalAlpha = 1;
}

export function AsciiWave({
  className = "",
  interactive = false,
}: {
  className?: string;
  interactive?: boolean;
}) {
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
    let target: Ptr | null = null;
    let cur: Ptr & { s: number } = { x: 0, y: 0, s: 0 };
    const ripples: Ripple[] = [];
    const frameMs = interactive ? 1000 / FPS_LIVE : 1000 / FPS_IDLE;

    const local = (e: PointerEvent): Ptr => {
      const r = wrap.getBoundingClientRect();
      return { x: e.clientX - r.left, y: e.clientY - r.top };
    };

    const inside = (e: PointerEvent) => {
      const r = wrap.getBoundingClientRect();
      return e.clientX >= r.left && e.clientX <= r.right && e.clientY >= r.top && e.clientY <= r.bottom;
    };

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

    const frame = (t: number, now: number) => {
      const { w, h, dpr } = resize();
      const ptr = cur.s > 0.01 ? cur : null;
      draw(ctx, w, h, dpr, t, dark, ptr, now, ripples);
    };

    const tick = (now: number) => {
      raf = 0;
      if (reduce || !visible || hidden) return;
      if (now - last < frameMs) {
        raf = requestAnimationFrame(tick);
        return;
      }
      const dt = last ? Math.min(0.05, (now - last) / 1000) : 0.016;
      last = now;
      if (target) {
        cur.x += (target.x - cur.x) * 0.45;
        cur.y += (target.y - cur.y) * 0.45;
        cur.s = Math.min(1, cur.s + dt * 7);
      } else {
        cur.s = Math.max(0, cur.s - dt * 5);
      }
      const sec = (now - start) / 1000;
      for (let i = ripples.length - 1; i >= 0; i--) {
        if (sec - ripples[i].t0 > RIPPLE_LIFE) ripples.splice(i, 1);
      }
      frame(sec, sec);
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
      target = null;
      cur.s = 0;
      ripples.length = 0;
      frame(0, 0);
    };

    const onMove = (e: PointerEvent) => {
      if (reduce || !interactive) return;
      if (inside(e)) target = local(e);
      else target = null;
    };
    const onDown = (e: PointerEvent) => {
      if (reduce || !interactive || !inside(e)) return;
      const p = local(e);
      target = p;
      const t0 = (performance.now() - start) / 1000;
      ripples.push({ x: p.x, y: p.y, t0 });
      if (ripples.length > 5) ripples.shift();
      play();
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
    if (interactive) {
      window.addEventListener("pointermove", onMove, { passive: true });
      window.addEventListener("pointerdown", onDown, { passive: true });
    }

    paintStatic();
    if (!reduce) play();

    return () => {
      stop();
      io.disconnect();
      ro.disconnect();
      mo.disconnect();
      document.removeEventListener("visibilitychange", onVis);
      reduceMq.removeEventListener("change", onReduce);
      if (interactive) {
        window.removeEventListener("pointermove", onMove);
        window.removeEventListener("pointerdown", onDown);
      }
    };
  }, [interactive]);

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
