"""Does a quicker start go with more pressure? The same man, the same game, with how sure the pass was held fixed."""
from __future__ import annotations

import json

import duckdb
import numpy as np
import pandas as pd

from headstart import figures as F, sheet, test_price as t

GAMES = {"regular season": ("REG",), "preseason and playoffs": ("PRE", "POST")}


def table(d: pd.DataFrame, kinds: tuple[str, ...]) -> pd.DataFrame:
    q = d[(d.grp == "edge") & (d["al"] == "EDGE") & d.season_type.isin(kinds) & (d.y == 1) & (d.fake == 0)].dropna(subset=["s10"])
    got = duckdb.sql("select game_id, play_id, nfl_id m, (time_to_pressure is not null)::int * 100.0 press from 'data/pq/player_play.parquet'").df()
    odds = pd.read_parquet("data/pq/own_odds.parquet")[["game_id", "play_id", "down", "ytg"]]
    return q.merge(got, on=["game_id", "play_id", "m"]).merge(odds, on=["game_id", "play_id"]).sort_values(["m", "game_id", "play_id"], ignore_index=True)


def pressure_per_speed(q: pd.DataFrame, seed: int = 27) -> dict:
    """Pressure points for each extra yd/s one second after the snap; man-game averages, odds, down, distance, spot and shotgun removed."""
    q = q.assign(**{"al": q.down.astype(str) + "_" + pd.cut(q.ytg, sheet.CUTS, labels=sheet.NAMES).astype(str)})
    r = t.within(q, ["press", "s10", "B"])
    b = r.B.to_numpy()
    x, y = (v - b * (v @ b) / (b @ b) for v in (r.s10.to_numpy(), r.press.to_numpy()))
    k, men = pd.factorize(q.m)
    xy, xx = np.bincount(k, x * y), np.bincount(k, x * x)
    i = np.random.default_rng(seed).integers(0, len(men), (t.DRAWS, len(men)))
    return {"rushes": len(q), "pressure rate": float(q.press.mean()), "points per yd/s": t.row(xy.sum() / xx.sum(), xy[i].sum(1) / xx[i].sum(1), 2)}


def pressure_on_the_jump(q: pd.DataFrame, seed: int = 27) -> dict:
    """Pressure points from a coin flip to 8 to 1 (three doublings), the same man in the same game: everything that comes with the jump."""
    r = t.within(q, ["press", "B"])
    b, p = r.B.to_numpy(), r.press.to_numpy()
    k, men = pd.factorize(q.m)
    xy, xx = np.bincount(k, b * p), np.bincount(k, b * b)
    i = np.random.default_rng(seed).integers(0, len(men), (t.DRAWS, len(men)))
    return t.row(3 * xy.sum() / xx.sum(), 3 * xy[i].sum(1) / xx[i].sum(1), 1)


if __name__ == "__main__":
    d = F.table()
    out = {}
    for name, kinds in GAMES.items():
        q = table(d, kinds)
        out[name] = pressure_per_speed(q) | {"points on the full jump": pressure_on_the_jump(q)}
    json.dump(out, open("results/value.json", "w"), indent=1); print(json.dumps(out, indent=1))
