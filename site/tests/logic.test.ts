import { describe, expect, test } from "vitest";
import { dealSnaps, median, Session, MAX_TRIES } from "../src/lib/game";
import { at, guess, inchesFor, know, lead, seconds } from "../src/lib/race";
import { combine, takeOff } from "../src/lib/scout";
import { headline, NAMES, planLine, sheet, spot, truth, weeksOf } from "../src/lib/opponent";

describe("the ten-second game", () => {
  test("deals three told and three guessed, never three of a kind in a row", () => {
    for (let i = 0; i < 500; i++) {
      const q = dealSnaps();
      expect(q.filter((s) => s.how === "know")).toHaveLength(3);
      for (const how of ["guess", "know"]) expect(new Set(q.filter((s) => s.how === how).map((s) => s.play)).size).toBe(2);
      expect(q.some((s, x) => x > 1 && s.how === q[x - 1].how && s.how === q[x - 2].how)).toBe(false);
    }
  });
  test("measures a planted head start of 80 ms exactly", () => {
    const s = new Session(); s.begin();
    for (let snap = s.next(); snap; snap = s.next()) s.press(snap, snap.play, snap.how === "know" ? 320 : 400);
    expect(s.result()).toMatchObject({ snaps: 6, flat: false });
    expect(s.result()!.gain).toBeCloseTo(0.08, 9);
  });
  test("plays early, wrong and slow snaps again without counting them", () => {
    const s = new Session(); s.begin();
    const a = s.next()!; expect(s.press(a, a.play, null).kind).toBe("early");
    const b = s.next()!; expect(s.press(b, b.play === "run" ? "pass" : "run", 300).kind).toBe("wrong");
    const c = s.next()!; expect(s.late(c).kind).toBe("slow");
    for (let snap = s.next(); snap; snap = s.next()) s.press(snap, snap.play, 300);
    expect(s.result()).toMatchObject({ snaps: 6, flat: true });
  });
  test("stops after too many tries and says there is not enough", () => {
    const s = new Session(); s.begin(); let n = 0;
    for (let snap = s.next(); snap; snap = s.next()) { s.late(snap); n++; }
    expect(n).toBe(MAX_TRIES); expect(s.result()).toBeNull();
  });
  test("takes the middle press", () => { expect(median([3, 1, 2])).toBe(2); expect(median([4, 1, 2, 3])).toBe(2.5); });
});

describe("the measured race", () => {
  test("agrees with the entry", () => {
    expect(Math.round(lead(1))).toBe(10); expect(Math.round(lead(1.5))).toBe(16); expect(seconds.toFixed(2)).toBe("0.07");
    expect(at(guess, 1 + seconds)).toBeGreaterThan(at(guess, 1)); expect(at(know, 1 - seconds)).toBeCloseTo(at(guess, 1), 2);
    expect(inchesFor(0)).toBe(0);
  });
});

describe("the scout's table", () => {
  test.each([[50, "0.00", "0.00"], [67, "0.12", "0.11"], [80, "0.24", "0.22"], [89, "0.36", "0.33"], [97, "0.36", "0.33"]])("%i%% matches the writeup", (c, off, worth) => {
    expect(takeOff(c).toFixed(2)).toBe(off); expect(combine(c).toFixed(2)).toBe(worth);
  });
});

describe("the opponent page", () => {
  test("matches the Python forecast for the two examples", () => {
    const car = sheet("CAR", 18).looks.find((l) => l.key === "1|10+|under center")!, den = sheet("DEN", 18).looks.find((l) => l.key === "1|10+|shotgun")!;
    expect([car.n, car.passes, car.then[1], car.then[2]]).toEqual([164, 27, 9, 2]); expect(car.plan).toBeCloseTo(0.1999, 3);
    expect([den.n, den.passes, den.then[1], den.then[2]]).toEqual([187, 149, 9, 6]); expect(den.plan).toBeCloseTo(0.7687, 3);
  });
  test("every team and week gives a full, readable page", () => {
    expect(Object.keys(NAMES)).toHaveLength(32);
    for (const off of Object.keys(NAMES)) for (const week of weeksOf(off)) {
      const s = sheet(off, week); expect(NAMES[s.foe]).toBeTruthy(); expect(s.looks.length).toBeGreaterThan(0);
      for (const l of s.looks) {
        expect(l.plan).toBeGreaterThan(0); expect(l.plan).toBeLessThan(1); expect(l.then[2]).toBeLessThanOrEqual(l.then[1]);
        expect(`${headline(off, l)} ${planLine(l)} ${truth(l, week)} ${spot(l.key).down}`).not.toMatch(/undefined|NaN/);
      }
    }
  });
  test("only earlier weeks count", () => {
    const early = sheet("CAR", 5).looks[0], late = sheet("CAR", 18).looks.find((l) => l.key === early.key);
    if (late) expect(late.n).toBeGreaterThan(early.n);
  });
});
