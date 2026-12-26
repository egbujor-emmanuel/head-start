"""The still figures. Every number is read from results/ or computed from the table behind them."""
from __future__ import annotations

import json
from pathlib import Path

import duckdb
import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

from headstart import own_games

INK, SOFT, HAIR, EDGE, BLOCK, IDLE = "#191919", "#666666", "#e4e4e4", "#257de0", "#f47230", "#a9a9a9"
TOSS, SURE = (-.5, .7), 2.8     # doublings: about 41 to 62% pass, and 87% or more
MIN_EACH = 15
ON_EDGE = lambda d: (d.grp == "edge") & (d["al"] == "EDGE") & (d.season_type == "REG") & (d.y == 1) & (d.fake == 0)
for face in (Path(__file__).parent / "fonts").glob("*.ttf"):
    font_manager.fontManager.addfont(face)
plt.rcParams.update({"font.family": "Saira SemiCondensed", "font.weight": 500, "axes.labelweight": 500, "axes.unicode_minus": False, "font.size": 12, "text.color": INK, "axes.labelcolor": SOFT, "xtick.color": SOFT, "ytick.color": SOFT,
                     "axes.edgecolor": HAIR, "axes.spines.top": False, "axes.spines.right": False, "axes.linewidth": 1, "xtick.major.size": 0, "ytick.major.size": 0, "ytick.alignment": "center", "svg.fonttype": "none"})


def table() -> pd.DataFrame:
    d = pd.read_parquet("data/pq/own_all.parquet")
    names = duckdb.sql("select nfl_id m, display_name man from 'data/pq/players.parquet'").df()
    return d.merge(names, on="m", how="left")


def heading(fig, title: str, sub: str) -> None:
    fig.text(.02, .975, title, size=16, weight="bold", va="top")
    fig.text(.02, .975 - .35 / fig.get_figheight(), sub, size=11.5, color=SOFT, va="top", linespacing=.98)


def save(fig, name: str) -> None:
    fig.savefig(f"figures/{name}.png", dpi=170, facecolor="white")
    plt.close(fig)


def men_side_by_side(d: pd.DataFrame) -> pd.DataFrame:
    q = d[ON_EDGE(d)].dropna(subset=["s10"])
    toss, sure = q[q.B.between(*TOSS)].groupby("man").s10.agg(["mean", "size"]), q[q.B >= SURE].groupby("man").s10.agg(["mean", "size"])
    t = toss.join(sure, lsuffix="_toss", rsuffix="_sure", how="inner")
    t = t[(t.size_toss >= MIN_EACH) & (t.size_sure >= MIN_EACH)]
    return t.assign(gain=t.mean_sure - t.mean_toss).sort_values("gain")


def fig_men(d: pd.DataFrame) -> dict:
    t = men_side_by_side(d)
    fig, ax = plt.subplots(figsize=(8, 7.8)); fig.subplots_adjust(left=.25, right=.93, top=.85, bottom=.09)
    y, up = np.arange(len(t)), t.gain > 0
    ax.hlines(y, t.mean_toss, t.mean_sure, color=[EDGE if u else IDLE for u in up], lw=2, alpha=.55)
    ax.scatter(t.mean_toss, y, s=62, color=IDLE, edgecolor="white", lw=1.5, zorder=3)
    ax.scatter(t.mean_sure, y, s=62, color=EDGE, edgecolor="white", lw=1.5, zorder=4)
    ax.set_yticks(y, t.index); ax.tick_params(axis="y", labelcolor=INK, labelsize=10); ax.set_ylim(-.8, len(t) + .5)
    ax.xaxis.grid(True, color=HAIR, lw=1); ax.set_axisbelow(True); ax.spines[["left", "bottom"]].set_visible(False)
    ax.set_xlabel("Speed one second after the snap (yards per second)")
    top = len(t) - 1
    ax.annotate("Coin-flip down", (t.mean_toss.iloc[-1], top), (0, 11), textcoords="offset points", ha="center", size=10, color=SOFT)
    ax.annotate("Near-sure pass", (t.mean_sure.iloc[-1], top), (0, 11), textcoords="offset points", ha="center", size=10, color=INK)
    heading(fig, f"{'All' if up.all() else f'{int(up.sum())} of'} {len(t)} edge rushers start quicker when a pass is easy to see coming",
            "Same man, a pass both times. Down, distance, score and clock made it a coin flip or near sure.\nRegular season 2023 to 2025, snaps lined up on the edge, men with 15 or more of each kind.")
    save(fig, "1_men")
    return {"men": len(t), "quicker": int(up.sum()), "mean gain": float(t.gain.mean()), "median gain": float(t.gain.median())}


