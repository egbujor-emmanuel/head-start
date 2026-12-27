// The coach's third step, and the last card.
import { at as along } from "../src/lib/race";
import { add, ease, EDGE, field, guess, know, land, LANE, LINE, part, pin, play, show, sound, span, step, turn, word, type Draw } from "./kit";

export function plan(): Draw {
  const when = word("c3", "when"), look = word("c3", "look"), pass = word("c3", "pass"), found = word("c3", "found"), use = word("c3", "use"), so = word("c3", "so"), head = word("c3", "head"), left = word("c3", "left");
  part(2); step(3, "Tell your rushers", 112); sound("pop", when + 0.1, pass);
  const card = add('<div>1st and 10,<br>shotgun</div><div>Run or pass?</div>', "top:226px", "plan"), [see, act] = [...card.children] as HTMLElement[], gun = add("Shotgun", "background:#fff", "tag");
  const none = add("No sign rushers use these habits today", "top:560px;max-width:420px", "sub"), teach = add("A head start left to teach", "top:560px;max-width:420px;font-size:44px", "head");
  const snaps = [{ from: pass, back: found - 0.2 }, { from: use - 0.1, back: so - 0.1 }, { from: head, back: 99 }];
  return (t) => {
    const n = snaps.findLastIndex((s) => t >= s.from), s = snaps[Math.max(0, n)], p = n < 0 ? 0 : 1.35 * span(t, s.from, s.from + 1.35) * (1 - ease(span(t, s.back, s.back + 0.55)));
    const fill = t < found ? ease(span(t, pass - 0.5, pass)) * (1 - ease(span(t, found - 0.2, found + 0.3))) : ease(span(t, so, head - 0.05)); play(p, fill > 0.5 ? know : guess, fill);
    const rig = turn(LINE, EDGE, 0.25 + 0.55 * ease(span(t, look, so)) + 0.15 * ease(span(t, so, left + 1))); field.look({ ...rig, around: rig.around - 4 + 4 * Math.sin(t / 5) }); field.tick();
    show(card, span(t, when - 0.1, when + 0.15), `scale(${land(t, when - 0.1)})`); show(see, 1); const told = t >= pass - 0.4; act.textContent = told ? "Play the pass" : "Run or pass?"; act.style.background = told ? "#ffd23c" : "#dfe9e2";
    pin(gun, field.passer.position.x, 2.75, 0, Math.min(span(t, look - 0.35, look - 0.1), 1 - span(t, pass - 0.3, pass)));
    show(none, Math.min(span(t, found, found + 0.3), 1 - span(t, so - 0.2, so + 0.05))); show(teach, span(t, head - 0.2, head + 0.1));
  };
}

export function ending(): Draw {
  const h = word("t2", "head"), man = word("t2", "man"), knowing = word("t2", "knowing"); sound("stamp", h);
  const mark = add('<img src="/icon.svg" width="112" height="112" alt="">', "top:250px;transform-origin:0 100%", ""), name = add("Head Start", "top:246px;left:232px;font-size:104px;max-width:none", "head");
  const a = add("Know how much was the man,", "top:420px;font-size:44px;max-width:none", "head"), b = add("and how much was knowing.", "top:478px;font-size:44px;max-width:none;color:#ffd23c", "head"), url = add("head-start-snap.pages.dev", "top:600px;font-size:38px;font-weight:700;color:#fff;max-width:none", "sub");
  // The big painted numbers would run under the words, so this field has none.
  field.scene.traverse((o: any) => { if (o.position.z === 21 && o.material?.map) o.visible = false; });
  return (t) => {
    const run = 1.5 * span(t, 0.1, 1.6), ahead = along(guess, run);
    field.look({ ...LANE, x: 1.0 + 0.8 * ahead, wide: 5.4 + 0.3 * ease(t / 6), around: -24 + 6 * ease(t / 7), room: [0.47, 0.08, 0.98, 0.95] }); const { guess: g, know: k } = field.race; g.group.position.x = along(guess, run); k.group.position.x = along(know, run); g.group.rotation.y = k.group.rotation.y = 0; field.touch(); field.tick();
    show(mark, span(t, h - 0.1, h + 0.1), `scale(${land(t, h - 0.1)})`); show(name, span(t, h, h + 0.2)); show(a, span(t, man - 0.6, man - 0.3)); show(b, span(t, knowing - 0.6, knowing - 0.3)); show(url, span(t, knowing + 0.6, knowing + 0.9));
  };
}

