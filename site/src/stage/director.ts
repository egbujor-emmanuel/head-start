import gsap from "gsap";
import Lenis from "lenis";
import type { Rig, Shot, Stage } from "./Stage";
import { END } from "../lib/race";
import { clamp, smooth } from "../lib/utils";

const RIGS: Record<"wide" | "narrow", Record<Shot, Rig>> = {
  wide: {
    play: { x: 1.9, y: 0.9, z: 1.1, around: -44, above: 27, wide: 12, deep: 7.6, room: [0.35, 0.07, 1, 0.97] },
    result: { x: 1.9, y: 0.5, z: 18.1, around: -14, above: 30, wide: 7.8, deep: 7.6, room: [0.36, 0.08, 0.99, 0.95] },
    race: { x: 2.1, y: 0.7, z: 16, around: -14, above: 35, wide: 7.8, deep: 4.6, room: [0.35, 0.1, 0.99, 0.95] },
    board: { x: 3, y: 0, z: 0, around: -13, above: 50, wide: 132, deep: 66, room: [0.365, 0.05, 0.985, 0.95] },
    scout: { x: 24, y: 0, z: 0, around: -13, above: 42, wide: 82, deep: 50, room: [0.365, 0.05, 0.985, 0.95] },
  },
  narrow: {
    play: { x: 1.7, y: 0.9, z: 1.3, around: -48, above: 34, wide: 9.6, deep: 8, room: [0, 0.31, 1, 0.8] },
    result: { x: 1.9, y: 0.5, z: 18.1, around: -20, above: 38, wide: 6.6, deep: 7, room: [0, 0.28, 1, 0.75] },
    race: { x: 2.3, y: 0.8, z: 16, around: -16, above: 28, wide: 6.6, deep: 4.8, room: [0, 0.38, 1, 0.82] },
    board: { x: 0, y: 0, z: 1, around: 0, above: 56, wide: 123, deep: 58, room: [0, 0.07, 1, 0.38] },
    scout: { x: 21, y: 0, z: 1, around: 0, above: 44, wide: 78, deep: 46, room: [0, 0.07, 1, 0.42] },
  },
};
const ORDER = ["play", "race", "board", "scout"] as const;
const CLOSE: Record<(typeof ORDER)[number], number> = { play: 1, race: 1, board: 0, scout: 0 };
const WIDE = "(min-width: 900px) or ((orientation: landscape) and (max-height: 599px))";
export const isWide = () => matchMedia(WIDE).matches;
/** On an upright screen the words above and below the field need this many pixels, however short the phone. */
const KEEP: Partial<Record<Shot, [above: number, below: number]>> = { play: [262, 128], result: [186, 178], race: [318, 112] };

const mix = (a: number, b: number, t: number) => a + (b - a) * t;
function blend(a: Rig, b: Rig, t: number): Rig {
  const size = (k: "wide" | "deep") => Math.exp(mix(Math.log(a[k]), Math.log(b[k]), t));
  // The look-at point travels with the zoom, so a wide shot closes in on its subject instead of sweeping past it.
  const s = a.wide === b.wide ? t : (size("wide") - a.wide) / (b.wide - a.wide);
  return { x: mix(a.x, b.x, s), y: mix(a.y, b.y, t), z: mix(a.z, b.z, s), around: mix(a.around, b.around, t), above: mix(a.above, b.above, t), wide: size("wide"), deep: size("deep"), room: a.room.map((v, i) => mix(v, b.room[i], t)) as Rig["room"] };
}

/** Turns the scroll position into a camera, a moment in the race, and how solid each act's words are. */
export class Director {
  private readonly lenis: Lenis | null;
  private result = 0; private raceTime = -1;
  private tops: number[] = []; private heights: number[] = []; private raceRoom = 1; private wordsEnd = 0; private wide = true;
  private readonly ro: ResizeObserver;

  private stage: Stage | null = null;

