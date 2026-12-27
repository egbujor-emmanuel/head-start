// Shared tools of the film scenes: spoken cues, words on screen, drawings, the pointer and the toy field.
import * as THREE from "three";
import { Stage, type Rig } from "../src/stage/Stage";
import { at as along } from "../src/lib/race";
import { clamp } from "../src/lib/utils";
import data from "./data.json";

export type Cue = { w: string; s: number; e: number };
export type Cues = Record<string, Cue[]>;
export type Draw = (t: number) => void;
export const $ = <T extends Element>(q: string) => document.querySelector<T>(q)!;
export const mix = (a: number, b: number, t: number) => a + (b - a) * t;
export const ease = (t: number) => { const v = clamp(t); return v * v * (3 - 2 * v); };
export const out = (t: number) => 1 - (1 - clamp(t)) ** 3;
export const span = (t: number, from: number, to: number) => clamp((t - from) / (to - from));
/** A landing with a little overshoot, over 0.35 s. */
export const land = (t: number, from: number) => { const v = clamp((t - from) / 0.35) - 1; return 1 + 2.4 * v ** 3 + 1.4 * v ** 2; };

export const film = { cues: {} as Cues, sounds: [] as { sound: string; at: number }[] };
export const word = (line: string, w: string, nth = 1) => {
  const hit = film.cues[line].filter((c) => c.w.toLowerCase().replace(/[^a-z'-]/g, "") === w)[nth - 1];
  if (!hit) throw new Error(`${line}: no "${w}" number ${nth}`);
  return hit.s;
};
export const sound = (name: string, ...at: number[]) => at.forEach((t) => film.sounds.push({ sound: name, at: t }));

// ---- words and drawings --------------------------------------------------------
export const add = (html: string, css: string, cls: string) => { const e = document.createElement("div"); e.className = cls; e.innerHTML = html; e.style.cssText = css; $("#words").append(e); return e; };
export const show = (e: HTMLElement | SVGElement, v: number, move = "") => { e.style.opacity = String(clamp(v)); if (move) e.style.transform = move; };
const NS = "http://www.w3.org/2000/svg";
export const svg = (tag: string, attrs: Record<string, string | number>, text = "") => { const e = document.createElementNS(NS, tag); for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, String(v)); e.textContent = text; $("#s").append(e); return e as SVGElement; };
export const set = (e: SVGElement, attrs: Record<string, string | number>) => { for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, String(v)); };
export const into = (g: SVGElement, e: SVGElement) => { g.append(e); return e; };

export const PARTS = ["The problem", "How we solve it", "For the coach", "For the scout", "Try it"];
/** The name of the part we are in, small, top left. */
export const part = (i: number) => add(PARTS[i], "top:38px", "part");
/** A numbered step: the number on a yellow disc, then what to do. */
export const step = (n: number, text: string, top: number, width = 470) => add(`<b>${n}</b><span style="max-width:${width}px">${text}</span>`, `top:${top}px`, "step");

type Place = number | ((t: number) => number);
/** The pointer goes from place to place on its way through `keys`, and clicks or holds at the moments given. */
export function hand(keys: [t: number, x: Place, y: Place][], clicks: number[] = []): Draw {
  sound("click", ...clicks); const v = (p: Place, t: number) => (typeof p === "number" ? p : p(t));
  return (t) => {
    const point = (window as any).__film?.point; if (!point) return;
    if (t < keys[0][0]) return point(null);
    let i = 0; while (i < keys.length - 2 && t >= keys[i + 1][0]) i++;
    const [a, b] = [keys[i], keys[Math.min(i + 1, keys.length - 1)]], k = ease(b[0] > a[0] ? (t - a[0]) / (b[0] - a[0]) : 1), hit = clicks.filter((c) => t >= c).at(-1);
    point({ x: mix(v(a[1], t), v(b[1], t), k), y: mix(v(a[2], t), v(b[2], t), k), press: hit === undefined ? 0 : Math.min(1, (t - hit) / 0.45 + 0.01), shown: span(t, keys[0][0], keys[0][0] + 0.2) });
  };
}

// ---- the toy field -----------------------------------------------------------
export let field: any = null;
export async function makeField() { const s = new Stage($<HTMLCanvasElement>("#c")) as any; await s.load(); s.resize(1600, 900); s.showYours(false); s.crowd(1); field = s; }
export const turn = (a: Rig, b: Rig, v: number): Rig => { const n = (k: "x" | "y" | "z" | "around" | "above" | "wide" | "deep") => mix(a[k], b[k], v); return { x: n("x"), y: n("y"), z: n("z"), around: n("around"), above: n("above"), wide: n("wide"), deep: n("deep"), room: a.room.map((r, i) => mix(r, b.room[i], v)) as Rig["room"] }; };
export const { guess, know, speeds } = data.pair;
export const on2d = (x: number, y: number, z: number) => { const v = new THREE.Vector3(x, y, z).project(field.camera); return [((v.x + 1) / 2) * 1600, ((1 - v.y) / 2) * 900]; };
/** Hangs a small sign over a spot on the field. */
export const pin = (e: HTMLElement, x: number, y: number, z: number, v: number) => { const [a, b] = on2d(x, y, z); show(e, v, `translate(${a}px,${b}px) translate(-50%,-100%)`); };

/** Past the measured 1.5 s he turns the corner to the quarterback. This stretch is drawn, not measured. */
const CORNER = { from: [2.8, 4.12], by: [5.3, 3.7], to: [5.75, 1.05], seconds: 1.0 };
function spotAt(path: number[], p: number): [x: number, z: number, turn: number] {
  if (p <= 1.5) return [-0.95 + along(path, p), 4.5 - 0.25 * p, 0.14 * clamp(p * 3)];
  const { from, by, to, seconds } = CORNER, u = clamp((p - 1.5) / seconds), a = [-0.95 + along(path, 1.5), from[1]], q = (i: number) => (1 - u) ** 2 * a[i] + 2 * u * (1 - u) * by[i] + u * u * to[i], d = (i: number) => 2 * (1 - u) * (by[i] - a[i]) + 2 * u * (to[i] - by[i]);
  return [q(0), q(1), Math.atan2(-d(1), d(0))];
}
/** The play, p seconds after the snap: blockers set back to pass, and the man on the edge goes as far as he really went. */
export function play(p: number, path: number[], fill: number): void {
  const s = field, back = out(p / 0.95), on = p > 0.03;
  s.line.forEach((m: THREE.Mesh, i: number) => { const edge = i === 4 ? 0.5 : 0; m.position.set(m.userData.home.x + (1.45 + edge) * back, 0, m.userData.home.z + edge * back); m.rotation.set(0, Math.PI, on ? 0.2 * clamp(p * 5) : 0); });
  s.passer.position.x = s.passer.userData.home.x + 1.3 * back;
  const flight = clamp(p / 0.4);
  s.ball.position.set(mix(0.28, s.passer.position.x - 0.5, flight), mix(0.14, 1.45, flight) + Math.sin(flight * Math.PI) * 0.35, 0);
  for (const m of s.game.children as THREE.Mesh[]) if (m.userData.home?.x === -0.95) m.position.x = -0.95 + 1.15 * back;
  const you = s.you, [x, z, r] = spotAt(path, p); you.stance.visible = !on; you.burst.visible = on;
  you.group.position.set(x, 0, z); you.group.rotation.y = r;
  you.skin.userData.fill.value = fill; s.touch();
}
export const LINE: Rig = { x: 2.1, y: 0.9, z: 1.5, around: -20, above: 23, wide: 11.4, deep: 7.2, room: [0.34, 0.06, 1, 0.87] };
export const EDGE: Rig = { x: 1.0, y: 0.8, z: 3.2, around: -16, above: 20, wide: 7.6, deep: 5.2, room: [0.38, 0.06, 1, 0.87] };
export const LANE: Rig = { x: 1.75, y: 0.8, z: 16, around: -18, above: 31, wide: 6.6, deep: 4.2, room: [0.38, 0.1, 0.99, 0.96] };
