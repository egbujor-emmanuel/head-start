// Part 1, and the speed bar that comes back for the scout in part 4.
import * as THREE from "three";
import { COLOR, plastic } from "../src/stage/pieces";
import type { Rig } from "../src/stage/Stage";
import { add, ease, EDGE, field, guess, hand, know, land, LINE, mix, out, part, pin, play, show, sound, span, speeds, step, svg, set, turn, word, type Draw } from "./kit";

export function problem(): Draw {
  const job = word("p1", "job"), reach = word("p1", "reach"), throws = word("p1", "throws"), so = word("p1", "so"), starts = word("p1", "start");
  const twice = word("p2", "twice"), pass = word("p2", "pass"), three = word("p2", "three"), late = word("p2", "late"), knows = word("p2", "knows"), sure = word("p2", "pass", 2), four = word("p2", "four"), but = word("p2", "but");
  sound("pop", three, four);
  const name = part(0); name.style.transformOrigin = "0 50%";
  const rusher = add("Edge rusher", "background:#ffd23c", "tag"), qb = add("Quarterback", "background:#fff", "tag");
  const one = add("Second quarter,<br>1st and 10", "top:150px", "head"), nobody = add("Run or pass? Nobody can tell.", "top:292px", "sub");
  const two = add("Five minutes left,<br>down 15", "top:150px", "head"), all = add("Everyone knows it's a pass.", "top:292px", "sub");
  const clock = add("", "top:446px;font-variant-numeric:tabular-nums", "sub"), unit = add("yards per second", "top:650px", "sub");
  const a = add(speeds[0].toFixed(2), "top:510px;font-size:138px", "num"), b = add(speeds[1].toFixed(2), "top:510px;left:372px;font-size:138px;color:#ffd23c", "num"); for (const e of [a, b]) e.style.transformOrigin = "0 60%";
  // Each run: when it is snapped, when it stops, how far it gets, then when the players go back.
  const runs = [{ from: job, to: throws + 0.1, far: 2.42, back: so }, { from: starts - 0.1, to: starts + 1.4, far: 1.5, back: but }, { from: pass, to: three, far: 1, back: late }, { from: sure, to: four, far: 1, back: 99 }];
  return (t) => {
    const n = runs.findLastIndex((r) => t >= r.from), r = runs[Math.max(0, n)], p = n < 0 ? 0 : r.far * span(t, r.from, r.to) * (1 - ease(span(t, r.back, r.back + 0.6)));
    play(p, n === 3 ? know : guess, t < twice ? 1 - ease(span(t, but, but + 0.6)) : ease(span(t, knows - 0.4, knows + 0.3)));
    const near = ease(span(t, so, so + 1.2)), close = ease(span(t, sure - 0.8, four + 0.4)), wide = ease(span(t, late - 0.1, late + 0.9));
    const rig = turn(LINE, EDGE, 0.15 * span(t, 0, throws) + 0.6 * near - 0.35 * wide + 0.6 * close); const up = ease(span(t, job + 0.35, job + 1.05)), [left, ...rest] = rig.room;
    field.look({ ...rig, around: rig.around + 3 * Math.sin(t / 4), room: [mix(0.5, left, up), ...rest] }); field.tick();
    // The part's name fills the space at first, then moves up to its place in the corner.
    show(name, 1, `translate(0,${mix(330, 0, up)}px) scale(${mix(3.6, 1, up)})`);
    const you = field.you.group.position, qp = field.passer.position, seen = 1 - span(t, throws + 0.3, throws + 0.6);
    pin(rusher, you.x + 0.1, 2.35, you.z, Math.min(span(t, 0.55, 0.8), 1 - span(t, reach + 0.3, reach + 0.6))); pin(qb, qp.x, 2.75, qp.z, Math.min(span(t, reach + 0.1, reach + 0.35), seen));
    const gone = 1 - span(t, late - 0.05, late + 0.25);
    for (const e of [one, nobody]) show(e, Math.min(span(t, twice, twice + 0.3), gone)); show(two, span(t, late + 0.2, late + 0.5)); show(all, span(t, knows - 0.3, knows));
    clock.textContent = `${Math.min(1, p).toFixed(2)} s after the snap`; show(clock, n < 2 ? 0 : n === 2 ? Math.min(span(t, pass, pass + 0.2), gone) : span(t, sure, sure + 0.2));
    show(a, span(t, three, three + 0.08), `scale(${land(t, three)})`); show(b, span(t, four, four + 0.08), `scale(${land(t, four)})`); show(unit, span(t, three + 0.1, three + 0.3));
  };
}

