// Adapted from Animate Digits by unlumen on 21st.dev: https://21st.dev/@unlumen/components/animate-digits
// Kept: only the digits that change move, each on its own spring. Changed: it jumps to the newest value instead of queueing, a softer blur, spoken text.
import { useEffect, useRef } from "react";
import { motion, useReducedMotion, useSpring, useTransform } from "motion/react";
import { cn } from "@/lib/utils";

function Digit({ char }: { char: string }) {
  const calm = useReducedMotion(), before = useRef(char), spring = { stiffness: 420, damping: 30 };
  const y = useSpring(0, spring), blur = useSpring(0, spring), filter = useTransform(blur, (v) => `blur(${Math.max(0, v)}px)`);
  useEffect(() => {
    const was = before.current; before.current = char;
    if (calm || char === was || !/\d/.test(char) || !/\d/.test(was)) return;
    y.jump(Number(char) > Number(was) ? 9 : -9); blur.jump(3); y.set(0); blur.set(0);
  }, [char, calm, y, blur]);
  return <motion.span className="inline-block" style={{ y, filter }}>{char === " " ? "\u00a0" : char}</motion.span>;
}

export function AnimateDigits({ value, className }: { value: string; className?: string }) {
  return (
    <span className={cn("inline-flex tabular-nums", className)}>
      <span className="sr-only">{value}</span>
      <span aria-hidden="true">{[...value].map((c, i) => <Digit key={value.length - i} char={c} />)}</span>
    </span>
  );
}