  constructor(private readonly acts: HTMLElement[], private readonly onRace: (t: number) => void, calm: boolean) {
    this.lenis = calm ? null : new Lenis({ autoRaf: false, anchors: true });
    this.ro = new ResizeObserver(() => this.measure()); this.ro.observe(document.body);
    addEventListener("resize", this.measure); addEventListener("scroll", this.update, { passive: true });
    gsap.ticker.add(this.beat); gsap.ticker.lagSmoothing(0); this.measure();
  }
  attach(stage: Stage): void { this.stage = stage; this.measure(); }
  private beat = (time: number) => { this.lenis?.raf(time * 1000); this.stage?.tick(); };

  measure = () => {
    this.stage?.resize(innerWidth, innerHeight);
    this.tops = this.acts.map((a) => a.getBoundingClientRect().top + scrollY); this.heights = this.acts.map((a) => a.offsetHeight); this.wide = isWide(); this.wordsEnd = this.acts[1].querySelector(".words")!.getBoundingClientRect().right;
    this.raceRoom = Math.max(1, this.acts[1].offsetHeight - innerHeight); this.raceTime = -1; this.update();
  };

  /** Fits a shot to this screen: clear of the words, and on an upright phone the field scrolls away with the page it belongs to. */
  private fit(shot: Shot, act: number): Rig {
    const rig = RIGS[this.wide ? "wide" : "narrow"][shot], [l, t, r, b] = rig.room, vh = innerHeight;
    if (this.wide) return { ...rig, room: [Math.max(l, (this.wordsEnd + 18) / innerWidth), t, r, b] };
    const [above, below] = KEEP[shot] ?? [0, 0], up = act < 2 ? 0 : clamp((scrollY - this.tops[act]) / vh, 0, Math.max(0, this.heights[act] / vh - 1));
    return { ...rig, room: [l, Math.max(t, above / vh) - up, r, Math.min(b, 1 - below / vh) - up] };
  }

  update = () => {
    const vh = innerHeight, y = scrollY, calm = !this.lenis;
    const shots = ORDER.map((k, i) => (k === "play" ? blend(this.fit("play", 0), this.fit("result", 0), this.result) : this.fit(k, i)));
    let rig = shots[0], close = 1, mine = 1;
    for (let i = 1; i < ORDER.length; i++) {
      const p = (y - (this.tops[i] - vh)) / vh, t = calm ? Number(p > 0.5) : smooth(p);
      if (i === 1) mine = clamp(1 - 2 * t);
      if (t > 0) { rig = blend(shots[i - 1], shots[i], t); close = mix(CLOSE[ORDER[i - 1]], CLOSE[ORDER[i]], t); }
    }
    this.acts.forEach((a, i) => {
      const top = this.tops[i], end = top + this.heights[i], inn = i ? clamp((y - (top - vh * 0.55)) / (vh * 0.45)) : 1, out = i < this.acts.length - 1 ? clamp((end - vh * (this.wide ? 0.45 : 0.6) - y) / (vh * (this.wide ? 0.4 : 0.3))) : 1;
      a.style.setProperty("--show", String(calm ? 1 : Math.min(inn, out)));
    });
    const t = clamp((y - this.tops[1] - vh * 0.06) / (this.raceRoom - vh * 0.3)) * END;
    if (t !== this.raceTime) { this.raceTime = t; this.stage?.raceAt(t); this.onRace(t); }
    this.stage?.crowd(close, mine); this.stage?.look(rig);
  };

  showResult(on: boolean): void { gsap.to(this, { result: on ? 1 : 0, duration: this.lenis ? 0.9 : 0, ease: "power2.inOut", onUpdate: this.update, onComplete: this.update }); }
  dispose(): void { this.ro.disconnect(); removeEventListener("resize", this.measure); removeEventListener("scroll", this.update); gsap.ticker.remove(this.beat); this.lenis?.destroy(); }
}
