import { useEffect, useRef, useState } from "react";
import { Act } from "./Act";
import { AnimateDigits } from "@/components/ui/animate-digits";
import { NumberScrub } from "@/components/ui/number-scrub";
import { combine, takeOff } from "@/lib/scout";
import type { Stage } from "@/stage/Stage";

const link = "underline underline-offset-4";

export function Scout({ stage }: { stage: Stage | null }) {
  const [chance, setChance] = useState(80), act = useRef<HTMLDivElement>(null), seen = useRef(false);
  useEffect(() => { if (seen.current) stage?.put(0.5, chance / 100); }, [stage, chance]);
  // The same two pieces serve the opponent page, so they come here only once this act is on screen, and go back after.
  useEffect(() => {
    if (!stage) return;
    const io = new IntersectionObserver(([e]) => {
      if (e.isIntersecting === seen.current) return;
      seen.current = e.isIntersecting; dispatchEvent(new CustomEvent("board", { detail: e.isIntersecting ? "scout" : "opponent" }));
      if (e.isIntersecting) { stage.clearCalls(); stage.put(0.5, chance / 100); }
    }, { rootMargin: "0px 0px -55% 0px" });
    io.observe(act.current!); return () => io.disconnect();
  }, [stage, chance]);

  return (
    <Act id="scout" name="Scout" className="justify-end pt-[44svh] pb-19 wide:pb-6 wide:justify-center wide:pt-16">
      <div ref={act} className="words">
        <h2>How much of that fast start was him?</h2>
        <p className="mt-3">Set the chance of a pass on the play you are watching. Take this much off an edge rusher's speed one second after the snap before you credit his legs.</p>
        <NumberScrub className="mt-6" label="Chance of a pass" value={chance} onValueChange={setChance} min={50} max={95} detents={[50, 67, 80, 89]} format={(v) => `${v}%`} />
        <dl className="mt-3 flex gap-8">
          <div className="flex flex-1 flex-col-reverse justify-end"><dt className="leading-tight text-quiet">yards per second to take off</dt><dd className="text-[2.1rem] leading-tight font-bold"><AnimateDigits value={takeOff(chance).toFixed(2)} /></dd></div>
          <div className="flex flex-1 flex-col-reverse justify-end"><dt className="leading-tight text-quiet">worth in Combine top speed, less the tackles' gain</dt><dd className="text-[2.1rem] leading-tight font-bold"><AnimateDigits value={combine(chance).toFixed(2)} /></dd></div>
        </dl>
        <p className="mt-5 text-quiet">For real drop-backs from shotgun, on single plays and short tapes. It stops growing at 89%. The faster start repeated in games kept aside for the test. The Combine price is a regular-season estimate: 0.33, with a range of 0.13 to 0.57.</p>
        <footer className="mt-7 text-[.98rem] text-quiet">
          <p>Made for the NFL Big Data Bowl 2027. Not connected to the NFL.</p>
          <p className="mt-1.5">Plays from <a className={link} href="https://github.com/nflverse/nflverse-data">nflverse</a>, charting by <a className={link} href="https://www.ftndata.com/">FTN Data</a>, <a className={link} href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a>. Our <a className={link} href="/opponents.json">opponent counts</a> are shared on the same terms.</p>
          <p className="mt-1.5">Controls adapted from <a className={link} href="https://21st.dev/@aadixc0de/components/number-scrub">Number Scrub</a> and <a className={link} href="https://21st.dev/@unlumen/components/animate-digits">Animate Digits</a> on 21st.dev.</p>
        </footer>
      </div>
    </Act>
  );
}