def fig_knowing() -> None:
    reg, new = (json.load(open(f"results/own_{k}.json")) for k in ("regular", "unseen"))
    lines = [("edge pass", "Edge rushers, real passes", EDGE), ("edge run", "Edge rushers, runs", EDGE),
             ("tackle pass", "Tackles, real passes", BLOCK), ("tackle run", "Tackles, runs", BLOCK)]
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.9), sharex=True, sharey=True); fig.subplots_adjust(left=.215, right=.97, top=.72, bottom=.13, wspace=.07)
    for ax, src, name in zip(axes, (reg, new), ("Regular season: where we found it", "Preseason and playoffs: the test")):
        for i, (key, _, colour) in enumerate(lines):
            r = src[key]; yy = len(lines) - 1 - i
            ax.hlines(yy, *r["range90"], color=colour, lw=2); ax.scatter(r["est"], yy, s=80, color=colour, edgecolor="white", lw=1.5, zorder=3)
            ax.text(r["range90"][1] + .004, yy, f"{r['est']:+.3f}", va="center", size=10.5)
        ax.axvline(0, color=SOFT, lw=1.2); ax.set_title(name, loc="left", size=11, weight="bold", color=INK, pad=8)
        ax.xaxis.grid(True, color=HAIR); ax.set_axisbelow(True); ax.spines[["left", "bottom"]].set_visible(False); ax.set_ylim(-.6, 3.6); ax.set_xlim(-.022, .175)
        ax.set_yticks(range(4), [l[1] for l in lines][::-1]); ax.tick_params(axis="y", labelcolor=INK)
    fig.supxlabel("Extra speed each time the odds of a pass double (yards per second)", size=11, color=SOFT, y=.015)
    heading(fig, "On passes the head start repeats in new games. On runs it is thin.",
            "What each man listed as an end, outside linebacker or tackle gains every time the odds of a pass double, against himself in the\nsame game. Passes one second after the snap, runs half a second after. Lines show 90% ranges.")
    save(fig, "2_knowing")


def fig_price(d: pd.DataFrame) -> None:
    r = json.load(open("results/price.json")); h = r["headline"]
    q = d[ON_EDGE(d)].dropna(subset=["s10", "sensor top speed"])
    g = q.groupby("man").agg(v=("s10", "mean"), f=("sensor top speed", "first"), n=("s10", "size")); g = g[g.n >= 30]
    b = h["speed_per_unit"]; a = np.average(g.v, weights=g.n) - b * np.average(g.f, weights=g.n)
    fig, ax = plt.subplots(figsize=(8.6, 6)); fig.subplots_adjust(left=.09, right=.97, top=.82, bottom=.12)
    x = np.array([g.f.min() - .05, g.f.max() + .05]); ax.plot(x, a + b * x, color=IDLE, lw=2, zorder=1)
    ax.scatter(g.f, g.v, s=18 + g.n / 9, color=EDGE, alpha=.8, edgecolor="white", lw=1.2, zorder=3)
    x0 = float(np.quantile(g.f, .30)); y0 = a + b * x0
    ax.annotate("", (x0, y0 + h["speed"]), (x0, y0), arrowprops=dict(arrowstyle="-|>", color=INK, lw=2, shrinkA=0, shrinkB=0), zorder=5)
    ax.annotate("", (x0 + h["price"], y0 + h["speed"]), (x0, y0 + h["speed"]), arrowprops=dict(arrowstyle="-|>", color=INK, lw=2, shrinkA=0, shrinkB=0), zorder=5)
    ax.annotate(f"Knowing adds {h['speed']:.2f} yd/s to his start,\nbeyond what blockers do. A man would need\n{h['price']:.2f} yd/s more Combine speed to match it.", (x0, y0 + h["speed"]), (-14, 40), textcoords="offset points",
                ha="right", size=10.5, linespacing=.98, arrowprops=dict(arrowstyle="-", color=SOFT, lw=1))
    ax.set_xlabel("Tracked top speed in the Combine 40-yard dash (yards per second)"); ax.set_ylabel("Speed one second after the snap (yards per second)")
    ax.yaxis.grid(True, color=HAIR); ax.set_axisbelow(True); ax.spines["left"].set_visible(False)
    heading(fig, f"Knowing a pass is coming is worth {h['price']:.2f} yd/s of Combine speed",
            f"That is {h['gaps']:.1f} of the usual spread among edge rushers (90% range {h['gaps_lo']:.1f} to {h['gaps_hi']:.1f}). Each dot is one man, sized by rushes, and\nthe line gives more weight to men with more rushes. Regular season, r = {h['r']:.2f}, {h['men']} men.")
    save(fig, "3_price")


