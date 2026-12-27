/** The ten-second game without any screen: six clean snaps, three told, three guessed. */
export type Play = "run" | "pass";
export type How = "guess" | "know";
export interface Snap { how: How; play: Play }
export type Outcome = { kind: "clean"; seconds: number; how: How } | { kind: "early" | "wrong" | "slow"; play: Play };
export interface Result { gain: number; guess: number; know: number; snaps: number; flat: boolean }

export const EACH = 3, LATE_MS = 1500, EARLY_MS = 100, MAX_TRIES = 14, WAIT_MS = [750, 1350] as const;
const FLAT = 0.005;
type Rand = () => number;

export const median = (a: readonly number[]): number => {
  const s = [...a].sort((x, y) => x - y), h = s.length >> 1;
  return s.length % 2 ? s[h] : (s[h - 1] + s[h]) / 2;
};

const shuffled = <T,>(a: readonly T[], rand: Rand): T[] =>
  a.map((v) => [rand(), v] as const).sort((x, y) => x[0] - y[0]).map(([, v]) => v);
const coin = (rand: Rand): Play => (rand() < 0.5 ? "pass" : "run");
const threeInARow = (q: readonly Snap[]) => q.some((s, i) => i > 1 && s.how === q[i - 1].how && s.how === q[i - 2].how);

/** Both kinds hold a pass, a run and one coin flip, and never three of a kind in a row. */
export function dealSnaps(rand: Rand = Math.random): Snap[] {
  const all = (["guess", "know"] as const).flatMap((how) => (["pass", "run", coin(rand)] as Play[]).map((play) => ({ how, play })));
  for (let i = 0; i < 200; i++) { const q = shuffled(all, rand); if (!threeInARow(q)) return q; }
  return all.sort((a, b) => a.play.localeCompare(b.play));
}

export class Session {
  readonly times: Record<How, number[]> = { guess: [], know: [] };
  private queue: Snap[] = [];
  private tries = 0;
  constructor(private readonly rand: Rand = Math.random) {}

  begin(): void { this.queue = dealSnaps(this.rand); this.tries = 0; }
  next(): Snap | null { return !this.queue.length || this.tries++ >= MAX_TRIES ? null : this.queue.shift()!; }
  wait(): number { return WAIT_MS[0] + this.rand() * (WAIT_MS[1] - WAIT_MS[0]); }

  /** `took` is milliseconds from the snap to the press, or null when he pressed before it. */
  press(snap: Snap, key: Play, took: number | null): Outcome {
    if (took === null || took < EARLY_MS) return this.again(snap, "early");
    if (key !== snap.play) return this.again(snap, "wrong");
    this.times[snap.how].push(took / 1000);
    return { kind: "clean", seconds: took / 1000, how: snap.how };
  }
  late(snap: Snap): Outcome { return this.again(snap, "slow"); }

  result(): Result | null {
    const { guess, know } = this.times;
    if (Math.min(guess.length, know.length) < EACH) return null;
    const gain = median(guess) - median(know);
    return { gain, guess: median(guess), know: median(know), snaps: guess.length + know.length, flat: Math.abs(gain) < FLAT };
  }
  private again(snap: Snap, kind: "early" | "wrong" | "slow"): Outcome {
    this.queue.push({ how: snap.how, play: coin(this.rand) });
    return { kind, play: snap.play };
  }
}