// ---- the scout and the coach, and one speed drawn as a bar -----------------------
const SCALE = 250, LEFT = 262, TALL = 70, THERE = -200;
function person(kind: "scout" | "coach"): THREE.Group {
  const g = new THREE.Group(), skin = plastic(kind === "scout" ? COLOR.offense : COLOR.ink), face = plastic(COLOR.offense), trim = plastic(kind === "scout" ? COLOR.ink : COLOR.know);
  const put = (geo: THREE.BufferGeometry, mat: THREE.Material, x = 0, y = 0, z = 0) => { const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.castShadow = true; m.receiveShadow = true; g.add(m); return m; };
  const side = [[0, 0], [0.5, 0], [0.53, 0.05], [0.53, 0.13], [0.47, 0.2], [0.36, 0.42], [0.27, 0.75], [0.21, 1.08], [0.3, 1.16], [0.3, 1.22], [0.14, 1.28], [0, 1.28]].map(([x, y]) => new THREE.Vector2(x, y));
  put(new THREE.LatheGeometry(side, 48), skin); put(new THREE.SphereGeometry(0.33, 40, 28), face, 0, 1.55);
  if (kind === "scout") { // a brimmed hat, and a stopwatch on his chest
    put(new THREE.CylinderGeometry(0.52, 0.52, 0.045, 48), trim, 0, 1.74).rotation.x = -0.08; put(new THREE.CylinderGeometry(0.27, 0.32, 0.27, 40), trim, 0, 1.89).rotation.x = -0.08;
    put(new THREE.CylinderGeometry(0.17, 0.17, 0.06, 36).rotateX(Math.PI / 2), trim, 0.06, 0.82, 0.3); put(new THREE.CylinderGeometry(0.13, 0.13, 0.07, 36).rotateX(Math.PI / 2), plastic("#ffffff"), 0.06, 0.82, 0.305);
    put(new THREE.BoxGeometry(0.02, 0.1, 0.02), plastic("#d0342c"), 0.075, 0.85, 0.345).rotation.z = -0.6; put(new THREE.CylinderGeometry(0.03, 0.03, 0.07, 16), trim, 0.06, 1.01, 0.3);
  } else { // a cap, and a headset
    put(new THREE.SphereGeometry(0.35, 40, 20, 0, Math.PI * 2, 0, Math.PI / 2), trim, 0, 1.6); put(new THREE.CylinderGeometry(0.29, 0.29, 0.04, 40), trim, 0, 1.63, 0.3);
    const ink = plastic(COLOR.ink); for (const x of [-0.34, 0.34]) put(new THREE.CylinderGeometry(0.11, 0.11, 0.08, 28).rotateZ(Math.PI / 2), ink, x, 1.52, 0);
    put(new THREE.TorusGeometry(0.37, 0.025, 12, 40, Math.PI), ink, 0, 1.55, 0); const boom = put(new THREE.CapsuleGeometry(0.02, 0.26, 6, 12), ink, -0.24, 1.41, 0.24); boom.rotation.set(Math.PI / 2, 0, -0.75);
  }
  g.visible = false; field.scene.add(g); return g;
}
const ROOM: Rig = { x: THERE, y: 1.02, z: 0, around: 0, above: 14, wide: 1, deep: 2.75, room: [0, 0.5, 1, 0.9] };
/** Stands a figure at a place across the screen, dropping in like a game piece. */
const stand = (g: THREE.Group, px: number, t: number, from: number, sway = 0) => { const v = span(t, from, from + 0.35); g.visible = v > 0; g.position.set(THERE + ((px - 800) / 900) * (2.75 / 0.4), 1.6 * (1 - out(v)), 0); g.rotation.y = 0.35 + sway; };
const bar = (y: number, fill: string) => { const e = svg("rect", { x: LEFT, y, width: 0, height: TALL, fill }); return e; };
const X = (speed: number) => LEFT + speed * SCALE;
const text = (s: string, x: number, y: number, size: number, more: Record<string, string | number> = {}) => svg("text", { x, y, "font-size": size, "font-weight": 700, ...more }, s);

