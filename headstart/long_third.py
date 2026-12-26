"""Two small checks behind the writeup: the opening pair of plays, and third-and-long against shorter third downs that are just as sure to be passes."""
from __future__ import annotations

import json

import duckdb
import numpy as np
import pandas as pd

from headstart import figures as F, test_price as t
from headstart.pair import paths

NEAR_SURE, LONG = .87, 10
OPENING = {"game": 2025111700, "man": "Donovan Ezeiruaku", "plays": (368, 2173)}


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


def opening(d: pd.DataFrame) -> list[dict]:
    q = d[(d.game_id == OPENING["game"]) & (d.man == OPENING["man"]) & d.play_id.isin(OPENING["plays"])]
    odds = pd.read_parquet("data/pq/own_odds.parquet")[["game_id", "play_id", "down", "ytg", "p"]]
    q = q.merge(odds, on=["game_id", "play_id"]).sort_values("play_id")
    return [{"play": int(r.play_id), "down": int(r.down), "to go": int(r.ytg), "pass odds": round(float(r.p), 2), "speed after 1.0 s": round(float(r.s10), 2)} for r in q.itertuples()]


if __name__ == "__main__":
    d = F.table()
    q = rushes(d)
    reg = q[q.season_type == "REG"]
    parts = {"regular season": reg, "preseason and playoffs": q[q.season_type != "REG"]} | {str(y): g for y, g in reg.groupby("season")}
    out = {"opening pair": opening(d), "third and 10+ against shorter": {name: {"yards per second": gap(g, "s10"), "inches": gap(g, "inches")} for name, g in parts.items()}}
    json.dump(out, open("results/long_third.json", "w"), indent=1)
    print(json.dumps(out))
