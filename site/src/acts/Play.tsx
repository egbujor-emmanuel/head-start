import { useCallback, useEffect, useRef, useState } from "react";
import gsap from "gsap";
import { Act } from "./Act";
import { AnimateDigits } from "@/components/ui/animate-digits";
import { EACH, LATE_MS, Session, type Play as Call, type Result, type Snap } from "@/lib/game";
import { inchesFor, lead, seconds } from "@/lib/race";
import type { Stage } from "@/stage/Stage";
import type { Director } from "@/stage/director";
import { cn, isCalm } from "@/lib/utils";

const SHOWN_MS = 480, AGAIN_MS = 1050, LANE_SECONDS = 2.6;
const OPEN = { head: "How much quicker are you when you know?", note: "You are the yellow player. When the white line moves, press Run or Pass as fast as you can. Three times we tell you what is coming, three times you guess." };
const title = (p: Call) => (p === "pass" ? "Pass" : "Run");
interface Live { snap: Snap; at: number; done: boolean }

export function Play({ stage, director, flat }: { stage: Stage | null; director: Director | null; flat: boolean }) {
  const [say, setSay] = useState(OPEN), [mode, setMode] = useState<"ready" | "demo" | "live" | "result">("ready"), [lit, setLit] = useState<Call | null>(null);
  const [left, setLeft] = useState(0), [result, setResult] = useState<Result | null>(null), [copied, setCopied] = useState("Copy my result");
  const session = useRef(new Session()), live = useRef<Live | null>(null), timer = useRef(0), frame = useRef(0), cue = useRef<HTMLParagraphElement>(null), head = useRef<HTMLHeadingElement>(null);

  const word = (p: Call | null) => { if (cue.current) { cue.current.textContent = p ? title(p) : ""; cue.current.dataset.cue = p ?? ""; } };
  const later = (f: () => void, ms: number) => { clearTimeout(timer.current); timer.current = window.setTimeout(f, ms); };
  const counted = () => { const t = session.current.times; return Math.min(EACH, t.guess.length) + Math.min(EACH, t.know.length); };

  const finish = useCallback(() => {
    live.current = null; word(null); stage?.lineUp(null);
    const r = session.current.result();
    if (!r) { setMode("ready"); setSay({ head: "Not enough clean snaps to tell", note: "Press only after the line moves, then try again. Your good snaps are kept." }); return; }
    setResult(r); setMode("result"); setCopied("Copy my result");
  }, [stage]);

  const next = useCallback(() => {
    const s = session.current.next();
    if (!s) return finish();
    live.current = { snap: s, at: 0, done: false }; word(null); stage?.lineUp(s.how); setLeft(counted());
    setSay(s.how === "know" ? { head: `You know this one: ${s.play}`, note: `Press ${title(s.play)} the moment the ball is snapped.` } : { head: "Coin flip: run or pass?", note: "Watch the white line, then press." });
    later(() => {
      frame.current = requestAnimationFrame((now) => {
        const l = live.current; if (!l || l.done) return;
        l.at = now; word(l.snap.play); stage?.snap(l.snap.play);
        later(() => { l.done = true; session.current.late(l.snap); setSay({ head: "Too slow that time", note: "Press as soon as the line moves. This one is played again." }); later(next, AGAIN_MS); }, LATE_MS);
      });
    }, session.current.wait());
  }, [stage, finish]);

  const begin = useCallback(() => {
    clearTimeout(timer.current); cancelAnimationFrame(frame.current); setLit(null); setResult(null); setMode("live"); director?.showResult(false); stage?.showYours(false);
    session.current.begin(); document.getElementById("play")?.scrollIntoView({ block: "start" }); next();
  }, [director, stage, next]);

  const press = useCallback((key: Call, when: number) => {
    const l = live.current; if (!l || l.done) return;
    l.done = true; clearTimeout(timer.current); cancelAnimationFrame(frame.current);
    const out = session.current.press(l.snap, key, l.at ? when - l.at : null);
    if (out.kind === "clean") {
      stage?.rush(l.snap.play); setLeft(counted()); setSay({ head: `${out.seconds.toFixed(2)} s`, note: out.how === "know" ? "You knew." : "You were guessing." }); later(next, SHOWN_MS);
    } else {
      setSay({ head: out.kind === "early" ? "Offside" : `That was a ${out.play}`, note: out.kind === "early" ? "Wait for the snap. This one is played again." : "This one is played again." }); later(next, AGAIN_MS);
    }
  }, [stage, next]);

  const demo = () => {
    setMode("demo");
    const show = (p: Call, note: string, after: () => void) => { stage?.lineUp(null); word(null); setLit(null); later(() => { stage?.snap(p); word(p); setLit(p); setSay({ head: p === "pass" ? "The line drops back: press Pass" : "The line comes at you: press Run", note }); later(after, 1900); }, 600); };
    show("pass", "The passer keeps the ball and the blockers retreat.", () => show("run", "The blockers fire out and the back takes the ball.", () => { stage?.lineUp(null); word(null); setLit(null); setMode("ready"); setSay({ head: "Your turn", note: OPEN.note }); }));
  };

  useEffect(() => { stage?.lineUp(null); }, [stage]);
  useEffect(() => () => { clearTimeout(timer.current); cancelAnimationFrame(frame.current); }, []);
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      const key = ({ ArrowLeft: "run", ArrowRight: "pass" } as Record<string, Call>)[e.key];
      if (!key || !live.current || e.repeat) return;
      e.preventDefault(); press(key, e.timeStamp);
    };
    addEventListener("keydown", onKey); return () => removeEventListener("keydown", onKey);
  }, [press]);
  useEffect(() => {
    if (mode !== "result" || !result) return;
    head.current?.focus({ preventScroll: true }); director?.showResult(true); stage?.showYours(true);
    const clock = { t: 0 }, draw = () => { stage?.raceAt(clock.t); stage?.yoursAt(clock.t, result.gain); };
    if (isCalm()) { clock.t = 1; draw(); return; }
    draw(); const run = gsap.to(clock, { t: 1, duration: LANE_SECONDS, delay: 0.9, ease: "none", onUpdate: draw });
    return () => { run.kill(); };
  }, [mode, result, stage, director]);

  const s = result ? Math.abs(result.gain).toFixed(2) : "", quicker = !!result && result.gain > 0 && !result.flat;
  const share = async () => {
    const text = `${quicker ? `Knowing what was coming made me ${s} s quicker. NFL edge rushers get ${seconds.toFixed(2)} s.` : `I tried Head Start: guessing ${result!.guess.toFixed(2)} s, knowing ${result!.know.toFixed(2)} s.`} What is it worth to you? ${location.origin}`;
    try { await navigator.clipboard.writeText(text); setCopied("Copied"); } catch { setCopied(text); }
  };
  const busy = mode === "live" || mode === "demo";

  return (
    <Act id="play" name="Play" className={cn(mode === "result" ? "narrow:pb-19" : "narrow:pb-7", "justify-between pt-20 pb-5 wide:justify-center wide:gap-8 wide:pt-16")}>
      {mode === "result" && result ? (
        <div className="words" data-gain={result.gain.toFixed(4)}>
          <h1 ref={head} tabIndex={-1}>{result.flat ? "Knowing made no difference to you this time" : quicker ? `Knowing made you ${s} s quicker` : `You were ${s} s quicker when guessing`}</h1>
          <p className="mt-3">Guessing {result.guess.toFixed(2)} s, knowing {result.know.toFixed(2)} s, from {result.snaps} snaps.{quicker ? "" : " Six snaps is few, so play six more."}</p>
          <p className="mt-3 text-quiet narrow:hidden">In front, your head start on an average edge rusher's legs, one second after the snap. Behind, the real thing: NFL edge rushers on coin-flip downs against near-sure passes. You press a button and they beat a tackle, so compare the idea and not the men.</p>
        </div>
      ) : (
        <div className="words min-h-[9.5rem]">
          <h1 aria-live="polite">{say.head}</h1>
          <p className="mt-3">{say.note}</p>
          {flat && <p className="mt-3 text-quiet">3D is off on this device. The word on screen is the snap.</p>}
        </div>
      )}
      {mode === "result" && <><span className="tag bg-know text-ink" ref={(el) => stage?.label("you", el)} aria-hidden="true">You</span><span className="tag bg-know text-ink" ref={(el) => stage?.label("nfl", el)} aria-hidden="true">NFL</span></>}
      <p ref={cue} id="cue" aria-live="off" className="pointer-events-none absolute top-[33%] left-1/2 -translate-x-1/2 text-[clamp(2.6rem,7vw,4.4rem)] leading-none font-bold wide:top-[12%] wide:left-[67%]" />
      <div className="words">
        {mode === "result" ? (
          <>
            <dl className="mb-4 grid grid-cols-[auto_1fr] gap-x-4 gap-y-1">
              <dt className="font-bold">You</dt><dd>{result!.flat ? "level" : `${Math.round(Math.abs(inchesFor(result!.gain)))} inches ${quicker ? "ahead" : "behind"}`}</dd>
              <dt className="font-bold">NFL edge rushers</dt><dd>{Math.round(lead(1))} inches ahead, {seconds.toFixed(2)} s sooner</dd>
            </dl>
            <div className="flex flex-wrap items-center gap-x-5 gap-y-1"><button className="main-button" onClick={begin}>Six more snaps</button><button className="plain-button" onClick={share}>{copied}</button></div>
          </>
        ) : (
          <>
            <div className="grid grid-cols-2 gap-3" hidden={mode === "ready"}>
              {(["run", "pass"] as const).map((k) => (
                <button key={k} className="key" data-key={k} data-lit={lit === k} onPointerDown={(e) => press(k, e.timeStamp)} onClick={(e) => { if (e.detail === 0) press(k, e.timeStamp); }}>{title(k)}<small>{k === "run" ? "left arrow key" : "right arrow key"}</small></button>
              ))}
            </div>
            {mode === "live" && <p className="mt-3 text-quiet"><AnimateDigits value={String(left)} /> of 6 clean snaps</p>}
            {!busy && <div className="flex flex-wrap items-center gap-x-5 gap-y-1"><button id="start" className="main-button" onClick={begin}>Start, under 15 seconds</button><button className="plain-button" onClick={demo}>Show me first</button></div>}
          </>
        )}
      </div>
    </Act>
  );
}