def fig_curve() -> None:
    c, h = pd.read_csv("results/price_curve.csv").sort_values("gaps").reset_index(drop=True), json.load(open("results/price.json"))["headline"]
    k = int((c.gaps - h["gaps"]).abs().idxmin())
    rows = [("who", "lined up on the edge", "Lined up on the edge"), ("who", "listed DE or OLB", "Listed as DE or OLB"), ("blockers", "raw", "Tackles not subtracted"), ("blockers", "minus tackles", "Tackles subtracted"), ("games", "regular season", "Regular season"), ("games", "preseason and playoffs", "Preseason, playoffs"), ("games", "all games", "All games"),
            ("weight", "equal weight", "At equal body weight"), ("measure", "sensor top speed", "Combine sensor speed"), ("measure", "stopwatch 40 time", "Stopwatch 40 time"), ("fakes", "all passes", "Fake handoffs kept in"), ("compare", "same season", "Same man, same season"), ("least", 100, "100+ rushes only")]
    fig, (ax, low) = plt.subplots(2, 1, figsize=(10, 7.4), sharex=True, height_ratios=[1.35, 1]); fig.subplots_adjust(left=.205, right=.975, top=.84, bottom=.03, hspace=.06)
    x = np.arange(len(c)); ax.vlines(x, c.gaps_lo, c.gaps_hi.clip(upper=7), color="#cce3fd", lw=1.4); ax.scatter(x, c.gaps, s=9, color=EDGE, zorder=3)
    ax.scatter(k, h["gaps"], s=95, color=INK, edgecolor="white", lw=1.5, zorder=5)
    ax.annotate(f"Our headline, {h['gaps']:.1f}: {k + 1}th smallest of {len(c)}", (k, h["gaps"]), (10, 92), textcoords="offset points", size=11, arrowprops=dict(arrowstyle="-", color=SOFT, lw=1))
    ax.axhline(0, color=SOFT, lw=1.2); ax.set_ylim(-.15, 7); ax.set_ylabel("Worth of knowing, in usual\nspreads among edge rushers", linespacing=.95); ax.yaxis.grid(True, color=HAIR); ax.set_axisbelow(True)
    for i, (col, val, label) in enumerate(rows):
        on = x[(c[col].astype(str) == str(val)).to_numpy()]
        low.scatter(on, np.full(len(on), len(rows) - 1 - i), marker="|", s=48, color=INK if k in on else IDLE, lw=1.3)
    low.set_yticks(range(len(rows)), [r[2] for r in rows][::-1]); low.tick_params(axis="y", labelcolor=INK, labelsize=10); low.set_ylim(-.7, len(rows) - .3); low.set_xticks([])
    for a in (ax, low): a.spines[["left", "bottom"]].set_visible(False); a.set_xlim(-2, len(c) + 1)
    heading(fig, f"The price of knowing, counted {len(c)} ways", "Each blue dot is one way to count, with its 90% range (cut at 7). Only ways whose Combine measure has a sure link to game speed\ncan give a price. Ways that do not subtract tackles run higher. Darker rows below are choices our headline makes.")
    save(fig, "4_ways")


def fig_choices() -> None:
    """Change one choice at a time and see what happens to the headline."""
    r = json.load(open("results/price.json")); one, h = r["one change at a time"], r["headline"]
    rows = [("Our price", h, INK), ("Every man listed as DE or OLB, wherever he lined up", one["listed DE or OLB"], EDGE), ("At equal body weight", one["equal weight"], EDGE), ("All games, not only the regular season", one["all games"], EDGE),
            ("Men with 100 or more rushes", one["100"], EDGE), ("Fake handoffs kept in", one["all passes"], EDGE), ("Odds that know the exact formation", one["exact formation"], EDGE), ("What tackles gain is not taken away", one["raw"], EDGE), ("What tackles gain, as a share of their speed", one["as a share of speed"], EDGE),
            ("Preseason and playoff games only", None, None), ("Combine speed one second into the 40", None, None)]
    fig, ax = plt.subplots(figsize=(9, 5.9)); fig.subplots_adjust(left=.4, right=.95, top=.82, bottom=.115)
    for y, (_, v, colour) in zip(range(len(rows))[::-1], rows):
        if v is None:
            ax.text(.02, y, "No price: no sure link to game starts", va="center", size=10.5, color=SOFT, bbox=dict(facecolor="white", edgecolor="none", pad=1.5)); continue
        ax.hlines(y, v["lo"], v["hi"], color=colour, lw=2, alpha=.6); ax.scatter(v["price"], y, s=80, color=colour, edgecolor="white", lw=1.5, zorder=3); ax.text(v["hi"] + .02, y, f"{v['price']:.2f}", va="center", size=10.5, bbox=dict(facecolor="white", edgecolor="none", pad=1.5), zorder=4)
    ax.axvline(0, color=SOFT, lw=1.2); ax.axvline(h["price"], color=INK, lw=1, ls=(0, (2, 3)), alpha=.5, zorder=0)
    ax.set_yticks(range(len(rows))[::-1], [x[0] for x in rows]); ax.tick_params(axis="y", labelcolor=INK, labelsize=11); ax.set_ylim(-.6, len(rows) - .4); ax.set_xlim(-.4, 1.55)
    ax.xaxis.grid(True, color=HAIR); ax.set_axisbelow(True); ax.spines[["left", "bottom"]].set_visible(False); ax.set_xlabel("Worth of knowing, in yards per second of Combine top speed")
    heading(fig, "The price depends on how we count, most of all on the tackles", "Each row changes one thing. Tackles are slower at that moment, so as a share of speed they gain as much as\nrushers do, and nothing is left over. Lines show 90% ranges.")
    save(fig, "4_choices")


if __name__ == "__main__":
    d = table(); out = fig_men(d); fig_knowing(); fig_price(d); fig_choices(); fig_curve()
    json.dump(out, open("results/men.json", "w"), indent=1); print(out)
