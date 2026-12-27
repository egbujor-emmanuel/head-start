// Adapted from Number Scrub by aadixc0de (chatcn) on 21st.dev: https://21st.dev/@aadixc0de/components/number-scrub
// Kept: sideways drag, magnetic stops, arrow keys, the hairline range. Changed: our tokens, a larger touch area, dragging on the line itself.
import * as React from "react";
import { cn } from "@/lib/utils";

export interface NumberScrubProps {
  label: string; value: number; onValueChange: (v: number) => void; min: number; max: number; step?: number;
  /** Values the scrub holds for a moment as you pass them. */
  detents?: number[]; format?: (v: number) => string; className?: string;
}

export function NumberScrub({ label, value, onValueChange, min, max, step = 1, detents = [], format = String, className }: NumberScrubProps) {
  const [dragging, setDragging] = React.useState(false);
  const line = React.useRef<HTMLDivElement>(null);
  const from = React.useRef<{ x: number; at: number } | null>(null);
  const share = (v: number) => ((v - min) / (max - min || 1)) * 100;
  const commit = (raw: number) => {
    const v = Math.min(max, Math.max(min, Math.round((raw - min) / step) * step + min));
    if (v !== value) onValueChange(v);
  };
  const slide = (raw: number) => { const near = detents.find((t) => Math.abs(raw - t) < (max - min) * 0.018); commit(near ?? raw); };
  const stop = () => { from.current = null; setDragging(false); };
  const keys = (e: React.KeyboardEvent) => {
    const by = { ArrowRight: step, ArrowUp: step, ArrowLeft: -step, ArrowDown: -step, PageUp: step * 10, PageDown: -step * 10 }[e.key];
    if (by !== undefined) commit(value + by * (e.shiftKey ? 10 : 1)); else if (e.key === "Home") commit(min); else if (e.key === "End") commit(max); else return;
    e.preventDefault(); e.stopPropagation();
  };
  return (
    <div data-slot="number-scrub" role="slider" tabIndex={0} aria-label={label} aria-valuemin={min} aria-valuemax={max} aria-valuenow={value} aria-valuetext={format(value)} onKeyDown={keys}
      onPointerDown={(e) => {
        if (e.button !== 0) return;
        const box = line.current!.getBoundingClientRect(), onLine = e.clientY > box.top - 18;
        e.currentTarget.setPointerCapture(e.pointerId); setDragging(true);
        const at = onLine ? min + ((e.clientX - box.left) / box.width) * (max - min) : value;
        from.current = { x: e.clientX, at }; if (onLine) slide(at);
      }}
      onPointerMove={(e) => { const d = from.current; if (d) slide(d.at + ((e.clientX - d.x) * (max - min) * (e.shiftKey ? 0.1 : 1)) / line.current!.clientWidth); }}
      onPointerUp={stop} onPointerCancel={stop}
      className={cn("group/scrub cursor-ew-resize touch-pan-y select-none rounded-sm pb-4", className)}>
      <div className="flex items-baseline justify-between gap-3"><span>{label}</span><span className="font-bold tabular-nums text-[1.35rem] leading-tight">{format(value)}</span></div>
      <div ref={line} className="relative mt-4 h-1 bg-paint/35" aria-hidden="true">
        {detents.map((t) => <span key={t} className="absolute top-1/2 h-3.5 w-[3px] -translate-1/2 bg-paint" style={{ left: `${share(t)}%` }} />)}
        <span className="absolute inset-y-0 left-0 bg-paint" style={{ width: `${share(value)}%` }} />
        <span className={cn("absolute top-1/2 size-7 -translate-1/2 rounded-full border-4 border-ink bg-paint transition-[scale] duration-150", dragging && "scale-115")} style={{ left: `${share(value)}%` }} />
      </div>
    </div>
  );
}
