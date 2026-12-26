"""Tracking paths after the snap, and a rule that picks one example pair of plays instead of picking by eye.

The animation itself (race.py) uses every play, because any single pair is too noisy to stand for the result.

The man: his gain (near-sure minus coin flip) is closest to the average gain of all qualifying men.
The plays: same man, same game, both real passes, lined up on the edge, same side of the ball and same shotgun look,
one coin flip and one near sure. Of those, the pair closest to his own two averages one second after the snap,
in three things at once: speed, ground gained upfield and length of path (each in standard deviations).
"""
from __future__ import annotations

import duckdb
import numpy as np
import pandas as pd

from headstart import figures as F

STEPS = np.arange(-5, 21)      # tenths of a second around the snap


def paths(con: duckdb.DuckDBPyConnection, plays: pd.DataFrame) -> pd.DataFrame:
    """Every tenth of a second: yards moved toward the passer, yards moved sideways, speed."""
    con.register("want", plays[["season", "game_id", "play_id", "m"]])
    parts = [con.execute(f"""
        with trk as (select t.*, w.m from 'data/pq/game_tracking_{y}.parquet' t join want w on w.game_id = t.game_id and w.play_id = t.play_id and w.m = t.nfl_id),
        t0 as (select game_id, play_id, min(time) snap from 'data/pq/game_tracking_{y}.parquet' semi join want using (game_id, play_id) where event = 'ball_snap' group by all)
        select game_id, play_id, m, round(date_diff('millisecond', snap, time) / 100.0)::int k, x, y, s from trk join t0 using (game_id, play_id)
        where k between {STEPS[0]} and {STEPS[-1]}""").df() for y in sorted(plays.season.unique())]
    d = pd.concat(parts).drop_duplicates(["game_id", "play_id", "m", "k"]).sort_values(["game_id", "play_id", "m", "k"])
    at = d[d.k == 0].set_index(["game_id", "play_id", "m"])[["x", "y"]].rename(columns={"x": "x0", "y": "y0"})
    last = d[d.k == 10].set_index(["game_id", "play_id", "m"])[["x"]].rename(columns={"x": "x1"})
    d = d.join(at, on=["game_id", "play_id", "m"]).join(last, on=["game_id", "play_id", "m"])
    way, who = np.sign(d.x1 - d.x0), [d.game_id, d.play_id, d.m]
    step = np.hypot(d.x.diff(), d.y.diff()).where(d.k > 0, 0.0)
    return d.assign(up=(d.x - d.x0) * way, side=(d.y - d.y0) * way, left=((d.y0 - 26.65) * way > 0), run=step.groupby(who).cumsum())


def choose(d: pd.DataFrame) -> tuple[str, pd.DataFrame, pd.DataFrame]:
    men = F.men_side_by_side(d)
    man = (men.gain - men.gain.mean()).abs().idxmin()
    q = d[F.ON_EDGE(d) & (d.man == man)].dropna(subset=["s10"])
    p = paths(duckdb.connect(), q)
    q = q.merge(p[p.k == 0][["game_id", "play_id", "left"]], on=["game_id", "play_id"])
    q = q.merge(p[p.k == 10][["game_id", "play_id", "up", "run"]], on=["game_id", "play_id"])
    toss, sure = q[q.B.between(*F.TOSS)], q[q.B >= F.SURE]
    pairs = toss.merge(sure, on=["game_id", "gun", "left"], suffixes=("_t", "_s"))
    miss = sum(((pairs[f"{c}_{e}"] - half[c].mean()) / half[c].std()) ** 2 for c in ("s10", "up", "run") for e, half in (("t", toss), ("s", sure))) ** .5
    return man, pairs.assign(miss=miss).sort_values("miss"), p


if __name__ == "__main__":
    d = F.table()
    man, pairs, p = choose(d)
    men = F.men_side_by_side(d).loc[man]
    print(man, men.round(2).to_dict(), len(pairs), "pairs")
    txt = duckdb.sql("select distinct game_id, play_id, play_description txt, quarter, down, yards_to_go, game_clock::varchar clock from 'data/pq/player_play.parquet'").df()
    for r in pairs.head(4).itertuples():
        print("----", round(r.miss, 3), r.game_id, r.left, r.gun)
        for pid, B, s in ((r.play_id_t, r.B_t, r.s10_t), (r.play_id_s, r.B_s, r.s10_s)):
            t = txt[(txt.game_id == r.game_id) & (txt.play_id == pid)].iloc[0]
            z = p[(p.game_id == r.game_id) & (p.play_id == pid)]
            print(f"  {pid} p={2**B/(1+2**B):.2f} s10={s:.2f} Q{t.quarter} {t.down}&{t.yards_to_go} {t.clock} | {t.txt[:150]}")
            print("     up", z[z.k.isin([0, 5, 10, 15, 20])].up.round(2).tolist(), "path", z[z.k.isin([5, 10, 15])].run.round(2).tolist(), "side", z[z.k.isin([10, 15, 20])].side.round(2).tolist(), "speed", z[z.k.isin([0, 5, 10, 15])].s.round(2).tolist())
