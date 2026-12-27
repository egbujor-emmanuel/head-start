// The scenes of the film that are not the live site. Every picture is a function of film time, so each frame can be drawn alone.
import * as THREE from "three";
import { Stage, type Rig } from "../src/stage/Stage";
import { COLOR, ground } from "../src/stage/pieces";
import { at as along } from "../src/lib/race";
import { clamp } from "../src/lib/utils";
import data from "./data.json";

type Cue = { w: string; s: number; e: number };
type Cues = Record<string, Cue[]>;
const $ = <T extends Element>(q: string) => document.querySelector<T>(q)!;
const mix = (a: number, b: number, t: number) => a + (b - a) * t;
const ease = (t: number) => { const v = clamp(t); return v * v * (3 - 2 * v); };
const out = (t: number) => 1 - (1 - clamp(t)) ** 3;
const span = (t: number, from: number, to: number) => clamp((t - from) / (to - from));
/** A landing with a little overshoot, over 0.35 s. */
const land = (t: number, from: number) => { const v = clamp((t - from) / 0.35) - 1; return 1 + 2.4 * v ** 3 + 1.4 * v ** 2; };

let cues: Cues = {}, start = 0, draw: ((t: number) => void) | null = null;
const word = (line: string, w: string, nth = 1) => {
  const hit = cues[line].filter((c) => c.w.toLowerCase().replace(/[^a-z'-]/g, "") === w)[nth - 1];
  if (!hit) throw new Error(`${line}: no "${w}" number ${nth}`);
  return hit.s;
};
const add = (html: string, css: string, cls: string) => { const e = document.createElement("div"); e.className = cls; e.innerHTML = html; e.style.cssText = css; $("#words").append(e); return e; };
const show = (e: HTMLElement | SVGElement, v: number, move = "") => { e.style.opacity = String(clamp(v)); if (move) e.style.transform = move; };
const NS = "http://www.w3.org/2000/svg";
const svg = (tag: string, attrs: Record<string, string | number>, text = "") => { const e = document.createElementNS(NS, tag); for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, String(v)); e.textContent = text; $("#s").append(e); return e as SVGElement; };
const set = (e: SVGElement, attrs: Record<string, string | number>) => { for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, String(v)); };

// ---- the toy field -----------------------------------------------------------
let field: any = null;
async function makeField() { const s = new Stage($<HTMLCanvasElement>("#c")) as any; await s.load(); s.resize(1600, 900); s.showYours(false); s.crowd(1); field = s; }
const turn = (a: Rig, b: Rig, v: number): Rig => { const n = (k: "x" | "y" | "z" | "around" | "above" | "wide" | "deep") => mix(a[k], b[k], v); return { x: n("x"), y: n("y"), z: n("z"), around: n("around"), above: n("above"), wide: n("wide"), deep: n("deep"), room: a.room.map((r, i) => mix(r, b.room[i], v)) as Rig["room"] }; };
const { guess, know, speeds } = data.pair;

/** The play, p seconds after the snap: blockers set back to pass, and the man on the edge goes as far as he really went. */
function play(p: number, path: number[], fill: number): void {
  const s = field, back = out(p / 0.95), on = p > 0.03;
  s.line.forEach((m: THREE.Mesh, i: number) => { const edge = i === 4 ? 0.5 : 0; m.position.set(m.userData.home.x + (1.45 + edge) * back, 0, m.userData.home.z + edge * back); m.rotation.set(0, Math.PI, on ? 0.2 * clamp(p * 5) : 0); });
  s.passer.position.x = s.passer.userData.home.x + 1.3 * back;
  const flight = clamp(p / 0.4);
  s.ball.position.set(mix(0.28, s.passer.position.x - 0.5, flight), mix(0.14, 1.45, flight) + Math.sin(flight * Math.PI) * 0.35, 0);
  for (const m of s.game.children as THREE.Mesh[]) if (m.userData.home?.x === -0.95) m.position.x = -0.95 + 1.15 * back;
  const you = s.you; you.stance.visible = !on; you.burst.visible = on;
  you.group.position.set(-0.95 + along(path, p), 0, 4.5 - 0.25 * p); you.group.rotation.y = 0.14 * clamp(p * 3);
  you.skin.userData.fill.value = fill; s.touch();
}
const on2d = (x: number, y: number, z: number) => { const v = new THREE.Vector3(x, y, z).project(field.camera); return [((v.x + 1) / 2) * 1600, ((1 - v.y) / 2) * 900]; };

const LINE: Rig = { x: 2.1, y: 0.9, z: 1.5, around: -20, above: 23, wide: 11.4, deep: 7.2, room: [0.34, 0.06, 1, 0.98] };
const EDGE: Rig = { x: 1.0, y: 0.8, z: 3.2, around: -16, above: 20, wide: 7.6, deep: 5.2, room: [0.38, 0.06, 1, 0.98] };
const LANE: Rig = { x: 1.75, y: 0.8, z: 16, around: -18, above: 31, wide: 6.6, deep: 4.2, room: [0.38, 0.1, 0.99, 0.96] };

function opening() {
  const one = word("s1", "one"), three = word("s1", "three"), late = word("s1b", "late"), knows = word("s1b", "knows"), go = word("s1b", "pass"), four = word("s1b", "four"), now = word("s1b", "now");
  const same = word("s2", "same"), combine = word("s2", "combine"), much = word("s2", "much");
  const when = add("Second quarter,<br>1st and 10", "top:150px", "head"), odds = add("Run or pass? Nobody can tell.", "top:292px", "sub");
  const after = add("Five minutes left,<br>down 15", "top:150px", "head"), sure = add("Everyone knows it's a pass.", "top:292px", "sub");
  const clock = add("", "top:480px;font-variant-numeric:tabular-nums", "sub"), n1 = add(speeds[0].toFixed(2), "top:535px", "num"), n2 = add(speeds[1].toFixed(2), "top:535px;color:#ffd23c", "num"), unit = add("yards per second", "top:705px", "sub");
  const ask = add("His legs,<br>or knowing?", "top:380px", "head");
  const [a, b] = [add(speeds[0].toFixed(2), "background:#fff", "tag"), add(speeds[1].toFixed(2), "background:#ffd23c", "tag")];
  const gap = new THREE.Mesh(new THREE.PlaneGeometry(1, 6.2).rotateX(-Math.PI / 2), ground(COLOR.know, { depthWrite: false, polygonOffset: true, polygonOffsetFactor: -5 })); gap.renderOrder = 4; gap.receiveShadow = true; field.scene.add(gap);
  return (t: number) => {
    const second = t >= now + 0.35, rewind = span(t, now, now + 0.55);
    const p1 = span(t, one, three), p2 = span(t, go, four);
    const p = t < now ? p1 : second && rewind >= 1 ? p2 : 1 - ease(rewind);
    play(p, second ? know : guess, ease(span(t, knows - 0.5, knows + 0.35)));
    const push = ease(span(t, one - 1.2, three + 0.5)), pull = ease(span(t, now - 0.1, now + 0.9)), push2 = ease(span(t, go - 0.7, four + 0.5)), cross = ease(span(t, same - 0.35, same + 1.1));
    let rig = turn(LINE, EDGE, t < now + 0.9 ? push * (1 - 0.75 * pull) : mix(0.25, 1, push2));
    rig = cross > 0 ? turn(EDGE, { ...LANE, around: LANE.around - 5 + 1.1 * Math.max(0, t - same) }, cross) : { ...rig, around: rig.around + 3 * Math.sin(t / 5) * (1 - span(t, four, same)) };
    field.look(rig);
    // Side by side, on the marked lane.
    const run = t < same + 1 ? 0 : out(span(t, same + 1.0, same + 2.5)), xg = along(guess, run), xk = along(know, run), { guess: g, know: k } = field.race;
    for (const [m, x] of [[g, xg], [k, xk]] as const) { m.group.position.x = x; m.group.rotation.y = 0; m.group.visible = cross > 0.3; }
    const paint = ease(span(t, much - 0.5, much + 0.5)); gap.visible = paint > 0; gap.position.set(xg + 0.78 + ((xk - xg) * paint) / 2, 0.012, 16); gap.scale.x = Math.max(0.001, (xk - xg) * paint);
    const leave = 1 - span(t, same - 0.35, same + 0.1), swap = span(t, now, now + 0.3);
    for (const e of [when, odds]) show(e, Math.min(span(t, 0.05, 0.3), 1 - swap));
    show(after, Math.min(span(t, late - 0.25, late + 0.05), leave)); show(sure, Math.min(span(t, knows - 0.3, knows), leave));
    clock.textContent = `${(second ? p2 : p1).toFixed(2)} s after the snap`; show(clock, Math.min(second ? span(t, go - 0.1, go + 0.1) : Math.min(span(t, one - 0.1, one + 0.1), 1 - swap), leave));
    const grow = (from: number) => `scale(${land(t, from)})`; for (const e of [n1, n2]) e.style.transformOrigin = "0 60%";
    show(n1, Math.min(span(t, three, three + 0.08), 1 - swap), grow(three)); show(n2, Math.min(span(t, four, four + 0.08), leave), grow(four));
    show(unit, Math.min(t < now + 0.3 ? Math.min(span(t, three + 0.1, three + 0.3), 1 - swap) : span(t, four + 0.1, four + 0.3), leave));
    show(ask, span(t, much - 0.5, much - 0.2));
    field.tick();
    for (const [e, m] of [[a, g], [b, k]] as const) { const [x, y] = on2d(m.group.position.x + 0.9, 2.45, m.group.position.z); show(e, span(t, combine - 0.6, combine - 0.3), `translate(${x}px,${y}px) translate(-50%,-100%)`); }
  };
}

function lanes() {
  const go = word("s3", "twenty-four"), avg = word("s3", "sixteen"), L = data.leads, x = (i: number) => 214 + i * 50, zero = 742, y = (inches: number) => zero - inches * 14.5;
  const zones = [0, 12, 24, 36]; for (let i = 0; i < 3; i++) svg("rect", { x: 160, width: 1310, y: y(zones[i + 1]), height: 12 * 14.5, fill: i % 2 ? "#1d6140" : "#236d48" });
  zones.slice(1, 3).forEach((v) => { svg("rect", { x: 160, y: y(v) - 1.5, width: 1310, height: 3, fill: "#fff", opacity: 0.55 }); svg("text", { x: 142, y: y(v) + 11, "text-anchor": "end", "font-size": 32, "font-weight": 700 }, String(v)); });
  const strips = L.map((_, i) => svg("rect", { x: x(i) - 6, width: 12, y: zero, height: 0, fill: "#ffd23c" }));
  svg("rect", { x: 160, y: zero - 3, width: 1310, height: 6, fill: "#fff" });
  L.forEach((_, i) => svg("circle", { cx: x(i), cy: zero, r: 14, fill: "#1d6140", stroke: "#fff", "stroke-width": 5 }));
  const tops = L.map((v, i) => svg("circle", { cx: x(i), cy: zero, r: 17, fill: v < 1 ? "#cfe3d7" : "#ffd23c" }));
  svg("text", { x: 160, y: 806, "font-size": 30 }, "The same man, guessing"); svg("text", { x: 1470, y: 806, "font-size": 30, "text-anchor": "end", style: "fill:#cfe3d7" }, "Each lane is one edge rusher, averaged over his real passes");
  svg("text", { x: 160, y: 200, "font-size": 30, style: "fill:#cfe3d7" }, "Inches ahead of himself, 1.5 s after the snap");
  const head = add("24 of 25 are ahead", "left:160px;top:84px;max-width:900px;transform-origin:0 50%", "head"), line = svg("rect", { x: 160, y: y(16.24) - 2, width: 0, height: 4, fill: "#fff" }), lab = add("16 inches on average", `left:0`, "tag"); lab.style.background = "#fff";
  return (t: number) => {
    L.forEach((v, i) => { const h = v * out(span(t, go - 0.45 + i * 0.022, go + 0.45 + i * 0.022)); set(strips[i], { y: y(Math.max(0, h)), height: Math.max(0, h) * 14.5 }); set(tops[i], { cy: y(h) }); });
    show(head, span(t, go, go + 0.12), `scale(${mix(0.9, 1, land(t, go))})`);
    const a = ease(span(t, avg - 0.35, avg + 0.35)); set(line, { width: 1310 * a }); show(lab, span(t, avg, avg + 0.15), `translate(186px,${y(16.24) - 62}px)`);
  };
}

function price() {
  const P = data.price, lo = word("s4", "combine"), third = word("s4", "third"), answer = word("s4", "answer"), counts = word("s4", "count"), every = word("s4", "every");
  const fs = P.men.map((m) => m[0]), vs = P.men.map((m) => m[1]), f0 = Math.min(...fs) - 0.1, f1 = Math.max(...fs) + 0.1, v0 = Math.min(...vs) - 0.08, v1 = Math.max(...vs) + 0.06;
  const X = (f: number) => mix(650, 1500, (f - f0) / (f1 - f0)), Y = (v: number) => mix(760, 110, (v - v0) / (v1 - v0)), fit = (f: number) => P.base + P.slope * f;
  const one = svg("g", {}), into = (g: SVGElement, e: SVGElement) => { g.append(e); return e; };
  into(one, svg("rect", { x: 650, y: 760, width: 850, height: 5, fill: "#fff" })); into(one, svg("text", { x: 1500, y: 812, "font-size": 30, "text-anchor": "end" }, "Faster at the Combine")); 
  into(one, svg("text", { x: 0, y: 0, "font-size": 30, "text-anchor": "end", transform: "translate(628 110) rotate(-90)" }, "Faster off the snap"));
  const dots = P.men.map(([f, v, n]) => into(one, svg("circle", { cx: X(f), cy: Y(v), r: 6 + Math.sqrt(n) / 2.3, fill: "#fff", "fill-opacity": 0.32, stroke: "#fff", "stroke-width": 2.5 })));
  const line = into(one, svg("line", { x1: X(f0), y1: Y(fit(f0)), x2: X(f0), y2: Y(fit(f0)), stroke: "#cfe3d7", "stroke-width": 4 }));
  const a = P.from, base = fit(a), up = into(one, svg("line", { stroke: "#ffd23c", "stroke-width": 11, "stroke-linecap": "round" })), side = into(one, svg("line", { stroke: "#ffd23c", "stroke-width": 11, "stroke-linecap": "round" }));
  const man = into(one, svg("circle", { cx: X(a), cy: Y(base), r: 15, fill: "#ffd23c" })), end = into(one, svg("circle", { cx: X(a + P.price), cy: Y(base + P.speed), r: 15, fill: "#1d6140", stroke: "#ffd23c", "stroke-width": 6 }));
  const know = into(one, svg("text", { x: X(a) - 26, y: Y(base + P.speed / 2) + 10, "font-size": 34, "font-weight": 700, "text-anchor": "end" }, "Knowing"));
  const n = add("0.33", "top:330px;color:#ffd23c", "num"), what = add("yards per second of Combine top speed", "top:500px;max-width:400px", "sub"), head = add("What the head start is worth", "top:150px;max-width:460px", "head");
  // The same price, counted five ways.
  const two = svg("g", {}), Z = (v: number) => mix(700, 1500, (v + 0.35) / 1.8), row = (i: number) => 280 + i * 106;
  const tick = (v: number) => { into(two, svg("rect", { x: Z(v) - (v ? 1.5 : 2.5), y: 210, width: v ? 3 : 5, height: 560, fill: "#fff", opacity: v ? 0.35 : 1 })); into(two, svg("text", { x: Z(v), y: 815, "font-size": 32, "font-weight": 700, "text-anchor": "middle" }, v ? v.toFixed(1) : "0")); }; [0, 0.5, 1].forEach(tick);
  const rows = P.rows.map(([name, v, l, h], i) => {
    const mine = i === 0, g = svg("g", {}), color = mine ? "#ffd23c" : "#fff"; two.append(g);
    into(g, svg("text", { x: 660, y: row(i) + 10, "font-size": 29, "font-weight": mine ? 700 : 500, "text-anchor": "end" }, String(name)));
    into(g, svg("rect", { x: Z(+l), y: row(i) - 4, width: Z(+h) - Z(+l), height: 8, rx: 4, fill: color, opacity: 0.55 })); const c = into(g, svg("circle", { id: ["ours", "", "", "high", "low"][i], cx: Z(+v), cy: row(i), r: mine ? 19 : 15, fill: color }));
    into(g, svg("text", { x: Z(+h) + 18, y: row(i) + 11, "font-size": 32, "font-weight": 700 }, (+v).toFixed(2).replace("-", "\u2212"))); return { g, c };
  });
  const ways = add("The same question, counted five ways", "left:92px;top:84px;max-width:900px", "head"), foot = add("Yards per second of Combine top speed. Lines are 90% ranges.", "left:700px;top:838px;max-width:900px;font-size:26px", "sub");
  return (t: number) => {
    const gone = 1 - span(t, answer - 0.3, answer), come = span(t, answer - 0.05, answer + 0.25);
    show(one, gone); show(two, come); for (const e of [ways, foot]) show(e, come); show(head, Math.min(span(t, 0.05, 0.3), gone));
    const quiet = 1 - 0.72 * span(t, lo + 0.8, lo + 1.3); dots.forEach((d, i) => show(d, span(t, 0.1 + i * 0.015, 0.35 + i * 0.015) * quiet));
    const l = ease(span(t, lo - 0.1, lo + 0.9)); set(line, { x2: X(mix(f0, f1, l)), y2: Y(fit(mix(f0, f1, l))) });
    const u = ease(span(t, lo + 1.0, lo + 1.7)), s = ease(span(t, third - 0.7, third + 0.05)); show(man, span(t, lo + 0.8, lo + 1)); show(know, span(t, lo + 1.3, lo + 1.6));
    set(up, { x1: X(a), x2: X(a), y1: Y(base), y2: Y(base + P.speed * u) }); show(up, u > 0 ? 1 : 0); set(side, { x1: X(a), x2: X(a + P.price * s), y1: Y(base + P.speed), y2: Y(base + P.speed) }); show(side, s > 0 ? 1 : 0); show(end, span(t, third, third + 0.15));
    n.style.transformOrigin = "0 60%"; show(n, Math.min(span(t, third, third + 0.08), gone), `scale(${land(t, third)})`); show(what, Math.min(span(t, third + 0.15, third + 0.35), gone));
    rows.forEach(({ g }, i) => { const from = i ? mix(counts - 0.5, every, (i - 1) / 3) : answer; const v = out(span(t, from, from + 0.4)); show(g, v, `translate(${(1 - v) * -24}px,0)`); });
  };
}

function ending() {
  const h = word("s8", "head"), legs = word("s8", "legs"), knew = word("s8", "knew");
  const mark = add('<img src="/icon.svg" width="112" height="112" alt="">', "top:250px;transform-origin:0 100%", ""), name = add("Head Start", "top:246px;left:232px;font-size:104px;max-width:none", "head");
  const a = add("His legs did not change.", "top:420px;font-size:44px;max-width:none;color:#cfe3d7", "head"), b = add("What he knew did.", "top:478px;font-size:44px;max-width:none", "head"), url = add("head-start-snap.pages.dev", "top:600px;font-size:38px;font-weight:700;color:#ffd23c;max-width:none", "sub");
  return (t: number) => {
    field.look({ ...LANE, wide: 5.6 + 0.35 * ease(t / 5), around: -24 + 5 * ease(t / 5.5), room: [0.46, 0.08, 1, 0.98] });
    const run = out(span(t, 0.1, 1.5)), { guess: g, know: k } = field.race; g.group.position.x = along(guess, run); k.group.position.x = along(know, run); g.group.rotation.y = k.group.rotation.y = 0; field.touch(); field.tick();
    show(mark, span(t, h - 0.1, h + 0.1), `scale(${land(t, h - 0.1)})`); show(name, span(t, h, h + 0.2)); show(a, span(t, legs - 0.2, legs + 0.1)); show(b, span(t, knew - 0.3, knew)); show(url, span(t, knew + 0.6, knew + 0.9));
  };
}

const SCENES = { opening, lanes, price, ending };
const FIELD = ["opening", "ending"];
const film = {
  async load(name: keyof typeof SCENES, given: Cues) { cues = given; await document.fonts.load("700 40px Saira"); await document.fonts.load("500 40px Saira"); if (FIELD.includes(name)) await makeField(); else $<HTMLCanvasElement>("#c").hidden = true; draw = SCENES[name](); draw(0); },
  play() { start = performance.now(); const loop = () => { draw!((performance.now() - start) / 1000); requestAnimationFrame(loop); }; requestAnimationFrame(loop); },
  at(t: number) { draw!(t); },
};
Object.assign(window, { film });
