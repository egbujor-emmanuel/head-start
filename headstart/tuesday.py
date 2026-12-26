"""Two weekly ideas we tested and do not lean on: ranking offenses by how much warning they give, and passing from under center."""
from __future__ import annotations

import json

import duckdb
import numpy as np
import pandas as pd

from headstart import figures as F, test_price as t

FIRST_WEEKS = 4                       # an offense needs this many earlier games before it gets a number
SWAPS = 1000


def passes_by_offense() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Every snap of all 32 offenses with its pass odds. `d` is how many doublings above a coin flip, from 0 to 3."""
    o = pd.read_parquet("data/pq/own_odds.parquet")
    who = duckdb.sql("select distinct on (game_id, play_id) game_id, play_id, possession_team as off from 'data/pq/player_play.parquet' order by all").df()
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


def with_margin(q: pd.DataFrame, by: list[str], seed: int = 27) -> dict:
    """The same forecast with the offense's average score margin in the same earlier games held fixed. Offenses resampled."""
    a = q[["s10", "before", "margin"]] - q.groupby(by)[["s10", "before", "margin"]].transform("mean")
    k, u = pd.factorize(q.team, sort=True)
    x, xx, xy = a[["before", "margin"]].to_numpy(), np.zeros((len(u), 2, 2)), np.zeros((len(u), 2))
    np.add.at(xx, k, x[:, :, None] * x[:, None, :]); np.add.at(xy, k, x * a.s10.to_numpy()[:, None])
    rng, fit = np.random.default_rng(seed), lambda i: np.linalg.solve(xx[i].sum(0), xy[i].sum(0))[0]
    r = t.row(fit(np.arange(len(u))), np.array([fit(rng.integers(0, len(u), len(u))) for _ in range(t.DRAWS)]), 2)
    return {"est": r["est"], "range90": r["range90"]}


def swapped(q: pd.DataFrame, z: pd.DataFrame, real: float, seed: int = 27) -> int:
    """How often does another offense's whole season of numbers do as well?"""
    rng, by, beat = np.random.default_rng(seed), [q.m.to_numpy(), q.season.to_numpy()], 0
    y = (q.s10 - q.groupby(["m", "season"]).s10.transform("mean")).to_numpy()
    grid = {s: g.pivot(index="off", columns="week", values="before").ffill(axis=1).bfill(axis=1) for s, g in z.groupby("season")}
    spot = {s: (np.flatnonzero(q.season == s), g.index.get_indexer(q.off[q.season == s]), g.columns.get_indexer(q.week[q.season == s])) for s, g in grid.items()}
    for _ in range(SWAPS):
        x = np.empty(len(q))
        for s, (rows, off, week) in spot.items():
            x[rows] = grid[s].to_numpy()[rng.permutation(len(grid[s]))[off], week]
        x = x - pd.Series(x).groupby(by).transform("mean").to_numpy()
        beat += (x @ y) / (x @ x) >= real
    return int(beat)


def under_center(e: pd.DataFrame) -> dict:
    """1st and 10 passes with no fake: is a slower start under center also a safer pass, and is it the formation or the lower chance of a pass?"""
    q = e[(e.season_type == "REG") & (e.down == 1) & (e.ytg == 10)]
    ways = {"under center": q[q.form == "under center"], "shotgun": q[q.form == "shotgun"]}
    flip = {k: v[v.B.between(*F.TOSS)] for k, v in ways.items()}
    say = lambda v: {"rushes": len(v), "start": round(float(v.s10.mean()), 2), "pressure per 100": round(float(v.press.mean()), 1)}
    return {k: say(v) for k, v in ways.items()} | {f"{k}, coin flip both ways": say(v) for k, v in flip.items()}


def main() -> None:
    o, p = passes_by_offense()
    z = earlier_weeks(p)
    margin = o[o.season_type == "REG"].groupby(["season", "off", "week"]).sd.mean().groupby(["season", "off"]).transform(lambda v: v.expanding().mean().shift()).rename("margin")
    d = F.table()
    e = d[(d.grp == "edge") & (d["al"] == "EDGE") & (d.y == 1) & (d.fake == 0)].dropna(subset=["s10"]).merge(o[["game_id", "play_id", "off", "week", "down", "ytg", "form"]], on=["game_id", "play_id"])
    press = duckdb.sql("select game_id, play_id, nfl_id m, (time_to_pressure is not null)::int * 100.0 press from 'data/pq/player_play.parquet'").df()
    e = e.merge(press, on=["game_id", "play_id", "m"], how="left")
    q = e[e.season_type == "REG"].merge(z[["season", "off", "week", "before"]], on=["season", "off", "week"]).join(margin, on=["season", "off", "week"]).sort_values(["m", "game_id", "play_id"], ignore_index=True)
    q = q.assign(team=q.season.astype(str) + q.off)
    alone = forecast(q, "before", ["m", "season"], "team")
    quarter = pd.qcut(q.before, 4, labels=False)
    out = {"warning in earlier weeks, same rusher": alone, "with past score margin held fixed": with_margin(q, ["m", "season"]), "whole-season swaps that did as well": f"{swapped(q, z, alone['est'])} of {SWAPS}",
           "warning against past margin, r": round(float(q.before.corr(q.margin)), 2), "pressure per 100 rushes, least to most warning": q.groupby(quarter).press.mean().round(1).tolist(), "1st and 10": under_center(e)}
    with open("results/tuesday.json", "w") as f:
        json.dump(out, f, indent=1)
    for k, v in out.items():
        print(k, v)


if __name__ == "__main__":
    main()
