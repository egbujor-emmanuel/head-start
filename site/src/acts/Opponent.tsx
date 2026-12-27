import { useEffect, useMemo, useState } from "react";
import { Act } from "./Act";
import { NumberScrub } from "@/components/ui/number-scrub";
import { CLEAR, headline, inside, NAMES, pct, planLine, proof, season, sheet, spot, truth, weeksOf } from "@/lib/opponent";
import type { Stage } from "@/stage/Stage";
import { isWide } from "@/stage/director";
import { cn, isCalm } from "@/lib/utils";

const FIRST = "CAR";

export function Opponent({ stage }: { stage: Stage | null }) {
  const [off, setOff] = useState(FIRST), [at, setAt] = useState(() => weeksOf(FIRST).length - 1), [key, setKey] = useState(""), [shown, setShown] = useState(false);
  const weeks = weeksOf(off), page = useMemo(() => sheet(off, weeks[Math.min(at, weeks.length - 1)]), [off, at, weeks]);
  const look = page.looks.find((l) => l.key === key) ?? page.looks[0];
  const foe = `${page.away ? "at" : "against"} ${inside(page.foe)}`;

  useEffect(() => {
    const put = (e?: Event) => { if ((e as CustomEvent | undefined)?.detail !== "scout") stage?.put(look.others, look.plan); };
    put(); addEventListener("board", put); return () => removeEventListener("board", put);
  }, [stage, look]);
  useEffect(() => { setShown(false); stage?.clearCalls(); }, [stage, off, page.week, look.key]);
  const pickTeam = (k: string) => { setOff(k); setAt(weeksOf(k).length - 1); setKey(""); };
  // On a phone the list sits below the field, so go back up to where the answer shows.
  const pickLook = (k: string) => { setKey(k); if (!isWide()) document.getElementById("opponent")?.scrollIntoView({ block: "start", behavior: isCalm() ? "auto" : "smooth" }); };
  const reveal = () => { setShown(true); const [, n, p] = look.then; stage?.dropCalls(n - p, p); };

  return (
    <Act id="opponent" name="Opponent" className="justify-end pt-[41svh] pb-19 wide:pb-6 wide:justify-center wide:pt-16">
      <div className="words">
        <div aria-live="polite" className="wide:min-h-[11.2rem]"><h2>{headline(off, look)}</h2><p className="mt-2.5">{planLine(look)}</p></div>
        <div className="mt-4 min-h-[4.6rem]">
          {shown ? <p aria-live="polite">{truth(look, page.week)}{look.then[1] ? " Each ball is one snap." : ""}</p> : <button className="main-button" onClick={reveal}>Show what they called in week {page.week}</button>}
        </div>

        <div className="mt-4 hidden grid-cols-8 gap-px wide:grid" role="group" aria-label="Pick an offense">
          {Object.keys(NAMES).map((k) => <button key={k} title={NAMES[k]} aria-label={NAMES[k]} aria-pressed={k === off} onClick={() => pickTeam(k)} className="bg-zone py-1.5 font-bold hover:bg-ink aria-pressed:bg-know aria-pressed:text-ink">{k}</button>)}
        </div>
        <label className="mt-4 flex items-center justify-between gap-4 wide:hidden"><span>Offense</span>
          <select value={off} onChange={(e) => pickTeam(e.target.value)} className="min-h-11 grow rounded-sm bg-zone px-3 font-bold">{Object.entries(NAMES).map(([k, n]) => <option key={k} value={k}>{n}</option>)}</select>
        </label>

        <NumberScrub className="mt-4" label="Before" value={Math.min(at, weeks.length - 1)} onValueChange={setAt} min={0} max={weeks.length - 1} format={(i) => { const s = sheet(off, weeks[i]); return `week ${weeks[i]}, ${s.away ? "at" : "against"} ${inside(s.foe)}`; }} />

        <ul className="mt-1" aria-label="Looks, strongest habit first">
          {page.looks.map((l, i) => {
            const { down, from } = spot(l.key), on = l.key === look.key;
            return <li key={l.key} className={cn(i > 3 && "narrow:hidden")}><button aria-pressed={on} onClick={() => pickLook(l.key)} className={cn("flex min-h-10 w-full items-baseline justify-between gap-3 border-l-4 px-3 py-1.5 text-left", on ? "border-paint bg-zone" : "border-transparent hover:bg-zone")}>
              <span className="leading-tight"><b>{down}</b> from {from}</span><span className="shrink-0 tabular-nums"><b>{pct(l.plan)}</b> <span className="text-quiet">{Math.abs(l.habit) < CLEAR ? "like others" : `not ${pct(l.others)}`}</span></span></button></li>;
          })}
        </ul>
      </div>
      <span className="tag bg-know text-ink" ref={(el) => stage?.label("plan", el)} aria-hidden="true">{NAMES[off]} {pct(look.plan)}</span>
      <span className="tag bg-paint text-ink" ref={(el) => stage?.label("others", el)} aria-hidden="true">Others {pct(look.others)}</span>
      <div className="print-only"><h2>{NAMES[off]}, before week {page.week} of {season}, {foe}</h2>
        <table><thead><tr><th>Look</th><th>Snaps</th><th>Plan for a pass</th><th>Other offenses</th></tr></thead><tbody>{page.looks.map((l) => <tr key={l.key}><td>{spot(l.key).down} from {spot(l.key).from}</td><td>{l.n}</td><td>{pct(l.plan)}</td><td>{pct(l.others)}</td></tr>)}</tbody></table>
      </div>
      <details className="words mt-2 text-quiet wide:mt-0"><summary className="cursor-pointer py-1 underline underline-offset-4">How good is this page?</summary>
        <p className="mt-2">The numbers painted on the field are the chance of a pass. The clear player is what other offenses call at the same down, distance, score, clock and formation. The yellow one adds this offense's own habit, from earlier weeks only. The counts come from public play-by-play, so they differ slightly from our contest entry.</p>
        <p className="mt-2">Over three seasons a habit came through at {proof.lasts.toFixed(2)} times its forecast ({proof.lasts_range.map((v) => v.toFixed(2)).join(" to ")}). In {proof.weeks.toLocaleString("en-US")} team weeks with a clear habit, the page landed closer than the situation alone {proof.closer}% of the time ({proof.closer_range.join(" to ")}). Pure noise would give {proof.noise}%.</p>
        <button className="plain-button" onClick={() => print()}>Print this page for the staff room</button>
      </details>
    </Act>
  );
}
