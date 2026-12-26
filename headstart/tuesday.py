"""The Tuesday job: how much of a head start does each offense hand over, and does last month's answer say anything about Sunday?"""
from __future__ import annotations

import json

import duckdb
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from headstart import figures as F, sheet, test_price as t

FIRST_WEEKS = 4                       # an offense needs this many earlier games before it gets a number
EXAMPLE = {"season": 2025, "week": 18, "offense": "CAR"}
SHUFFLES = 500


def passes_by_offense() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Every snap of all 32 offenses with its pass odds. `d` is how many doublings above a coin flip, from 0 to 3."""
    o = pd.read_parquet("data/pq/own_odds.parquet")
    who = duckdb.sql("select distinct on (game_id, play_id) game_id, play_id, possession_team off from 'data/pq/player_play.parquet' order by all").df()
    week = duckdb.sql("select game_id, week from 'data/pq/games.parquet'").df()
    o = o.merge(who, on=["game_id", "play_id"]).merge(week, on="game_id").dropna(subset=["off"])
    o = o.assign(d=o.B.clip(0, 3))
    return o, o[(o.season_type == "REG") & (o.y == 1)]


def earlier_weeks(p: pd.DataFrame) -> pd.DataFrame:
    """For each offense and week: its average over the weeks already played."""
    w = p.groupby(["season", "off", "week"]).d.agg(["sum", "size"]).reset_index().sort_values(["season", "off", "week"])
    past = w.groupby(["season", "off"])[["sum", "size"]].cumsum() - w[["sum", "size"]]
    w = w.assign(before=past["sum"] / past["size"], games=w.groupby(["season", "off"]).cumcount(), now=w["sum"] / w["size"])
    return w[w.games >= FIRST_WEEKS]


def forecast(q: pd.DataFrame, x: str, by: list[str], units: str = "m", seed: int = 27) -> dict:
    """Extra start speed per doubling, the same man in the same season, men (or offenses) resampled."""
    a = q[["s10", x]] - q.groupby(by)[["s10", x]].transform("mean")
    k, u = pd.factorize(q[units])
    xy, xx = np.bincount(k, a[x] * a.s10), np.bincount(k, a[x] ** 2)
    i = np.random.default_rng(seed).integers(0, len(u), (t.DRAWS, len(u)))
    r = t.row(xy.sum() / xx.sum(), xy[i].sum(1) / xx[i].sum(1), 2)
    return {"rushes": len(q), units: len(u), "est": r["est"], "range90": r["range90"]}


def shuffled(q: pd.DataFrame, real: float, seed: int = 27) -> int:
    """How often does a number that belongs to another offense do as well?"""
    rng, by = np.random.default_rng(seed), [q.m.to_numpy(), q.season.to_numpy()]
    y = (q.s10 - q.groupby(["m", "season"]).s10.transform("mean")).to_numpy()
    keys, beat = q[["season", "week", "off", "before"]].drop_duplicates(), 0
    for _ in range(SHUFFLES):
        s = keys.assign(other=keys.groupby(["season", "week"]).before.transform(lambda v: rng.permutation(v.to_numpy())))
        x = q[["season", "week", "off"]].merge(s, on=["season", "week", "off"], how="left").other
        x = (x - x.groupby(by).transform("mean")).to_numpy()
        beat += (x @ y) / (x @ x) >= real
    return int(beat)


def under_center(e: pd.DataFrame) -> dict:
    """1st and 10 passes with no fake: is a slower start under center also a safer pass, and is it the formation or the lower chance of a pass?"""
    q = e[(e.season_type == "REG") & (e.down == 1) & (e.ytg == 10)]
    ways = {"under center": q[q.gun == 0], "shotgun": q[q.gun == 1]}
    flip = {k: v[v.B.between(*F.TOSS)] for k, v in ways.items()}
    say = lambda v: {"rushes": len(v), "start": round(float(v.s10.mean()), 2), "pressure per 100": round(float(v.press.mean()), 1)}
    return {k: say(v) for k, v in ways.items()} | {f"{k}, coin flip both ways": say(v) for k, v in flip.items()}


def one_week(o: pd.DataFrame) -> pd.DataFrame:
    """The sheet a staff would print for one opponent, from the weeks before the game."""
    q = o[(o.season_type == "REG") & (o.season == EXAMPLE["season"]) & (o.off == EXAMPLE["offense"]) & (o.week < EXAMPLE["week"])]
    q = q.assign(togo=pd.cut(q.ytg, sheet.CUTS, labels=sheet.NAMES).astype(str))
    a = q.groupby(["down", "togo", "gun"]).agg(snaps=("y", "size"), chance=("p", "mean"), passed=("y", "mean")).reset_index()
    start = pd.read_json("results/call_sheet.json").rename(columns={"to go": "togo", "shotgun": "gun"})[["down", "togo", "gun", "inches"]]
    return a.merge(start, on=["down", "togo", "gun"], how="left").sort_values("snaps", ascending=False)


def draw(s: pd.DataFrame) -> None:
    s = s.sort_values("give", ascending=False).reset_index(drop=True)
    fig, ax = plt.subplots(figsize=(9, 8.2)); fig.subplots_adjust(left=.08, right=.96, top=.87, bottom=.02)
    y = np.arange(len(s))
    ax.barh(y, 100 * s.flip, color=F.IDLE, height=.68); ax.barh(y, 100 * s.sure, left=100 - 100 * s.sure, color=F.EDGE, height=.68)
    ax.set_yticks(y, s.off); ax.tick_params(axis="y", labelcolor=F.INK, labelsize=10.5); ax.set_ylim(-.7, len(s) + .6); ax.set_xlim(0, 100)
    ax.text(0, len(s) - .15, "Passes on coin-flip downs: he has to guess", size=10.5, color=F.INK); ax.text(100, len(s) - .15, "Passes on near-sure downs: he knows", size=10.5, color=F.INK, ha="right")
    for i, r in s.iterrows():
        if i in (0, len(s) - 1):
            ax.text(100 * r.flip - 1, i, f"{r.flip:.0%}", ha="right", va="center", color=F.INK, size=10, weight="bold"); ax.text(101 - 100 * r.sure, i, f"{r.sure:.0%}", ha="left", va="center", color="white", size=10, weight="bold")
    ax.set_xticks([]); ax.spines[["left", "bottom"]].set_visible(False)
    F.heading(fig, "Who gives the head start away: every offense in 2025", "Share of each team's regular-season passes. Ordered by average warning, least at the top. The white gap\nis everything in between.")
    F.save(fig, "6_giveaway")


def main() -> None:
    o, p = passes_by_offense()
    teams = p.groupby(["season", "off"]).agg(give=("d", "mean"), sure=("p", lambda v: (v >= .87).mean()), flip=("p", lambda v: (v <= .62).mean()), passes=("d", "size")).reset_index()
    z = earlier_weeks(p)
    d = F.table()
    e = d[(d.grp == "edge") & (d["al"] == "EDGE") & (d.y == 1) & (d.fake == 0)].dropna(subset=["s10"]).merge(o[["game_id", "play_id", "off", "week", "down", "ytg"]], on=["game_id", "play_id"])
    q = e[e.season_type == "REG"].merge(z[["season", "off", "week", "before", "now"]], on=["season", "off", "week"]).sort_values(["m", "game_id", "play_id"], ignore_index=True)
    q = q.assign(team=q.season.astype(str) + q.off)
    press = duckdb.sql("select game_id, play_id, nfl_id m, (time_to_pressure is not null)::int * 100.0 press from 'data/pq/player_play.parquet'").df()
    q, e = (x.merge(press, on=["game_id", "play_id", "m"], how="left") for x in (q, e))
    main_ = forecast(q, "before", ["m", "season"])
    post = e[e.season_type == "POST"].merge(teams[["season", "off", "give"]], on=["season", "off"]).sort_values(["m", "game_id", "play_id"], ignore_index=True)
    quarter = pd.qcut(q.before, 4, labels=False)
    odd = p.assign(k=p.week % 2).groupby(["season", "off", "k"]).d.mean().unstack(); odd = odd - odd.groupby("season").transform("mean")
    week = one_week(o)
    out = {"earlier weeks, same rusher": main_, "offenses resampled": forecast(q, "before", ["m", "season"], "team"), "shuffles that did as well": f"{shuffled(q, main_['est'])} of {SHUFFLES}",
           "by season": {str(y): forecast(g, "before", ["m"]) for y, g in q.groupby("season")}, "playoffs, from the regular season": forecast(post, "give", ["m", "season"]),
           "average start, least to most warning": q.groupby(quarter).s10.mean().round(2).tolist(), "pressure per 100 rushes, least to most warning": q.groupby(quarter).press.mean().round(1).tolist(),
           "1st and 10": under_center(e), "odd weeks against even weeks, r": round(float(odd[0].corr(odd[1])), 2), "earlier weeks against this week, r": round(float(z.before.corr(z.now)), 2),
           "teams 2025": teams[teams.season == 2025].drop(columns="season").sort_values("give").round(3).to_dict("records"), "example": EXAMPLE | {"rows": week.round(5).head(9).to_dict("records"), "snaps": int(week.snaps.sum())}}
    draw(teams[teams.season == 2025])
    with open("results/tuesday.json", "w") as f:
        json.dump(out, f, indent=1)
    for k, v in out.items():
        if k not in ("teams 2025", "example"):
            print(k, v)
    print(teams[teams.season == 2025].sort_values("give").round(2).to_string(index=False)); print(f"\n{EXAMPLE}\n", week.round(2).head(12).to_string(index=False))


if __name__ == "__main__":
    main()
