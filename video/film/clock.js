// Runs inside every filmed page. Lets the recorder stop time between frames,
// and draws the pointer.
(() => {
  if (window.__film) return;
  const realNow = performance.now.bind(performance);
  const realFrame = window.requestAnimationFrame.bind(window);
  const realDate = Date.now;
  let stopped = false;
  let shift = 0;
  let time = 0;
  let dateAtStop = 0;
  let timeAtStop = 0;
  let nextId = 1;
  let waiting = new Map();
  const moved = new Set();

  performance.now = () => (stopped ? time : realNow() + shift);
  Date.now = () => (stopped ? Math.round(dateAtStop + time - timeAtStop) : realDate());
  window.requestAnimationFrame = (run) => {
    const id = nextId++;
    waiting.set(id, run);
    if (!stopped) realFrame(() => { if (!stopped) fire(id); });
    return id;
  };
  window.cancelAnimationFrame = (id) => { waiting.delete(id); };
  // A press is timed on the film's clock too, or the game would measure the filming.
  Object.defineProperty(Event.prototype, 'timeStamp', { configurable: true, get() { return performance.now(); } });
  const fire = (id) => {
    const run = waiting.get(id);
    waiting.delete(id);
    if (run) run(performance.now());
  };

  // Timers set while time is stopped wait for the film's clock, so a message
  // meant to show for two seconds shows for two seconds.
  const realTimer = window.setTimeout.bind(window);
  const realClear = window.clearTimeout.bind(window);
  const timers = new Map();
  window.setTimeout = (run, wait = 0, ...rest) => {
    if (!stopped || typeof run !== 'function') return realTimer(run, wait, ...rest);
    const id = -(nextId++);
    timers.set(id, { due: time + wait, run: () => run(...rest) });
    return id;
  };
  window.clearTimeout = (id) => { if (!timers.delete(id)) realClear(id); };

  let pointer;
  const draw = ({ x, y, press }) => {
    if (!pointer?.isConnected) {
      pointer = document.createElement('div');
      pointer.style.cssText = 'position:fixed;left:0;top:0;z-index:2147483647;pointer-events:none;width:0;height:0';
      pointer.innerHTML = '<i></i><svg width="34" height="42" viewBox="0 0 17 21"><path d="M1 1v16l4.2-4 2.7 6.4 2.9-1.2L8.1 12H14z" fill="#14231b" stroke="#fff" stroke-width="1.4" stroke-linejoin="round"/></svg>';
      const [ring, arrow] = pointer.children;
      ring.style.cssText = 'position:absolute;left:-30px;top:-30px;width:60px;height:60px;border-radius:50%;box-sizing:border-box;border:5px solid #ffd23c;opacity:0';
      arrow.style.cssText = 'position:absolute;left:-2px;top:-2px;filter:drop-shadow(0 2px 3px rgba(14,52,64,.35))';
      document.documentElement.append(pointer);
    }
    pointer.style.transform = `translate(${x}px,${y}px)`;
    const ring = pointer.firstChild;
    ring.style.opacity = press > 0 && press < 1 ? String(1 - press) : '0';
    ring.style.transform = `scale(${0.35 + press})`;
  };

  // One small line of words, with a soft edge and nothing behind it. Never a box.
  const EDGE = '0 0 .1em rgba(12,38,26,.95), 0 0 .22em rgba(12,38,26,.8), 0 .04em .12em rgba(12,38,26,.8)';
  const line = (id, css) => {
    let e = document.getElementById(id);
    if (!e) { e = document.createElement('div'); e.id = id; e.style.cssText = 'position:fixed;z-index:2147483600;pointer-events:none;margin:0;color:#fff;white-space:nowrap;font-family:Saira,sans-serif;font-weight:700;line-height:1.15;' + css; document.documentElement.append(e); }
    return e;
  };

  window.__film = {
    caption(text) { const e = line('film-caption', `left:64%;bottom:4.2vh;transform:translateX(-50%);font-size:1.85vw;text-shadow:${EDGE};`); if (e.textContent !== (text ?? '')) e.textContent = text ?? ''; },
    /** The number and name of the step being shown on the live site. */
    label(step) {
      const e = line('film-step', `left:64%;top:4.6vh;transform:translateX(-50%);display:flex;align-items:center;gap:.8vw;font-size:2.3vw;text-shadow:${EDGE};`);
      const now = step ? step.join(' ') : ''; if (e.dataset.now === now) return; e.dataset.now = now; e.replaceChildren(); if (!step) return;
      const disc = document.createElement('b'), name = document.createElement('span'); disc.textContent = step[0]; name.textContent = step[1];
      disc.style.cssText = 'display:grid;place-items:center;width:1.45em;height:1.45em;border-radius:50%;background:#ffd23c;color:#14231b;text-shadow:none;line-height:1'; if (step[0]) e.append(disc); e.append(name);
    },
    /** For scenes that move the pointer themselves. */
    point(p) { if (!p) { if (pointer) pointer.style.opacity = '0'; return; } draw(p); pointer.style.opacity = String(p.shown ?? 1); },
    stop() {
      if (stopped) return;
      time = performance.now(); timeAtStop = time; dateAtStop = realDate(); stopped = true;
    },
    go() {
      if (!stopped) return;
      shift = time - realNow();
      stopped = false;
      for (const a of moved) if (a.playState === 'paused') a.play();
      moved.clear();
      for (const { due, run } of timers.values()) realTimer(run, Math.max(0, due - time));
      timers.clear();
      for (const id of [...waiting.keys()]) realFrame(() => fire(id));
    },
    async step(ms, cursor, caption) {
      this.caption(caption);
      this.stop();
      // Scroll news reaches the page before the next real frame, so let it land first.
      await new Promise((done) => realFrame(() => done()));
      time += ms;
      for (const a of document.getAnimations()) {
        if (!moved.has(a) && a.playState === 'running') { a.pause(); moved.add(a); }
        if (!moved.has(a)) continue;
        const end = a.effect?.getComputedTiming().endTime ?? 0;
        const at = Number(a.currentTime ?? 0) + ms;
        if (at >= end) { moved.delete(a); a.finish(); } else a.currentTime = at;
      }
      for (const [id, { due, run }] of [...timers]) if (due <= time) { timers.delete(id); run(); }
      const now = waiting;
      waiting = new Map();
      for (const run of now.values()) run(time);
      if (cursor !== 'scene') this.point(cursor);
      return new Promise((done) => realFrame(() => realFrame(() => done())));
    },
  };
})();
