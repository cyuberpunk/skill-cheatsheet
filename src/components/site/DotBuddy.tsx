import { motion, useReducedMotion } from "motion/react";

// Decorative dot-matrix figure for empty hero and footer space.
// Animations are transform and opacity only, so they do not shift layout.
// prefers-reduced-motion shows the rest pose and does not move.

type Kind = "body" | "sun" | "rose" | "sky";

const BODY: [number, number, Kind?][] = [
  [6, 1],
  [4, 2], [5, 2], [6, 2], [7, 2], [8, 2],
  [3, 3], [4, 3], [5, 3], [6, 3], [7, 3], [8, 3], [9, 3],
  [2, 4], [3, 4], [5, 4], [6, 4], [7, 4], [9, 4], [10, 4],
  [2, 5], [3, 5], [4, 5], [5, 5], [6, 5], [7, 5], [8, 5], [9, 5], [10, 5],
  [2, 6], [4, 6], [5, 6], [6, 6], [7, 6], [8, 6], [10, 6],
  [3, 7], [4, 7], [5, 7], [7, 7], [8, 7], [9, 7],
  [4, 8], [5, 8], [6, 8], [7, 8], [8, 8],
  [3, 9], [4, 9], [5, 9], [6, 9], [7, 9], [8, 9], [9, 9],
  [3, 10], [4, 10], [5, 10], [7, 10], [8, 10], [9, 10],
  [3, 11], [4, 11], [5, 11], [6, 11], [7, 11], [8, 11], [9, 11],
  [4, 12], [5, 12], [6, 12], [7, 12], [8, 12],
  [4, 13], [5, 13], [7, 13], [8, 13],
  [4, 14], [8, 14],
  [3, 15], [4, 15], [8, 15], [9, 15],
];

const ANTENNA: [number, number][] = [[6, 0]];
const CHEEKS: [number, number][] = [[3, 6], [9, 6]];
const CHEST: [number, number][] = [[6, 10]];
const EYES: [number, number][] = [[4, 4], [8, 4]];
const ARM_L: [number, number][] = [[1, 10], [0, 11], [0, 12]];
const ARM_R: [number, number][] = [[11, 10], [12, 11], [12, 12]];

const FILL: Record<Kind, string> = {
  body: "currentColor",
  sun: "var(--color-sun)",
  rose: "var(--color-rose)",
  sky: "var(--color-sky)",
};

const VB = { w: 13, h: 16 };
const PIVOT = "1.5 10.5";

function Dots({
  cells,
  kind = "body",
  r = 0.38,
}: {
  cells: [number, number][] | [number, number, Kind?][];
  kind?: Kind;
  r?: number;
}) {
  return (
    <>
      {cells.map(([x, y, k]) => (
        <circle key={`${x}-${y}`} cx={x + 0.5} cy={y + 0.5} r={r} fill={FILL[k ?? kind]} />
      ))}
    </>
  );
}

export function DotBuddy({ size = "hero" }: { size?: "hero" | "footer" }) {
  const reduce = useReducedMotion();
  const px = size === "hero" ? 220 : 148;
  const height = Math.round((px * VB.h) / VB.w);

  return (
    <div
      aria-hidden="true"
      className="pointer-events-none text-ink"
      style={{ width: px, height: height + 16 }}
    >
      <motion.div
        className="flex h-full items-center justify-center"
        animate={reduce ? { y: 0 } : { y: [0, -5, 0] }}
        transition={reduce ? { duration: 0 } : { duration: 2.8, repeat: Infinity, ease: "easeInOut" }}
      >
        <svg
          width={px}
          height={height}
          viewBox={`0 0 ${VB.w} ${VB.h}`}
          overflow="visible"
          fill="none"
        >
          <Dots cells={BODY} />
          <Dots cells={ANTENNA} kind="sun" r={0.42} />
          <Dots cells={CHEEKS} kind="rose" r={0.34} />
          <Dots cells={CHEST} kind="sky" r={0.34} />
          <Dots cells={ARM_R} />
          {EYES.map(([x, y]) => (
            <motion.circle
              key={`eye-${x}-${y}`}
              cx={x + 0.5}
              cy={y + 0.5}
              r={0.42}
              fill="currentColor"
              style={{ transformOrigin: `${x + 0.5}px ${y + 0.5}px`, transformBox: "view-box" }}
              animate={reduce ? { scaleY: 1 } : { scaleY: [1, 1, 1, 0.12, 1] }}
              transition={
                reduce
                  ? { duration: 0 }
                  : { duration: 3.6, times: [0, 0.7, 0.76, 0.8, 0.88], repeat: Infinity, ease: "linear" }
              }
            />
          ))}
          <motion.g
            animate={
              reduce
                ? { transform: `rotate(-6 ${PIVOT})` }
                : { transform: [`rotate(-8 ${PIVOT})`, `rotate(42 ${PIVOT})`] }
            }
            transition={
              reduce ? { duration: 0 } : { duration: 1.05, repeat: Infinity, repeatType: "reverse", ease: "easeInOut" }
            }
          >
            <Dots cells={ARM_L} />
          </motion.g>
        </svg>
      </motion.div>
    </div>
  );
}
