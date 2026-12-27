import * as THREE from "three";
import { RoomEnvironment } from "three/examples/jsm/environments/RoomEnvironment.js";
import gsap from "gsap";
import { clearing, COLOR, field, fillable, football, ground, loadPoses, plastic, type FillMaterial, type Pose } from "./pieces";
import { at, guess, know } from "../lib/race";
import type { How, Play } from "../lib/game";
import { clamp, isCalm } from "../lib/utils";

/** Where the camera looks, from which side, and how wide a strip of field must fit in its part of the screen. */
export interface Rig { x: number; y: number; z: number; around: number; above: number; wide: number; deep: number; room: [left: number, top: number, right: number, bottom: number] }
export type Shot = "play" | "result" | "race" | "board" | "scout";
interface Actor { group: THREE.Group; stance?: THREE.Mesh; burst: THREE.Mesh; skin: FillMaterial }
type LabelId = "others" | "plan" | "lead" | "you" | "nfl";

const LENS = 26, BOARD_SCALE = 7.2, LANES = { nfl: 16, yours: 20.4 }, HALF = 1.15;
const SPOTS = { line: [-3, -1.5, 0, 1.5, 3], mates: [-2.3, -0.6, 1.1], you: { x: -0.95, z: 4.5 }, passer: { x: 5.2, z: 0 }, back: { x: 5.4, z: -1.9 } };
const deg = Math.PI / 180;

export class Stage {
  private readonly renderer: THREE.WebGLRenderer;
  private readonly scene = new THREE.Scene();
  private readonly camera = new THREE.PerspectiveCamera(LENS, 1, 1, 900);
  private readonly sun = new THREE.DirectionalLight("#fff6e4", 2.35);
  private readonly game = new THREE.Group();
  private readonly line: THREE.Mesh[] = [];
  private passer!: THREE.Mesh; private back!: THREE.Mesh; private ball!: THREE.Mesh; private you!: Actor;
  private race!: { guess: Actor; know: Actor }; private yours!: { guess: Actor; know: Actor }; private board!: { others: Actor; plan: Actor };
  private strip!: THREE.Mesh;
  private readonly dropped = new THREE.Group();
  private rig: Rig = { x: 0, y: 0, z: 0, around: 0, above: 40, wide: 10, deep: 5, room: [0, 0, 1, 1] };
  private readonly labels = new Map<LabelId, HTMLElement>();
  private dirty = true; private size = { w: 1, h: 1 };
  readonly calm = isCalm();
  ready = false;

