import race from "../data/race.json";

export const { guess, know, men, ahead, seconds } = race;
export const END = (guess.length - 1) / 10;
export const INCHES = 36;

/** Yards upfield at t seconds, read off the measured average every tenth of a second. */
export function at(curve: readonly number[], t: number): number {
  const x = Math.max(0, Math.min(curve.length - 1, t * 10)), i = Math.min(curve.length - 2, Math.floor(x));
  return curve[i] + (curve[i + 1] - curve[i]) * (x - i);
}
export const lead = (t: number) => (at(know, t) - at(guess, t)) * INCHES;
/** What a head start in seconds is worth in inches, one second after the snap, on an average edge rusher's legs. */
export const inchesFor = (gain: number) => (at(guess, 1 + gain) - at(guess, 1)) * INCHES;