export function people(): Draw {
  const legs = word("p3", "legs"), so = word("p3", "so"), two = word("p3", "two"), folk = word("p3", "people"), scout = word("p3", "scout"), much = word("p3", "much"), man = word("p3", "man", 2), coach = word("p3", "coach"), which = word("p3", "which"), coming = word("p3", "coming");
  const [s, c] = [person("scout"), person("coach")]; part(0); sound("pop", two + 0.1, folk + 0.35);
  const top = 150, low = 262, yellow = bar(low, "#ffd23c"), white = bar(top, "#fff"), n1 = text("3.59", X(3.59) + 20, top + 52, 54), n2 = text("4.07", X(4.07) + 20, low + 52, 54);
  const l1 = text("Nobody can tell", LEFT + 24, top + 46, 32, { style: "fill:#14231b" }), l2 = text("Everyone knows it's a pass", LEFT + 24, low + 46, 32, { style: "fill:#14231b" });
  const manT = text("The man", LEFT + 24, low + 46, 32, { style: "fill:#14231b" }), knowT = text("Knowing", X(4.07), low - 20, 32, { "text-anchor": "end" });
  const disc = svg("circle", { r: 33, cy: low + TALL / 2, fill: "#14231b", stroke: "#fff", "stroke-width": 4 }), q = text("?", 0, low + TALL / 2 + 15, 44, { "text-anchor": "middle" });
  const ask1 = add("How much of this<br>is the man?", "left:420px;top:548px;font-size:42px", "head"), ask2 = add("Which plays should<br>my men see coming?", "left:1078px;top:548px;font-size:42px", "head");
  const cards = [0, 1, 2, 3].map((i) => { const g = svg("g", {}); g.append(svg("rect", { x: -34, y: -26, width: 68, height: 52, rx: 4, fill: "#fff" }), text("?", 0, 15, 40, { "text-anchor": "middle", style: "fill:#14231b" })); return { g, x: 1112 + i * 88 }; });
  const grab = much - 0.35, drop = man + 0.4;
  /** Where the cut is: nobody knows, so the pointer tries it here and there. */
  const cutAt = (t: number) => { const k = [[grab, 3.59], [grab + 0.75, 2.75], [grab + 1.45, 3.8], [drop, 3.25]]; let v = 3.59; for (let i = 0; i < 3; i++) if (t >= k[i][0]) v = mix(k[i][1], k[i + 1][1], ease(span(t, k[i][0], k[i + 1][0]))); return v; };
  const point = hand([[scout - 0.5, 980, 480], [grab - 0.1, X(3.59) + 6, low + 52], [grab, (t) => X(cutAt(t)) + 6, low + 52], [drop, (t) => X(cutAt(t)) + 6, low + 52], [drop + 0.12, X(3.25) + 6, low + 52], [which - 0.1, cards[0].x + 10, 712], [which + 0.3, cards[0].x + 10, 712], [coming, cards[3].x + 10, 712], [coming + 9, cards[3].x + 10, 712]], [grab]);
  return (t) => {
    s.position.y = 0; stand(s, 330, t, two - 0.15, 0.12 * Math.sin(t * 1.3)); stand(c, 985, t, folk + 0.1, 0.12 * Math.sin(t * 1.3 + 2)); field.look(ROOM); field.tick();
    const one = ease(span(t, so - 0.1, so + 0.75)), cut = cutAt(t), y = mix(top, low, one);
    set(white, { y, width: (one < 1 ? speeds[0] : cut) * SCALE * out(span(t, 0.05, 0.6)) }); set(yellow, { width: speeds[1] * SCALE * out(span(t, legs - 0.75, legs - 0.1)) });
    show(n1, Math.min(span(t, 0.5, 0.7), 1 - span(t, so - 0.1, so + 0.15))); show(l1, Math.min(span(t, 0.3, 0.6), 1 - span(t, so - 0.1, so + 0.15))); show(n2, span(t, legs - 0.2, legs)); show(l2, Math.min(span(t, legs - 0.5, legs - 0.2), 1 - span(t, so - 0.1, so + 0.15)));
    const named = span(t, so + 0.75, so + 1.05); show(manT, named); show(knowT, named); for (const e of [disc, q]) show(e, named); set(disc, { cx: X(cut) }); set(q, { x: X(cut) });
    show(ask1, span(t, scout + 0.15, scout + 0.45)); show(ask2, span(t, coach + 0.15, coach + 0.45));
    const along = mix(-0.4, 3, ease(span(t, which + 0.3, coming))); cards.forEach(({ g, x }, i) => { const near = t > which ? Math.max(0, 1 - Math.abs(along - i)) : 0; show(g, span(t, coach + 0.35 + i * 0.07, coach + 0.6 + i * 0.07)); g.setAttribute("transform", `translate(${x} ${702 - 14 * near})`); });
    point(t);
  };
}

