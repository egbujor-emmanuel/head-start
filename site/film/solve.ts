// The part cards, and part 2: how likely a pass was, the race in inches, and the price.
import data from "./data.json";
import { $, add, ease, field, hand, into, land, mix, on2d, out, part, PARTS, show, set, sound, span, step, svg, word, type Draw } from "./kit";
import type { Rig } from "../src/stage/Stage";

/** One and a half seconds between parts: five stops along a yard line, and the one we reach. */
export const card = (i: number) => (): Draw => {
  const x = (k: number) => 92 + 33 + k * 337, y = 590; sound("pop", 0.42);
  svg("rect", { x: 92, y: y - 3, width: x(4) - x(0) + 66, height: 6, fill: "#fff", opacity: 0.5 }); const done = svg("rect", { x: 92, y: y - 3, width: 0, height: 6, fill: "#ffd23c" });
  PARTS.forEach((p, k) => { svg("rect", { x: x(k) - 3, y: y - 24, width: 6, height: 48, fill: "#fff" }); svg("text", { x: x(k) - 33, y: y + 84, "font-size": 32, "font-weight": k === i ? 700 : 500, style: k === i ? "fill:#fff" : "fill:#cfe3d7" }, p); });
  const disc = svg("circle", { r: 33, cy: y, fill: "#ffd23c" }), n = svg("text", { y: y + 15, "font-size": 42, "font-weight": 700, "text-anchor": "middle", style: "fill:#14231b" }), name = add(PARTS[i], "top:270px;font-size:150px;max-width:none;transform-origin:0 60%", "head");
  return (t) => { const v = ease(span(t, 0.05, 0.5)), at = mix(x(i - 1), x(i), v); set(disc, { cx: at }); set(n, { x: at }); n.textContent = String(v < 0.5 ? i : i + 1); set(done, { width: at - 92 }); show(name, span(t, 0.12, 0.32), `scale(${mix(0.94, 1, land(t, 0.12)) + 0.012 * t})`); };
};

