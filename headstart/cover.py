"""The cover of the entry: the real end of the race, 25 men 1.5 seconds after the snap. Open dot guessing, solid dot knowing."""
from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np

from headstart import figures as F, race

SPLIT = .46      # the title keeps the left of the field


def main() -> None:
    c = race.curves(F.table()); end = int(race.END * 10)
    guess, know = c.loc[False][end], c.loc[True][end]
    men = (know - guess).sort_values().index
    a, b, y = guess[men].to_numpy(), know[men].to_numpy(), np.arange(len(men))
    fig = plt.figure(figsize=(11.2, 5.6), dpi=200, facecolor=race.TURF)
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_facecolor(race.TURF); ax.axis("off")
    low, high = min(a.min(), b.min()) - .12, max(a.max(), b.max()) + .15
    wide = (high - low) / (1 - SPLIT); left = high - wide
    ax.set_xlim(left, high); ax.set_ylim(-1.1, len(men) + .1)
    for k in np.arange(np.floor(left * 2) / 2, high, .5):
        if round(k * 2) % 2:
            ax.axvspan(k, k + .5, color=race.MOWN, lw=0, zorder=0)
        if k > low:
            ax.axvline(k, color="white", lw=2, alpha=.55, zorder=1)
    ax.hlines(y, a, b, color=race.KNOW, lw=4, zorder=2)
    ax.scatter(a, y, s=95, facecolor=race.TURF, edgecolor="white", lw=2.8, zorder=3)
    ax.scatter(b, y, s=150, facecolor=race.KNOW, edgecolor=F.INK, lw=2, zorder=4)
    fig.text(.045, .60, "Head Start", size=66, weight="bold", color="white", va="center")
    fig.text(.047, .42, "What knowing a pass is coming\nis worth, in Combine speed", size=21, color="white", va="center", linespacing=.78)
    for x, solid, text in ((.047, False, "Guessing"), (.18, True, "Knowing")):
        fig.add_artist(plt.Line2D([x + .008], [.17], marker="o", ms=13 if solid else 11, markerfacecolor=race.KNOW if solid else race.TURF, markeredgecolor=F.INK if solid else "white", markeredgewidth=2.4, lw=0))
        fig.text(x + .026, .17, text, size=17, color="white", va="center")
    fig.savefig("figures/cover.png", facecolor=race.TURF); plt.close(fig)


if __name__ == "__main__":
    main()