  constructor(canvas: HTMLCanvasElement) {
    this.renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: "high-performance" });
    this.renderer.shadowMap.enabled = true; this.renderer.shadowMap.type = THREE.PCFShadowMap;
    this.scene.background = new THREE.Color(COLOR.turf);
    const room = new THREE.PMREMGenerator(this.renderer);
    this.scene.environment = room.fromScene(new RoomEnvironment(), 0.04).texture; room.dispose();
    this.scene.environmentIntensity = 0.42;
    this.sun.castShadow = true; this.sun.shadow.mapSize.set(2048, 2048); this.sun.shadow.bias = -0.0004; this.sun.shadow.normalBias = 0.02; this.sun.shadow.radius = 5;
    this.scene.add(this.sun, this.sun.target);
  }

  async load(): Promise<void> {
    await document.fonts.load("700 40px Saira", "Run Pass 0123456789");
    const shape = await loadPoses();
    this.scene.add(field());
    const solid = (pose: Pose, mat: THREE.Material, x: number, z: number, turned = false) => {
      const m = new THREE.Mesh(shape[pose], mat); m.position.set(x, 0, z); if (turned) m.rotation.y = Math.PI; m.castShadow = true; m.userData.home = { x, z }; this.game.add(m); return m;
    };
    const white = plastic(COLOR.offense, COLOR.offenseCloth), dark = plastic(COLOR.mates, COLOR.matesCloth);
    SPOTS.line.forEach((z) => this.line.push(solid("block", white, 0.98, z, true)));
    this.passer = solid("passer", white, SPOTS.passer.x, SPOTS.passer.z, true); this.back = solid("back", white, SPOTS.back.x, SPOTS.back.z, true);
    SPOTS.mates.forEach((z) => solid("stance", dark, -0.95, z));
    this.ball = football(); this.ball.position.set(0.28, 0.14, 0); this.game.add(this.ball);
    const actor = (fill: number, stance = false): Actor => {
      const skin = fillable(fill), group = new THREE.Group(), burst = new THREE.Mesh(shape.burst, skin); burst.castShadow = true; group.add(burst);
      if (!stance) return { group, burst, skin };
      const low = new THREE.Mesh(shape.stance, skin); low.castShadow = true; group.add(low); burst.visible = false;
      return { group, burst, skin, stance: low };
    };
    this.you = actor(1, true); this.you.group.position.set(SPOTS.you.x, 0, SPOTS.you.z); this.game.add(this.you.group);
    const pair = (z: number) => { const g = actor(0), k = actor(1); g.group.position.set(0, 0, z - HALF); k.group.position.set(0, 0, z + HALF); this.scene.add(g.group, k.group); return { guess: g, know: k }; };
    this.race = pair(LANES.nfl); this.yours = pair(LANES.yours);
    const others = actor(0), plan = actor(1); for (const a of [others, plan]) { a.group.scale.setScalar(BOARD_SCALE); this.scene.add(a.group); }
    others.group.position.z = -7; plan.group.position.z = 7; this.board = { others, plan };
    this.strip = new THREE.Mesh(new THREE.PlaneGeometry(1, 1.1).rotateX(-Math.PI / 2), ground(COLOR.know, { depthWrite: false, polygonOffset: true, polygonOffsetFactor: -4 }));
    this.strip.renderOrder = 3; this.strip.position.set(0, 0.01, 0); this.strip.receiveShadow = true;
    this.scene.add(this.game, this.strip, this.dropped);
    this.ready = true; this.raceAt(0); this.touch();
  }

  label(id: LabelId, el: HTMLElement | null): void { if (el) this.labels.set(id, el); else this.labels.delete(id); this.touch(); }
  touch(): void { this.dirty = true; }

  resize(w: number, h: number): void {
    this.size = { w, h }; this.renderer.setPixelRatio(Math.min(devicePixelRatio, w < 700 ? 1.75 : 2)); this.renderer.setSize(w, h, false); this.look(this.rig);
  }

  look(rig: Rig): void {
    this.rig = rig;
    this.game.position.y = -3.4 * clamp((rig.z - 6) / 7);    // the first play sinks into the turf as the camera moves on to the race
    if (this.ready) for (const a of [this.race.guess, this.race.know]) a.group.scale.setScalar(Math.max(0.05, clamp((rig.z - 2) / 9)));   // and the race waits its turn
    const { w, h } = this.size, [l, t, r, b] = rig.room, rw = Math.max(60, (r - l) * w), rh = Math.max(60, (b - t) * h);
    const tall = Math.tan((LENS / 2) * deg) * 2;      // screen heights per yard at distance 1
    const far = Math.max((rig.wide * h) / (rw * tall), (rig.deep * h) / (rh * tall));
    const c = this.camera, a = rig.around * deg, e = rig.above * deg;
    c.position.set(rig.x + far * Math.cos(e) * Math.sin(a), rig.y + far * Math.sin(e), rig.z + far * Math.cos(e) * Math.cos(a));
    c.near = Math.max(0.5, far * 0.2); c.far = far * 6; c.aspect = w / h; c.lookAt(rig.x, rig.y, rig.z);
    c.setViewOffset(w, h, w / 2 - ((l + r) / 2) * w, h / 2 - ((t + b) / 2) * h, w, h);
    clearing.uRoom.value.set(l, t, r, b); this.renderer.getDrawingBufferSize(clearing.uView.value);
    const reach = Math.min(70, Math.max(rig.wide, rig.deep) * 0.75 + 2);
    this.sun.target.position.set(rig.x, 0, rig.z); this.sun.position.set(rig.x - reach * 0.75, reach * 1.55, rig.z + reach * 0.55);
    Object.assign(this.sun.shadow.camera, { left: -reach, right: reach, top: reach, bottom: -reach, near: 0.1, far: reach * 4 }); this.sun.shadow.camera.updateProjectionMatrix();
    this.touch();
  }

  /** 0 hides the close-up players, 1 shows them; the board pieces do the opposite. `mine` shrinks the visitor's own pair away. */
  crowd(close: number, mine = 1): void {
    if (!this.ready) return;
    const near = close > 0.45, yards = this.scene.getObjectByName("yards"); this.game.visible = near; if (yards) yards.visible = near;
    for (const p of [this.race, this.yours]) for (const a of [p.guess, p.know]) {
      a.group.visible = near && (p === this.race || (mine > 0.05 && !!this.yours.know.group.userData.on)); if (p === this.yours) a.group.scale.setScalar(Math.max(0.05, mine));
    }
    const s = BOARD_SCALE * clamp((0.75 - close) * 2.2);
    for (const a of [this.board.others, this.board.plan]) { a.group.visible = s > 0.05; a.group.scale.setScalar(Math.max(0.01, s)); }
    this.strip.visible = this.dropped.visible = s > BOARD_SCALE * 0.6; this.touch();
  }

  tick(): void {
    if (!this.ready) return;
    if (!this.dirty) return;
    this.dirty = false; this.renderer.render(this.scene, this.camera); this.placeLabels();
  }

  private placeLabels(): void {
    const v = new THREE.Vector3(), spot: Record<LabelId, [on: THREE.Object3D, up: number, front: number, ahead: number]> = {
      others: [this.board.others.group, 15.5, 0, 6], plan: [this.board.plan.group, 0, 5, 0], lead: [this.race.know.group, 2.35, 0, 0.9], you: [this.yours.know.group, 2.35, 0, 0.9], nfl: [this.race.know.group, 2.35, 0, 0.9],
    };
    for (const [id, el] of this.labels) {
      const [o, up, front, ahead] = spot[id]; v.set(o.position.x + ahead, up, o.position.z + front).project(this.camera);
      const half = el.offsetWidth / 2 + 6, x = clamp(((v.x + 1) / 2) * this.size.w, half, this.size.w - half);
      el.style.transform = `translate(${x}px, ${((1 - v.y) / 2) * this.size.h}px) translate(-50%, ${front ? "0" : "-100%"})`;
      el.style.visibility = o.visible ? "visible" : "hidden";
    }
  }

  // ---- the ten-second game -------------------------------------------------
  private moving(): THREE.Object3D[] { return [...this.line, this.passer, this.back, this.ball, this.you?.group].filter(Boolean); }

  lineUp(how: How | null): void {
    if (!this.ready) return;
    this.moving().forEach((o) => { gsap.killTweensOf(o.position); gsap.killTweensOf(o.rotation); });
    for (const m of [...this.line, this.passer, this.back]) { m.position.set(m.userData.home.x, 0, m.userData.home.z); m.rotation.set(0, Math.PI, 0); }
    this.ball.position.set(0.28, 0.14, 0); this.you.group.position.set(SPOTS.you.x, 0, SPOTS.you.z); this.you.group.rotation.set(0, 0, 0);
    this.you.stance!.visible = true; this.you.burst.visible = false;
    const fill = this.you.skin.userData.fill, to = how === "guess" ? 0 : 1;
    gsap.killTweensOf(fill); if (this.calm) fill.value = to; else gsap.to(fill, { value: to, duration: 0.35, ease: "power2.inOut", onUpdate: () => this.touch() });
    this.touch();
  }

  /** The snap. The whole line jumps on the same frame as the word, then keeps going. */
  snap(play: Play): void {
    if (!this.ready) return;
    const pass = play === "pass", go = (o: THREE.Object3D, to: gsap.TweenVars, duration: number) => { if (!this.calm) gsap.to(o.position, { ...to, duration, ease: "power2.out", onUpdate: () => this.touch() }); };
    this.line.forEach((m) => { m.position.x = m.userData.home.x + (pass ? 0.55 : -0.42); m.rotation.z = pass ? 0.22 : -0.2; go(m, { x: m.userData.home.x + (pass ? 1.7 : -0.9) }, 0.45); });
    this.ball.position.set(SPOTS.passer.x - 0.5, 1.45, 0); go(this.passer, { x: SPOTS.passer.x + (pass ? 1.7 : 0.2) }, 0.6);
    if (pass) go(this.ball, { x: SPOTS.passer.x + 1.2 }, 0.6); else { go(this.back, { x: 1.7, z: 2.1 }, 0.65); go(this.ball, { x: 1.3, z: 2.1, y: 1.2 }, 0.65); }
    this.touch();
  }

  rush(play: Play): void {
    if (!this.ready) return;
    this.you.stance!.visible = false; this.you.burst.visible = true;
    if (!this.calm) { gsap.to(this.you.group.position, { ...(play === "pass" ? { x: 4.4, z: 2.6 } : { x: 1.3, z: 3.6 }), duration: 0.42, ease: "power2.in", onUpdate: () => this.touch() }); gsap.to(this.you.group.rotation, { y: play === "pass" ? 0.38 : 0.5, duration: 0.4 }); }
    this.touch();
  }

  // ---- the race ------------------------------------------------------------
  private place(a: Actor, x: number, moving: boolean, seed: number): void {
    a.group.position.x = x; const buzz = moving && !this.calm ? 1 : 0;
    a.group.rotation.y = buzz * 0.045 * Math.sin(x * 47 + seed); a.group.position.y = buzz * 0.02 * Math.abs(Math.sin(x * 71 + seed));
  }
  raceAt(t: number): void { if (!this.race) return; const on = t > 0 && t < 1.499; this.place(this.race.guess, at(guess, t), on, 0); this.place(this.race.know, at(know, t), on, 2); this.touch(); }
  yoursAt(t: number, gain: number): void {
    const on = t > 0 && t < 0.999; this.place(this.yours.guess, at(guess, t), on, 1); this.place(this.yours.know, at(guess, t && Math.max(0, t + gain * Math.min(1, t * 4))), on, 3); this.touch();
  }
  showYours(on: boolean): void { if (!this.ready) return; this.yours.know.group.userData.on = on; this.crowd(1); }

  // ---- the board -----------------------------------------------------------
  /** Both chances are 0 to 1. The strip on the ground is the habit itself. */
  put(others: number, plan: number, glide = true): void {
    if (!this.board) return;
    const a = this.board.others.group.position, b = this.board.plan.group.position, draw = () => { this.strip.position.x = (a.x + b.x) / 2; this.strip.scale.x = Math.max(0.01, Math.abs(a.x - b.x)); this.touch(); };
    gsap.killTweensOf([a, b]);
    if (this.calm || !glide) { a.x = 100 * others - 50; b.x = 100 * plan - 50; draw(); return; }
    gsap.to(a, { x: 100 * others - 50, duration: 0.6, ease: "power3.out", onUpdate: draw }); gsap.to(b, { x: 100 * plan - 50, duration: 0.75, ease: "power3.out", onUpdate: draw });
  }

  clearCalls(): void { this.dropped.children.forEach((c) => gsap.killTweensOf(c.position)); this.dropped.clear(); this.touch(); }
  /** One ball per real snap, dropped into the end zone it belongs to. */
  dropCalls(runs: number, passes: number): void {
    this.clearCalls(); let k = 0;
    for (const [count, x0] of [[runs, -55], [passes, 55]] as const) for (let i = 0; i < count; i++, k++) {
      const m = this.ball.clone(), rows = Math.min(8, count), z = ((i % rows) - (rows - 1) / 2) * 5.4, x = x0 + (Math.floor(i / rows) - Math.floor((count - 1) / rows) / 2) * 5;
      m.scale.setScalar(11); m.position.set(x, 1.2, z); m.rotation.y = 0.6; this.dropped.add(m);
      if (!this.calm) gsap.from(m.position, { y: 60, duration: 0.7, delay: k * 0.07, ease: "bounce.out", onUpdate: () => this.touch() });
    }
    this.touch();
  }

  dispose(): void { this.renderer.dispose(); this.scene.traverse((o) => { if (o instanceof THREE.Mesh) o.geometry.dispose(); }); }
}
