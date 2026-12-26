"""One row per man and play, in the same shape for both datasets."""
from __future__ import annotations

from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

ODDS = "data/pq/odds_v2.parquet"
EDGE, TACKLE = ("DE", "OLB"), ("T",)
MAX_DEPTH = 2.0      # yards off the ball for an edge man to count as on the line
MAX_SET_SPEED = 1.0  # yd/s just before the snap; faster means he was already moving
COLUMNS = ["season", "game_id", "play_id", "m", "grp", "al", "gun", "y", "fake", "B", "s5", "s10", "forty", "wt"]


SLIM = "gameId, playId, nflId, displayName, frameId, frameType, playDirection, x, y, s"


def slim(con: duckdb.DuckDBPyConnection, raw: str) -> None:
    """Keep only the columns we use, one week at a time, so 8 GB of memory is enough."""
    for f in sorted(Path(raw).glob("tracking_week_*.csv")):
        out = f.with_suffix(".parquet")
        if not out.exists():
            con.execute(f"copy (select {SLIM} from read_csv('{f.as_posix()}', nullstr=['NA',''], sample_size=20000)) to '{out.as_posix()}' (format parquet)")


def explored(con: duckdb.DuckDBPyConnection) -> pd.DataFrame:
    """2023-2025 rookies: the data every finding came from."""
    edge = con.execute(f"""
        select r.season, r.game_id, r.play_id, r.m, 'edge' grp, r.lup al, r.fake, r.s5, r.s10, r.forty, r.wt,
               o.shotgun gun, o.y, o.B
        from 'data/pq/rush.parquet' r join '{ODDS}' o using (game_id, play_id)
        where r.pos in {EDGE} and r.job""").df()
    tackle = con.execute(f"""
        select d.season, d.game_id, d.play_id, d.nfl_id m, 'tackle' grp, d.lup al, k.fake, d.s5, d.s10,
               null::double forty, null::double wt, o.shotgun gun, o.y, o.B
        from 'data/pq/doubt.parquet' d
        join (select distinct game_id, play_id, fake from 'data/pq/rush.parquet') k using (game_id, play_id)
        join '{ODDS}' o using (game_id, play_id)
        where d.pos = 'T' and coalesce(d.sset, 0) < {MAX_SET_SPEED} and coalesce(d.nul, 'N') <> 'Y'""").df()
    return pd.concat([edge, tackle], ignore_index=True)[COLUMNS]


def unseen(con: duckdb.DuckDBPyConnection, raw: str, combine: pd.DataFrame, odds: str = ODDS) -> pd.DataFrame:
    """2022 weeks 1-9, every player: the 2025 Big Data Bowl files."""
    con.register("combine_t", combine)
    slim(con, raw)
    csv = lambda f: f"read_csv('{raw}/{f}', nullstr=['NA',''], sample_size=20000)"
    d = con.execute(f"""
        with who as (
            select nflId m, case when position in {EDGE} then 'edge' else 'tackle' end grp
            from {csv('players.csv')} where position in {EDGE + TACKLE}),
        play as (
            select p.gameId game_id, p.playId play_id, o.season, o.shotgun gun, o.y, o.B,
                   coalesce(p.playAction, false)::int fake
            from {csv('plays.csv')} p join '{odds}' o on o.game_id = p.gameId and o.play_id = p.playId
            where coalesce(p.playNullifiedByPenalty, 'N') <> 'Y'),
        job as (select gameId game_id, playId play_id, nflId m, coalesce(wasInitialPassRusher, 0) rusher
                from {csv('player_play.csv')}),
        trk as (select gameId game_id, playId play_id, nflId m, displayName nm, frameId f, frameType ft,
                       playDirection pd, x, y yy, s
                from read_parquet('{raw}/tracking_week_*.parquet')),
        snap as (select game_id, play_id, min(f) f0 from trk where ft = 'SNAP' group by all),
        ball as (select t.game_id, t.play_id, t.x bx, t.yy byy from trk t join snap n
                 on n.game_id = t.game_id and n.play_id = t.play_id and t.f = n.f0 where t.nm = 'football'),
        men as (select t.game_id, t.play_id, t.m, w.grp,
                       max(t.x) filter (t.f = n.f0) x0, max(t.yy) filter (t.f = n.f0) y0,
                       max(t.s) filter (t.f = n.f0) s0, max(t.s) filter (t.f = n.f0 + 5) s5,
                       max(t.s) filter (t.f = n.f0 + 10) s10
                from trk t join snap n using (game_id, play_id) join who w on w.m = t.m
                where t.f between n.f0 and n.f0 + 10 group by all)
        select play.season, men.game_id, men.play_id, men.m, men.grp, play.gun, play.y, play.fake, play.B,
               men.s0, men.s5, men.s10, abs(men.x0 - ball.bx) depth, men.y0 - ball.byy side,
               coalesce(job.rusher, 0) rusher, c.forty, c.wt
        from men join ball using (game_id, play_id) join play using (game_id, play_id)
        left join job using (game_id, play_id, m) left join combine_t c on c.m = men.m""").df()
    on_line = (d.depth <= MAX_DEPTH) & (d.s0 < MAX_SET_SPEED)
    rushing = (d.y == 0) | (d.rusher == 1)
    keep = on_line & ((d.grp == "tackle") | rushing)
    width = pd.cut(d.side.abs(), [-1, 3, 5, 7, 9, 60], labels=["0-3", "3-5", "5-7", "7-9", "9+"]).astype(str)
    return d.assign(al=np.where(d.side > 0, "L", "R") + width)[keep].reset_index(drop=True)[COLUMNS]