const BOARD: Rig = { x: 6, y: 0, z: 0, around: -7, above: 57, wide: 119, deep: 60, room: [0.385, 0.1, 0.985, 0.87] };
export function odds(): Draw {
  const three = word("h1", "three"), one = word("h1", "one"), likely = word("h1", "likely"), down = word("h1", "down"), far = word("h1", "distance"), score = word("h1", "score"), clock = word("h1", "clock");
  part(1); const brand = add('<img src="/icon.svg" width="96" height="96" alt=""><span>Head Start</span>', "top:150px;display:flex;gap:26px;align-items:center;font-size:100px;max-width:none;transform-origin:0 60%", "head");
  const steps = [step(1, "How likely was a pass?", 330, 900), step(2, "Race each man against himself", 424, 900), step(3, "Put a price on it", 518, 900)]; sound("pop", three - 0.1, likely + 0.1);
  const FACTS = [["Down", "1st"], ["Distance", "10"], ["Score", "Down 10", "Down 15"], ["Clock", "2nd quarter", "5 min left"]], at = [down, far, score, clock], top = (i: number) => 296 + i * 96;
  const rows = FACTS.map(([k, v], i) => ({ name: add(k, `top:${top(i) + 11}px`, "sub"), key: add(v, `top:${top(i)}px;left:270px`, "key") })), tag = add("", "background:#ffd23c;font-size:46px", "tag");
  const flip = [99, 99, score + 0.3, clock + 0.35], point = hand([[down - 0.9, 700, 720], [down, 372, top(0) + 44], [down + 0.35, 372, top(0) + 44], [far, 372, top(1) + 44], [far + 0.3, 372, top(1) + 44], [score + 0.1, 400, top(2) + 44], [score + 0.6, 400, top(2) + 44], [clock + 0.15, 400, top(3) + 44], [clock + 0.8, 400, top(3) + 44], [clock + 2.2, 520, top(3) + 90]], [flip[2], flip[3]]);
  field.crowd(0); field.put(0.5, 0.5, false); const { others, plan } = field.board; sound("pop", clock + 1.15);
  return (t) => {
    const go = ease(span(t, clock + 0.4, clock + 1.2)), chance = mix(speedOdds[0], speedOdds[1], go), in_ = out(span(t, likely - 0.2, likely + 0.35));
    others.group.visible = false; field.strip.visible = false; plan.group.position.set(100 * chance - 50, 26 * (1 - in_), 0); plan.group.visible = in_ > 0; plan.skin.userData.fill.value = chance;
    field.look({ ...BOARD, around: BOARD.around + 2.5 * Math.sin(t / 4), wide: BOARD.wide - 5 * ease(t / 14) }); field.tick(); show($<HTMLCanvasElement>("#c"), span(t, one - 0.1, one + 0.4));
    show(brand, Math.min(span(t, 0.05, 0.25), 1 - span(t, one - 0.35, one - 0.05)), `scale(${land(t, 0)})`);
    const up = ease(span(t, one - 0.25, one + 0.4)); steps.forEach((e, i) => show(e, Math.min(span(t, three - 0.35 + i * 0.16, three - 0.1 + i * 0.16), i ? 1 - span(t, one - 0.3, one) : 1), `translate(${(1 - out(span(t, three - 0.35 + i * 0.16, three + i * 0.16))) * -24}px,${i ? 0 : -218 * up}px)`));
    rows.forEach(({ name, key }, i) => { const v = span(t, one + 0.7 + i * 0.12, one + 1 + i * 0.12), hot = t >= at[i] - 0.05 && t < (at[i + 1] ?? 99) - 0.05; for (const e of [name, key]) show(e, v); key.textContent = FACTS[i][t >= flip[i] ? 2 : 1]; key.style.background = hot ? "#ffd23c" : "#fff"; key.style.transform = `scale(${1 + 0.05 * Math.sin(Math.PI * span(t, flip[i], flip[i] + 0.3))})`; });
    const [x, y] = on2d(plan.group.position.x + 6, 16 + plan.group.position.y, 0); tag.textContent = `${100 * speedOdds[go > 0.5 ? 1 : 0]}%`; show(tag, Math.min(span(t, likely + 0.2, likely + 0.4), 3 * Math.abs(go - 0.5) - 0.3), `translate(${x}px,${y}px) translate(-50%,-100%)`);
    point(t);
  };
}
/** The chance of a pass on the two plays of part 1, from the entry. */
const speedOdds = [0.5, 0.91];

export function lanes(): Draw {
  const go = word("h2", "twenty-four"), avg = word("h2", "sixteen"), L = data.leads, x = (i: number) => 214 + i * 50, zero = 700, y = (inches: number) => zero - inches * 13.4;
  part(1); sound("pop", go, avg);
  const zones = [0, 12, 24, 36]; for (let i = 0; i < 3; i++) svg("rect", { x: 160, width: 1310, y: y(zones[i + 1]), height: 12 * 13.4, fill: i % 2 ? "#1d6140" : "#236d48" });
  zones.slice(1, 3).forEach((v) => { svg("rect", { x: 160, y: y(v) - 1.5, width: 1310, height: 3, fill: "#fff", opacity: 0.55 }); svg("text", { x: 142, y: y(v) + 11, "text-anchor": "end", "font-size": 32, "font-weight": 700 }, String(v)); });
  const strips = L.map((_, i) => svg("rect", { x: x(i) - 6, width: 12, y: zero, height: 0, fill: "#ffd23c" }));
  svg("rect", { x: 160, y: zero - 3, width: 1310, height: 6, fill: "#fff" });
  L.forEach((_, i) => svg("circle", { cx: x(i), cy: zero, r: 14, fill: "#1d6140", stroke: "#fff", "stroke-width": 5 }));
  const tops = L.map((v, i) => svg("circle", { cx: x(i), cy: zero, r: 17, fill: v < 1 ? "#cfe3d7" : "#ffd23c" }));
  svg("text", { x: 160, y: 762, "font-size": 30 }, "Guessing"); svg("text", { x: 1470, y: 762, "font-size": 30, "text-anchor": "end", style: "fill:#cfe3d7" }, "Each lane is one edge rusher, averaged over his real passes");
  svg("text", { x: 92, y: 196, "font-size": 30, style: "fill:#cfe3d7" }, "Inches ahead of himself when he knows, 1.5 s after the snap");
  const head = add("24 of 25 are ahead", "top:92px;max-width:900px;transform-origin:0 50%", "head"), line = svg("rect", { x: 160, y: y(16.24) - 2, width: 0, height: 4, fill: "#fff" }), lab = add("16 inches on average", "left:0", "tag"); lab.style.background = "#fff";
  return (t) => {
    L.forEach((v, i) => { const h = v * out(span(t, go - 0.45 + i * 0.022, go + 0.45 + i * 0.022)); set(strips[i], { y: y(Math.max(0, h)), height: Math.max(0, h) * 13.4 }); set(tops[i], { cy: y(h) }); });
    show(head, span(t, go, go + 0.12), `scale(${mix(0.9, 1, land(t, go))})`);
    const a = ease(span(t, avg - 0.35, avg + 0.35)); set(line, { width: 1310 * a }); show(lab, span(t, avg, avg + 0.15), `translate(186px,${y(16.24) - 62}px)`);
  };
}

