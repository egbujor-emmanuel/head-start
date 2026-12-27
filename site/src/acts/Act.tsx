import type { ReactNode } from "react";
import { cn } from "@/lib/utils";

/** One stop of the camera. The words fade as the camera leaves, and stay put while a tall act is being scrolled. */
export function Act({ id, name, tall = false, className, children }: { id: string; name: string; tall?: boolean; className?: string; children: ReactNode }) {
  return (
    <section id={id} data-act aria-label={name} className={cn("relative", tall ? "h-[290svh]" : "min-h-svh")}>
      <div className={cn("flex min-h-svh flex-col", tall && "sticky top-0", className)} style={{ opacity: "var(--show, 1)" }}>{children}</div>
    </section>
  );
}
