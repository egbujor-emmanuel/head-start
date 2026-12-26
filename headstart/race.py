"""The animation: 25 men, each racing himself. Average of all his coin-flip snaps against all his near-sure ones."""
from __future__ import annotations

import json

import duckdb
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from PIL import Image
from scipy.interpolate import PchipInterpolator

from headstart import figures as F
from headstart.pair import paths

END, SLOW, FPS, HOLD = 1.5, 4, 20, 3.0      # seconds shown, slow-motion factor, frames per second, seconds held at the end
INCHES = 36
LEVEL = 1.0      # a lead shorter than this many inches counts as level
TURF, MOWN, KNOW = "#1d6140", "#236d48", "#ffd23c"      # same field as the game and the opponent page


def curves(d: pd.DataFrame) -> pd.DataFrame:
    """Average yards gained upfield, man by man, every tenth of a second."""
    q = d[F.ON_EDGE(d) & d.man.isin(F.men_side_by_side(d).index)].dropna(subset=["s10"])
    q = q[q.B.between(*F.TOSS) | (q.B >= F.SURE)]
    key = ["game_id", "play_id", "m"]
    p = paths(duckdb.connect(), q).merge(q.assign(sure=q.B >= F.SURE)[[*key, "man", "sure"]], on=key)
    whole = p[p.k.between(0, END * 10)].groupby(key).k.transform("size") == END * 10 + 1
    p = p[p.k.between(0, END * 10)][whole]
    return p.groupby(["sure", "man", "k"]).up.mean().unstack("k")


def main() -> None:
    c = curves(F.table())
    lead = (c.loc[True] - c.loc[False]).sort_values(int(END * 10))
    men, n = list(lead.index), len(lead)
    out = {"men": n, "ahead after 1.0 s": int((lead[10] * INCHES >= LEVEL).sum()), "ahead after 1.5 s": int((lead[15] * INCHES >= LEVEL).sum()),
           "lead after 1.0 s, inches": float(lead[10].mean() * INCHES), "lead after 1.5 s, inches": float(lead[15].mean() * INCHES)}
    mean = {name: c.loc[s].mean().to_numpy() for s, name in ((False, "coin flip"), (True, "near sure"))}
    out["yards upfield each tenth"] = {k: [round(float(x), 3) for x in v] for k, v in mean.items()}
    out["head start in seconds, to the spot he reaches in 1.0 s when guessing"] = float(1 - np.interp(mean["coin flip"][10], mean["near sure"], np.arange(len(mean["near sure"])) / 10))
    json.dump(out, open("results/race.json", "w"), indent=1); print(out)
    tick = np.arange(int(END * 10) + 1) / 10
    path = {s: PchipInterpolator(tick, c.loc[s].loc[men].to_numpy(), axis=1) for s in (False, True)}

    fig, ax = plt.subplots(figsize=(9, 7.6), dpi=100); fig.subplots_adjust(left=.205, right=.965, top=.83, bottom=.02)
    y = np.arange(n); far = float(path[True](END).max())
    ax.set_xlim(-.12, far + .45); ax.set_ylim(-2.7, n - .1); ax.set_yticks(y, men); ax.tick_params(axis="y", labelcolor=F.INK, labelsize=10)
    ax.set_facecolor(TURF); ax.spines[["left", "bottom"]].set_visible(False); ax.set_xticks([])
    for yard in range(int(far) + 1):
        ax.vlines(yard, -2.7 if yard == 0 else -.75, n - .1, color="white", lw=4 if yard == 0 else 2, zorder=1)
        if yard % 2:
            ax.axvspan(yard, yard + 1, color=MOWN, lw=0, zorder=0)
        if yard:
            ax.text(yard, -1.75, str(yard), size=30, weight="bold", color="white", ha="center", va="center", zorder=2)
    ax.text(.12, -1.75, "Yards upfield", size=13, weight="bold", color="white", va="center", zorder=2)
    F.heading(fig, f"{n} edge rushers, each racing himself", "Every lane is one edge rusher racing himself, slowed four times. Averages of all his real passes, 2023 to 2025.")
    for x, colour, text in ((.022, "white", "Coin-flip downs"), (.192, KNOW, "Near-sure passes")):
        fig.add_artist(plt.Line2D([x + .008], [.862], marker="o", ms=9, markerfacecolor=colour, markeredgecolor=F.INK, markeredgewidth=2, lw=0)); fig.text(x + .022, .862, text, size=11, va="center")
    clock = fig.text(.965, .862, "", size=13, weight="bold", ha="right", va="center")
    gap = ax.hlines(y, 0, 0, color=KNOW, lw=2.6, zorder=2)
    dots = {s: ax.scatter(np.zeros(n), y, s=92 if s else 62, facecolor=KNOW if s else TURF, edgecolor=F.INK if s else "white", lw=1.6 if s else 2.4, zorder=3 + s) for s in (False, True)}

    def draw(t: float) -> Image.Image:
        a, b = path[False](t), path[True](t)
        gap.set_segments([[(p, i), (q, i)] for i, (p, q) in enumerate(zip(a, b))])
        for s, v in ((False, a), (True, b)):
            dots[s].set_offsets(np.column_stack([v, y]))
        clock.set_text(f"{t:.2f} s after the snap" + (f"    {int(((b - a) * INCHES >= LEVEL).sum())} of {n} ahead, by {np.mean(b - a) * INCHES:.0f} inches" if t >= END else ""))
        fig.canvas.draw()
        return Image.fromarray(np.asarray(fig.canvas.buffer_rgba())[..., :3])

    times = np.linspace(0, END, int(END * SLOW * FPS) + 1)
    frames = [draw(t) for t in times]
    frames[-1].save("figures/0_race_still.png")
    palette = frames[-1].quantize(48, dither=Image.Dither.NONE)
    small = [f.quantize(palette=palette, dither=Image.Dither.NONE) for f in frames]
    wait = [700] + [1000 // FPS] * (len(small) - 2) + [int(HOLD * 1000)]
    small[0].save("figures/0_race.gif", save_all=True, append_images=small[1:], duration=wait, loop=0, optimize=False, disposal=1)


if __name__ == "__main__":
    main()