export function price(): Draw {
  const P = data.price, lo = word("h3", "price"), lift = word("h3", "knowing"), third = word("h3", "third"), main = word("h3", "main"), entry = word("h3", "entry"), counts = word("h3", "count"), differently = word("h3", "differently");
  part(1); sound("pop", third);
  const fs = P.men.map((m) => m[0]), vs = P.men.map((m) => m[1]), f0 = Math.min(...fs) - 0.1, f1 = Math.max(...fs) + 0.1, v0 = Math.min(...vs) - 0.08, v1 = Math.max(...vs) + 0.06, floor = 726;
  const X = (f: number) => mix(690, 1500, (f - f0) / (f1 - f0)), Y = (v: number) => mix(floor, 100, (v - v0) / (v1 - v0)), fit = (f: number) => P.base + P.slope * f;
  const one = svg("g", {});
  into(one, svg("rect", { x: 690, y: floor, width: 810, height: 5, fill: "#fff" })); into(one, svg("text", { x: 1500, y: floor + 48, "font-size": 30, "text-anchor": "end" }, "Faster at the Combine"));
  into(one, svg("text", { x: 0, y: 0, "font-size": 30, "text-anchor": "end", transform: "translate(668 100) rotate(-90)" }, "Faster off the snap"));
  const dots = P.men.map(([f, v, n]) => into(one, svg("circle", { cx: X(f), cy: Y(v), r: 6 + Math.sqrt(n) / 2.3, fill: "#fff", "fill-opacity": 0.32, stroke: "#fff", "stroke-width": 2.5 })));
  const line = into(one, svg("line", { x1: X(f0), y1: Y(fit(f0)), x2: X(f0), y2: Y(fit(f0)), stroke: "#cfe3d7", "stroke-width": 4 }));
  const a = P.from, base = fit(a), gold = { stroke: "#ffd23c", "stroke-width": 11, "stroke-linecap": "round" }, up = into(one, svg("line", gold)), side = into(one, svg("line", gold));
  const man = into(one, svg("circle", { cx: X(a), cy: Y(base), r: 15, fill: "#ffd23c" })), end = into(one, svg("circle", { cx: X(a + P.price), cy: Y(base + P.speed), r: 15, fill: "#1d6140", stroke: "#ffd23c", "stroke-width": 6 }));
  const know = into(one, svg("text", { x: X(a) - 26, y: Y(base + P.speed / 2) + 10, "font-size": 34, "font-weight": 700, "text-anchor": "end" }, "Knowing"));
  const head = step(3, "Put a price on it", 112), n = add("0.33", "top:330px;color:#ffd23c;transform-origin:0 60%", "num"), what = add("yards per second of Combine top speed", "top:500px;max-width:400px", "sub");
  // The same price, counted five ways.
  const two = svg("g", {}), Z = (v: number) => mix(700, 1500, (v + 0.35) / 1.8), row = (i: number) => 262 + i * 94;
  const tick = (v: number) => { into(two, svg("rect", { x: Z(v) - (v ? 1.5 : 2.5), y: 205, width: v ? 3 : 5, height: 490, fill: "#fff", opacity: v ? 0.35 : 1 })); into(two, svg("text", { x: Z(v), y: 738, "font-size": 32, "font-weight": 700, "text-anchor": "middle" }, v ? v.toFixed(1) : "0")); }; [0, 0.5, 1].forEach(tick);
  const rows = P.rows.map(([name, v, l, h], i) => {
    const mine = i === 0, g = svg("g", {}), color = mine ? "#ffd23c" : "#fff"; two.append(g);
    into(g, svg("text", { x: 660, y: row(i) + 10, "font-size": 29, "font-weight": mine ? 700 : 500, "text-anchor": "end" }, String(name)));
    into(g, svg("rect", { x: Z(+l), y: row(i) - 4, width: Z(+h) - Z(+l), height: 8, rx: 4, fill: color, opacity: 0.55 })); into(g, svg("circle", { cx: Z(+v), cy: row(i), r: mine ? 19 : 15, fill: color }));
    into(g, svg("text", { x: Z(+h) + 18, y: row(i) + 11, "font-size": 32, "font-weight": 700 }, (+v).toFixed(2).replace("-", "\u2212"))); return g;
  });
  const ways = add("The same question, counted five ways", "top:98px;max-width:900px", "head"), foot = add("Yards per second of Combine top speed. Lines are 90% ranges.", "left:700px;top:752px;max-width:900px;font-size:26px", "sub"), swap = main - 0.35;
  const point = hand([[swap + 0.1, 1240, 560], [main + 0.45, Z(0.33) + 8, row(0) + 10], [entry, Z(0.33) + 8, row(0) + 10], [counts - 0.1, Z(0.96) + 8, row(3) + 10], [differently + 0.1, Z(0.96) + 8, row(3) + 10], [differently + 0.7, Z(-0.08) + 8, row(4) + 10], [99, Z(-0.08) + 8, row(4) + 10]]);
  return (t) => {
    const gone = 1 - span(t, swap - 0.3, swap), come = span(t, swap - 0.05, swap + 0.25);
    show(one, gone); show(two, come); for (const e of [ways, foot]) show(e, come); show(head, gone);
    const quiet = 1 - 0.72 * span(t, lift - 0.2, lift + 0.3); dots.forEach((d, i) => show(d, span(t, 0.1 + i * 0.03, 0.35 + i * 0.03) * quiet));
    const l = ease(span(t, lo - 0.3, lo + 0.8)); set(line, { x2: X(mix(f0, f1, l)), y2: Y(fit(mix(f0, f1, l))) });
    const u = ease(span(t, lift, lift + 0.6)), s = ease(span(t, third - 0.6, third + 0.05)); show(man, span(t, lift - 0.2, lift)); show(know, span(t, lift + 0.2, lift + 0.5));
    set(up, { x1: X(a), x2: X(a), y1: Y(base), y2: Y(base + P.speed * u) }); show(up, u > 0 ? 1 : 0); set(side, { x1: X(a), x2: X(a + P.price * s), y1: Y(base + P.speed), y2: Y(base + P.speed) }); show(side, s > 0 ? 1 : 0); show(end, span(t, third, third + 0.15));
    show(n, Math.min(span(t, third, third + 0.08), gone), `scale(${land(t, third)})`); show(what, Math.min(span(t, third + 0.15, third + 0.35), gone));
    rows.forEach((g, i) => { const from = i ? mix(entry, counts, (i - 1) / 3) : swap; const v = out(span(t, from, from + 0.4)); show(g, v, `translate(${(1 - v) * -24}px,0)`); }); point(t);
  };
}
