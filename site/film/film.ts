// The scenes of the film that are not the live site. Every picture is a function of film time, so each frame can be drawn alone.
import { $, film as kit, makeField, type Cues, type Draw } from "./kit";
import { credit, people, problem } from "./problem";
import { card, lanes, odds, price } from "./solve";
import { ending, plan } from "./close";

const SCENES: Record<string, () => Draw> = { problem, people, card2: card(1), odds, lanes, price, card3: card(2), plan, card4: card(3), credit, card5: card(4), ending };
const FIELD = ["problem", "people", "odds", "plan", "credit", "ending"];
let draw: Draw | null = null, start = 0;
const film = {
  sounds: kit.sounds,
  async load(name: string, cues: Cues) { kit.cues = cues; await document.fonts.load("700 40px Saira"); await document.fonts.load("500 40px Saira"); if (FIELD.includes(name)) await makeField(); else $<HTMLCanvasElement>("#c").hidden = true; draw = SCENES[name](); draw(0); },
  play() { start = performance.now(); const loop = () => { draw!((performance.now() - start) / 1000); requestAnimationFrame(loop); }; requestAnimationFrame(loop); },
  at(t: number) { draw!(t); },
};
Object.assign(window, { film });
