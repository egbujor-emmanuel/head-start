import { useEffect, useRef, useState } from "react";
import type { Stage } from "./stage/Stage";
import { Director } from "./stage/director";
import { Play } from "./acts/Play";
import { Race } from "./acts/Race";
import { Opponent } from "./acts/Opponent";
import { Scout } from "./acts/Scout";
import { isCalm } from "./lib/utils";

const LINKS = [["play", "Play"], ["race", "Race"], ["opponent", "Opponent"], ["scout", "Scout"]] as const;

/** The 3D arrives after the words, so a slow phone can read and play before the players are on the field. */
async function makeStage(canvas: HTMLCanvasElement): Promise<Stage | null> {
  const { Stage } = await import("./stage/Stage");
  try { return new Stage(canvas); } catch (e) { console.warn("No 3D here, so the page runs on words alone.", e); return null; }
}

export function App() {
  const canvas = useRef<HTMLCanvasElement>(null), main = useRef<HTMLElement>(null);
  const [stage, setStage] = useState<Stage | null>(null), [director, setDirector] = useState<Director | null>(null), [flat, setFlat] = useState(false);
  const [raceTime, setRaceTime] = useState(0);

  useEffect(() => {
    const acts = [...main.current!.querySelectorAll<HTMLElement>("section[data-act]")], d = new Director(acts, (t) => setRaceTime(Math.round(t * 100) / 100), isCalm());
    let s: Stage | null = null, gone = false;
    setDirector(d);
    (async () => {
      const made = await makeStage(canvas.current!);
      if (gone) return made?.dispose();
      if (!made) return setFlat(true);
      s = made; await s.load(); if (gone) return;
      d.attach(s); setStage(s);
    })().catch((e) => { console.error(e); setFlat(true); });
    return () => { gone = true; d.dispose(); s?.dispose(); };
  }, []);

  return (
    <>
      <canvas ref={canvas} className="stage" aria-hidden="true" hidden={flat} />
      <div className="lens" aria-hidden="true" />
      <header className="absolute inset-x-0 top-0 z-10 flex flex-wrap items-center justify-between gap-x-6 px-5 py-4 wide:px-[clamp(2rem,5vw,5.5rem)]">
        <a href="#play" className="flex items-center gap-2.5 text-[1.2rem] font-bold"><img src="/icon.svg" width="30" height="30" alt="" />Head Start</a>
        <nav aria-label="Parts of this page" className="flex gap-4 max-[520px]:hidden">{LINKS.map(([id, name]) => <a key={id} href={`#${id}`} className="py-1 underline-offset-4 hover:underline">{name}</a>)}</nav>
      </header>
      <main ref={main} className="relative">
        <Play stage={stage} director={director} flat={flat} />
        <Race stage={stage} time={raceTime} />
        <Opponent stage={stage} />
        <Scout stage={stage} />
      </main>
    </>
  );
}