export function credit(): Draw {
  const rest = word("s2", "rest"), ours = word("s2", "man"), four = word("s2", "four"), three = word("s2", "three", 2), near = word("s2", "close"), what = word("s2", "what");
  const s = person("scout"); part(3); step(3, "Credit the man with the rest", 112, 900); sound("pop", three);
  const y = 262, low = 354, white = bar(y, "#fff"), other = bar(low, "#cfe3d7"), piece = svg("g", {}), cut = 3.71;
  piece.append(svg("rect", { x: 0, y: 0, width: (speeds[1] - cut) * SCALE, height: TALL, fill: "#ffd23c" }));
  const man = text("The man", LEFT + 24, y + 46, 32, { style: "fill:#14231b" }), was = text("The same man, guessing", LEFT + 24, low + 46, 32, { style: "fill:#14231b" }), n = text("4.07", 0, y + 54, 62), n2 = text("3.59", X(speeds[0]) + 20, low + 52, 54), off = text("0.36 knowing", 0, 0, 36);
  const note = add("Write down 3.71,<br>not 4.07.", "left:420px;top:560px;font-size:42px", "head"), grab = four + 0.75, let_ = three + 0.1;
  const at = (t: number) => { const k = ease(span(t, grab, let_)); return [mix(X(cut), 1160, k), mix(y, 585, k) - 26 * Math.sin(k * Math.PI)]; };
  const point = hand([[rest, 1420, 640], [grab - 0.1, X(cut) + 52, y + 44], [grab, (t) => at(t)[0] + 52, (t) => at(t)[1] + 44], [let_, (t) => at(t)[0] + 52, (t) => at(t)[1] + 44], [near - 0.4, 1212, 629], [what + 0.3, X(3.65), low + 46], [what + 3, X(3.65) - 14, low + 50]], [grab]);
  return (t) => {
    stand(s, 330, t, 0.1, 0.12 * Math.sin(t * 1.3)); field.look(ROOM); field.tick();
    const grow = out(span(t, ours - 0.5, ours + 0.2)); set(white, { width: cut * SCALE * grow }); show(man, span(t, ours, ours + 0.3));
    const [px, py] = at(t), k = span(t, grab, let_); piece.setAttribute("transform", `translate(${px} ${py})`); show(piece, span(t, ours + 0.15, ours + 0.35));
    n.textContent = t < three ? "4.07" : "3.71"; set(n, { x: (t < three ? X(4.07) : X(cut)) + 22 }); show(n, t < three ? Math.min(span(t, four - 0.1, four + 0.05), 1 - span(k, 0.25, 0.5)) : span(t, three, three + 0.1));
    set(off, { x: px + 112, y: py + 47 }); show(off, span(k, 0.7, 1));
    set(other, { width: speeds[0] * SCALE * out(span(t, near - 0.1, near + 0.7)) }); show(was, span(t, near + 0.3, near + 0.6)); show(n2, span(t, near + 0.6, near + 0.8)); show(note, span(t, three + 0.7, three + 1));
    point(t);
  };
}
