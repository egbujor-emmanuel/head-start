"""The call sheet: on which downs does an edge rusher get a head start, in inches after one second?"""
from __future__ import annotations

import json

import duckdb
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from headstart import figures as F
from headstart.pair import paths

LEAST_TOSS, LEAST_ROWS, DRAWS = 5, 80, 2000
SPOT = ["down", "togo", "look"]
CUTS, NAMES = [0, 3, 6, 9, 99], ["1 to 3", "4 to 6", "7 to 9", "10+"]
ORDINAL = {1: "1st", 2: "2nd", 3: "3rd", 4: "4th"}


def spots(q: pd.DataFrame) -> pd.DataFrame:
    """Name the look (shotgun, with or without a back, unless pistol or under center) and the distance band."""
    return q.assign(look=q.form.where(q.form.isin(["pistol", "under center"]), "shotgun"), togo=pd.cut(q.ytg, CUTS, labels=NAMES).astype(str))


def chances() -> pd.DataFrame:
    """The chance of a pass in each situation, over every regular-season snap, run or pass, whoever rushed."""
    o = pd.read_parquet("data/pq/own_odds.parquet")
    return spots(o[o.season_type == "REG"]).groupby(SPOT).agg(snaps=("y", "size"), chance=("p_form", "mean"), passes=("y", "mean"))


def rows(d: pd.DataFrame) -> pd.DataFrame:
    """Each real pass, with the inches gained beyond that man's own coin-flip average."""
    q = d[F.ON_EDGE(d)].dropna(subset=["s10"])
    p = paths(duckdb.connect(), q)
    q = q.merge(p[p.k == 10][["game_id", "play_id", "m", "up"]], on=["game_id", "play_id", "m"])
    q = q.merge(pd.read_parquet("data/pq/own_odds.parquet")[["game_id", "play_id", "down", "ytg", "form"]], on=["game_id", "play_id"])
    toss = q[q.B.between(*F.TOSS)].groupby("m").up.agg(["mean", "size"])
    q["extra"] = (q.up - q.m.map(toss[toss["size"] >= LEAST_TOSS]["mean"])) * 36
    return spots(q).dropna(subset=["extra"])


def sheet(q: pd.DataFrame, chance: pd.DataFrame) -> pd.DataFrame:
    rng, out = np.random.default_rng(27), []
    for (down, togo, look), g in q.groupby(SPOT):
        if len(g) < LEAST_ROWS:
            continue
        by = g.groupby("m").extra.agg(["sum", "size"]).to_numpy(float)
        i = rng.integers(0, len(by), (DRAWS, len(by)))
        lo, hi = np.quantile(by[i, 0].sum(1) / by[i, 1].sum(1), [.05, .95])
        out.append({"down": int(down), "to go": togo, "from": look, "rushes": len(g), "snaps": int(chance.snaps[down, togo, look]), "chance": float(chance.chance[down, togo, look]), "passes": float(chance.passes[down, togo, look]), "inches": float(g.extra.mean()), "lo": float(lo), "hi": float(hi)})
    return pd.DataFrame(out).sort_values("inches", ascending=False).reset_index(drop=True)


def draw(t: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(9, 6.9)); fig.subplots_adjust(left=.285, right=.87, top=.81, bottom=.11)
    y = np.arange(len(t))[::-1]
    ax.hlines(y, t.lo, t.hi, color=F.EDGE, lw=2, alpha=.5); ax.scatter(t.inches, y, s=80, color=F.EDGE, edgecolor="white", lw=1.5, zorder=3)
    ax.axvline(0, color=F.SOFT, lw=1.2); ax.text(0, len(t) - .35, "His own coin-flip start", ha="center", size=11, color=F.SOFT, bbox=dict(facecolor="white", edgecolor="none", pad=2))
    ax.set_yticks(y, [f"{ORDINAL[r.down]} and {r['to go']}" + ("" if r["from"] == "shotgun" else f", {r['from']}") for _, r in t.iterrows()]); ax.tick_params(axis="y", labelcolor=F.INK, labelsize=11)
    for yy, p in zip(y, t["chance"]):
        ax.text(1.03, yy, f"{p:.0%}", transform=ax.get_yaxis_transform(), va="center", size=10.5)
    ax.text(1.03, len(t) - .35, "Chance of a pass", transform=ax.get_yaxis_transform(), size=10, color=F.SOFT)
    ax.set_ylim(-.7, len(t) + .1); ax.xaxis.grid(True, color=F.HAIR); ax.set_axisbelow(True); ax.spines[["left", "bottom"]].set_visible(False)
    ax.set_xlabel("Inches gained or lost one second after the snap, against his own coin-flip downs")
    F.heading(fig, "The call sheet: which downs hand an edge rusher a head start", "Starts on real passes, regular season 2023 to 2025. Shotgun unless it says otherwise; situations with 80 or more rushes.\nThe chance of a pass is over every snap in that situation, run or pass. Lines show 90% ranges.")
    F.save(fig, "5_call_sheet")


if __name__ == "__main__":
    t = sheet(rows(F.table()), chances()); draw(t); t.to_json("results/call_sheet.json", orient="records", indent=1); print(t.round(2).to_string())
