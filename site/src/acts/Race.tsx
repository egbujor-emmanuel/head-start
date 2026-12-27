import { Act } from "./Act";
import { AnimateDigits } from "@/components/ui/animate-digits";
import { ahead, END, lead, men, seconds } from "@/lib/race";
import type { Stage } from "@/stage/Stage";

export function Race({ stage, time }: { stage: Stage | null; time: number }) {
  const done = time >= END - 0.01, inches = Math.round(lead(time));
  return (
    <Act id="race" name="Race" tall className="justify-between pt-20 pb-19 wide:justify-center wide:gap-[clamp(.75rem,3vh,1.75rem)] wide:py-6">
      <div className="words">
        <h2>{men} edge rushers, each racing himself</h2>
        <p className="mt-3">Both players are the average of the same {men} men on real passes. The clear one could not tell run from pass. For the yellow one, a pass was near sure.</p>
        <p className="mt-3 text-quiet">{done ? `${ahead} of the ${men} were ahead by now. On a near-sure pass they reach the same spot ${seconds.toFixed(2)} s sooner.` : "Keep scrolling to run the play. The short lines are one yard apart."}</p>
      </div>
      <dl className="words flex gap-10">
        <div className="flex flex-col-reverse"><dt className="text-quiet">after the snap</dt><dd className="text-[2.1rem] leading-tight font-bold"><AnimateDigits value={`${time.toFixed(2)} s`} /></dd></div>
        <div className="flex flex-col-reverse"><dt className="text-quiet">{inches === 1 ? "inch ahead" : "inches ahead"}</dt><dd className="text-[2.1rem] leading-tight font-bold"><AnimateDigits value={String(inches)} /></dd></div>
      </dl>
      <span className="tag bg-know text-ink" ref={(el) => stage?.label("lead", el)} aria-hidden="true">{inches > 0 ? `${inches} in ahead` : "Same start"}</span>
    </Act>
  );
}
