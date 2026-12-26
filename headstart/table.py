"""One row per man and play, in the same shape for both datasets."""
from __future__ import annotations

import duckdb
import pandas as pd

ODDS = "data/pq/odds_v2.parquet"
ODDS_UNSEEN = "data/pq/odds_unseen.parquet"
EDGE, TACKLE, TACKLE_2017 = ("DE", "OLB"), ("T",), ("T", "OT")
FIELD_MIDDLE = 26.65
MAX_DEPTH = 2.0      # yards off the ball for an edge man to count as on the line
MAX_SET_SPEED = 1.0  # yd/s just before the snap; faster means he was already moving
COLUMNS = ["season", "game_id", "play_id", "m", "grp", "al", "gun", "y", "fake", "B", "s5", "s10", "forty", "wt"]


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


def csv(raw: str, name: str) -> str:
    return f"read_csv('{raw}/{name}', nullstr=['NA',''], sample_size=20000, ignore_errors=false)"


def passes_2021(con: duckdb.DuckDBPyConnection, raw: str, combine: pd.DataFrame, odds: str = ODDS_UNSEEN) -> pd.DataFrame:
    """2021 weeks 1-8, every player on passing plays: the 2023 Big Data Bowl files."""
    con.register("combine_t", combine)
    d = con.execute(f"""
        with who as (
            select nflId m, case when officialPosition in {EDGE} then 'edge' else 'tackle' end grp
            from {csv(raw, 'players.csv')} where officialPosition in {EDGE + TACKLE + ('OT',)}),
        job as (select s.gameId game_id, s.playId play_id, s.nflId m, w.grp, s.pff_positionLinedUp al
                from {csv(raw, 'pffScoutingData.csv')} s join who w on w.m = s.nflId
                where (w.grp = 'edge' and s.pff_role = 'Pass Rush') or (w.grp = 'tackle' and s.pff_role = 'Pass Block')),
        play as (
            select p.gameId game_id, p.playId play_id, o.season, o.shotgun gun, o.y, o.B, coalesce(p.pff_playAction, 0)::int fake
            from {csv(raw, 'plays.csv')} p join '{odds}' o on o.game_id = p.gameId and o.play_id = p.playId
            where p.playDescription not ilike '%no play%'),
        trk as (select gameId game_id, playId play_id, nflId m, frameId f, x, s, event, playDirection
                from {csv(raw, 'week*.csv')}),
        snap as (select game_id, play_id, min(f) f0 from trk where event in ('ball_snap', 'autoevent_ballsnap') group by all),
        ball as (select t.game_id, t.play_id, max(t.x) bx from trk t join snap n using (game_id, play_id)
                 where t.m is null and t.f = n.f0 group by all),
        men as (select t.game_id, t.play_id, t.m, max(t.x) filter (t.f = n.f0) x0, max(t.s) filter (t.f = n.f0) s0,
                       max(t.s) filter (t.f = n.f0 + 5) s5, max(t.s) filter (t.f = n.f0 + 10) s10
                from trk t join snap n using (game_id, play_id)
                where t.m is not null and t.f between n.f0 and n.f0 + 10 group by all)
        select play.season, game_id, play_id, m, job.grp, job.al, play.gun, play.y, play.fake, play.B, men.s0,
               men.s5, men.s10, abs(men.x0 - ball.bx) depth, c.forty, c.wt
        from men join job using (game_id, play_id, m) join ball using (game_id, play_id)
        join play using (game_id, play_id) left join combine_t c using (m)""").df()
    return d[(d.depth <= MAX_DEPTH) & (d.s0 < MAX_SET_SPEED)].reset_index(drop=True)[COLUMNS]


def handoffs(d: pd.DataFrame) -> pd.DataFrame:
    """Shared last step for runs measured at the handoff: spot across the field plus seconds held."""
    spot = pd.cut((d.yy - FIELD_MIDDLE).abs(), [-1, 2, 4, 6, 8, 10, 40]).astype(str)
    return d.assign(al=spot + "_" + d.held.clip(0, 4).astype(int).astype(str))[["season", "game_id", "play_id", "m", "grp", "al", "gun", "B", "sh"]]


def runs_2017_2019(con: duckdb.DuckDBPyConnection, raw: str, odds: str = ODDS_UNSEEN) -> pd.DataFrame:
    """2017-2019 runs, every player, one reading at the handoff: the 2020 Big Data Bowl file."""
    d = con.execute(f"""
        select o.season, o.game_id, o.play_id, t.NflId m,
               case when t.Position in {EDGE} then 'edge' else 'tackle' end grp, o.shotgun gun, o.B, t.S sh, t.Y yy,
               date_diff('second', t.TimeSnap::timestamptz, t.TimeHandoff::timestamptz) held
        from {csv(raw, 'train.csv')} t join '{odds}' o
          on o.game_id = t.GameId and o.play_id = (t.PlayId::bigint - t.GameId::bigint * 10000)
        where t.Position in {EDGE + TACKLE_2017} and o.y = 0 and t.S is not null""").df()
    return handoffs(d.dropna(subset=["held"]))


def runs_explored(con: duckdb.DuckDBPyConnection) -> pd.DataFrame:
    """Our own 2023-2025 runs, read the same way, to write down what 2017-2019 should show."""
    seasons = (2023, 2024, 2025)
    trk = " union all ".join(f"select game_id, play_id, nfl_id m, time, event, s, y from 'data/pq/game_tracking_{y}.parquet'" for y in seasons)
    d = con.execute(f"""
        with trk as ({trk}),
        k as (select game_id, play_id, min(time) filter (event = 'ball_snap') t0, min(time) filter (event = 'handoff') th
              from trk group by all)
        select o.season, t.game_id, t.play_id, t.m, case when p.nfl_position in {EDGE} then 'edge' else 'tackle' end grp,
               o.shotgun gun, o.B, t.s sh, t.y yy, date_diff('second', k.t0, k.th) held
        from trk t join k using (game_id, play_id) join 'data/pq/players.parquet' p on p.nfl_id = t.m
        join '{ODDS}' o using (game_id, play_id)
        where t.time = k.th and o.y = 0 and p.nfl_position in {EDGE + TACKLE_2017} and t.s is not null""").df()
    return handoffs(d.dropna(subset=["held"]).drop_duplicates(["game_id", "play_id", "m"]))
