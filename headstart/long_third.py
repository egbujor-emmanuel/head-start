"""Two small checks behind the writeup: the opening pair of plays, and third-and-long against shorter third downs that are just as sure to be passes."""
from __future__ import annotations

import json

import duckdb
import numpy as np
import pandas as pd

from headstart import figures as F, test_price as t
from headstart.own_games import SEASONS
from headstart.pair import paths

NEAR_SURE, LONG = .87, 10
LEFT_OUT = 2025111700      # one game is left out of the search for an example, out of respect


def rushes(d: pd.DataFrame) -> pd.DataFrame:
    """Real passes from the edge on third down in shotgun, near sure to be a pass, with inches gained upfield after one second."""
    q = d[(d.grp == "edge") & (d["al"] == "EDGE") & (d.y == 1) & (d.fake == 0) & (d.gun == 1)].dropna(subset=["s10"])
    q = q.merge(pd.read_parquet("data/pq/own_odds.parquet")[["game_id", "play_id", "down", "ytg", "p"]], on=["game_id", "play_id"])
    q = q[(q.down == 3) & (q.p >= NEAR_SURE)]
    p = paths(duckdb.connect(), q)
    q = q.merge(p[p.k == 10][["game_id", "play_id", "m", "up"]], on=["game_id", "play_id", "m"])
    return q.assign(inches=q.up * 36, long=(q.ytg >= LONG).astype(float)).sort_values(["m", "game_id", "play_id"], ignore_index=True)


def gap(q: pd.DataFrame, y: str, seed: int = 27) -> dict:
    """Third-and-10-or-more minus shorter third downs: the same man in the same season, with the odds held fixed; men resampled."""
    z = q[[y, "long", "B"]].astype(float)
    z = z - z.groupby([q.m, q.season]).transform("mean")
    x, v = z[["long", "B"]].to_numpy(), z[y].to_numpy()
    k, men = pd.factorize(q.m)
    xx = np.stack([np.bincount(k, x[:, i] * x[:, j], len(men)) for i in (0, 1) for j in (0, 1)], 1).reshape(-1, 2, 2)
    xy = np.stack([np.bincount(k, x[:, i] * v, len(men)) for i in (0, 1)], 1)
    i = np.random.default_rng(seed).integers(0, len(men), (t.DRAWS, len(men)))
    draws = np.linalg.solve(xx[i].sum(1), xy[i].sum(1)[..., None])[:, 0, 0]
    est = t.row(np.linalg.solve(xx.sum(0), xy.sum(0))[0], draws, 2)
    return {"long": int(q.long.sum()), "shorter": int((1 - q.long).sum()), "est": est["est"], "range90": est["range90"]}


def opening(d: pd.DataFrame) -> dict:
    """The example that opens the writeup, picked by rule from the latest season: one coin-flip and one near-sure pass, same man, game, down, distance,
    exact formation and receiver set, on first down, closest to that man's own two averages."""
    men = F.men_side_by_side(d)
    q = d[F.ON_EDGE(d) & d.man.isin(men.index) & (d.game_id != LEFT_OUT)].dropna(subset=["s10"])
    q = q.merge(pd.read_parquet("data/pq/own_odds.parquet")[["game_id", "play_id", "down", "ytg", "p", "form", "receivers"]], on=["game_id", "play_id"])
    q = q[(q.down == 1) & (q.season == max(SEASONS))]
    pairs = q[q.B.between(*F.TOSS)].merge(q[q.B >= F.SURE], on=["m", "man", "game_id", "form", "receivers", "down", "ytg"], suffixes=("_flip", "_sure")).join(men[["mean_toss", "mean_sure"]], on="man")
    best = pairs.assign(miss=np.hypot(pairs.s10_flip - pairs.mean_toss, pairs.s10_sure - pairs.mean_sure)).sort_values(["miss", "game_id", "play_id_flip"]).iloc[0]
    side = lambda k: {"play": int(best[f"play_id_{k}"]), "pass odds": round(float(best[f"p_{k}"]), 2), "speed after 1.0 s": round(float(best[f"s10_{k}"]), 2)}
    return {"pairs": len(pairs), "man": best.man, "game": int(best.game_id), "down": int(best.down), "to go": int(best.ytg), "formation": best.form, "receivers": best.receivers, "coin flip": side("flip"), "near sure": side("sure")}


if __name__ == "__main__":
    d = F.table()
    q = rushes(d)
    reg = q[q.season_type == "REG"]
    parts = {"regular season": reg, "preseason and playoffs": q[q.season_type != "REG"]} | {str(y): g for y, g in reg.groupby("season")}
    out = {"opening pair": opening(d), "third and 10+ against shorter": {name: {"yards per second": gap(g, "s10"), "inches": gap(g, "inches")} for name, g in parts.items()}}
    json.dump(out, open("results/long_third.json", "w"), indent=1)
    print(json.dumps(out))
