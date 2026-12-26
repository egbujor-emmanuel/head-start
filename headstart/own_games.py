"""Every game in the contest files, read with one recipe and contest fields only.

The regular season is where the findings came from. Preseason and playoff games were never used, so they are the unseen test.
"""
from __future__ import annotations

import duckdb
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import roc_auc_score

SEASONS = (2023, 2024, 2025)
EDGE, TACKLE = ("DE", "OLB"), ("T",)
MAX_SET_SPEED = 1.0
NOT_A_PLAY = r"kneel|spiked|punts|kicks|field goal|extra point|two-point|no play"
FEATURES = ["down", "ytg", "yl", "sd", "gsr", "hsr", "qtr", "wp", "home", "nh", "gun"]
FORMS = {"SHOTGUN": "shotgun", "PISTOL": "pistol", "EMPTY": "empty", "WILDCAT": "wildcat"}     # every other formation is under center
TABLE = ["season", "season_type", "game_id", "play_id", "m", "grp", "al", "gun", "y", "fake", "B", "s5", "s10", "forty", "wt"]


def plays(con: duckdb.DuckDBPyConnection) -> pd.DataFrame:
    d = con.execute("""
        select distinct on (game_id, play_id) g.season, g.season_type, p.game_id, p.play_id, p.play_description txt, p.down, p.yards_to_go ytg,
               case when p.yardline_side = p.possession_team then 100 - p.yardline_number else p.yardline_number end yl,
               p.quarter qtr, date_part('hour', p.game_clock) * 60 + date_part('minute', p.game_clock) secs,
               (g.home_team_abbr = p.possession_team)::int home, p.pre_snap_home_score hs, p.pre_snap_visitor_score vs,
               p.pre_snap_home_team_win_probability hwp, (p.pass_result is not null)::int y, p.offense_formation, p.receiver_alignment receivers
        from 'data/pq/player_play.parquet' p join 'data/pq/games.parquet' g using (game_id)
        where p.down between 1 and 4 order by game_id, play_id""").df()
    d = d[~d.txt.str.contains(NOT_A_PLAY, case=False, na=True)]
    sign = np.where(d.home == 1, 1, -1)
    return d.assign(sd=(d.hs - d.vs) * sign, wp=np.where(d.home == 1, d.hwp, 1 - d.hwp),
                    gsr=(4 - d.qtr).clip(lower=0) * 900 + d.secs, hsr=np.where(d.qtr.isin([1, 3]), 900, 0) + d.secs,
                    gun=d.txt.str.contains("Shotgun").astype(int), nh=d.txt.str.contains("No Huddle").astype(int),
                    form=d.offense_formation.map(FORMS).fillna("under center"), receivers=d.receivers.fillna("none")).drop(columns="offense_formation").reset_index(drop=True)


def model() -> HistGradientBoostingClassifier:
    return HistGradientBoostingClassifier(max_iter=140, learning_rate=0.08, max_leaf_nodes=24,
                                          min_samples_leaf=60, l2_regularization=1.0, random_state=0)


def with_odds(plays: pd.DataFrame, p: np.ndarray) -> pd.DataFrame:
    """B is the log2 odds of a pass: one unit is one doubling. Kept between -1 and 3.2, where men have plenty of snaps."""
    p = p.clip(0.005, 0.995)
    return plays.assign(p=p, B=np.log2(p / (1 - p)).clip(-1, 3.2))


def chance(d: pd.DataFrame, looks: tuple[str, ...] = (), folds: int = 4) -> np.ndarray:
    """Regular-season games get a cross-fitted chance of a pass; the other games get it from a model that saw only the regular season.
    `looks` adds what the plain recipe leaves out: the exact formation and how the receivers line up."""
    x = np.hstack([d[FEATURES].to_numpy(float), *(pd.get_dummies(d[c], dtype=float).to_numpy() for c in looks)])
    y, reg = d.y.to_numpy(), (d.season_type == "REG").to_numpy()
    fold, p = pd.factorize(d.game_id)[0] % folds, np.zeros(len(d))
    for i in range(folds):
        use = reg & (fold == i)
        p[use] = model().fit(x[reg & (fold != i)], y[reg & (fold != i)]).predict_proba(x[use])[:, 1]
    p[~reg] = model().fit(x[reg], y[reg]).predict_proba(x[~reg])[:, 1]
    return p


def odds(d: pd.DataFrame) -> pd.DataFrame:
    """p and B are the locked recipe, which only knows shotgun or not. p_form also knows the exact formation, p_seen the receivers too."""
    return with_odds(d, chance(d)).assign(p_form=chance(d, ("form",)).clip(0.005, 0.995), p_seen=chance(d, ("form", "receivers")).clip(0.005, 0.995))


def men(con: duckdb.DuckDBPyConnection, play_odds: pd.DataFrame, season_types: tuple[str, ...]) -> pd.DataFrame:
    """One row per edge man or tackle and play, with his speed 0.5 s and 1.0 s after the snap."""
    keep = play_odds[play_odds.season_type.isin(season_types)][["season", "season_type", "game_id", "play_id", "gun", "y", "B"]]
    con.register("keep_t", keep)
    parts = []
    for year in SEASONS:
        parts.append(con.execute(f"""
            with trk as (select t.game_id, t.play_id, t.nfl_id m, t.time, t.s, t.event
                         from 'data/pq/game_tracking_{year}.parquet' t join keep_t using (game_id, play_id)),
            ev as (select game_id, play_id, min(time) filter (event = 'ball_snap') t0,
                          max((event = 'play_action')::int) fake from trk group by all),
            sp as (select m, game_id, play_id, max(s) filter (k = 0) s0, max(s) filter (k = 5) s5, max(s) filter (k = 10) s10
                   from (select trk.*, round(date_diff('millisecond', ev.t0, trk.time) / 100.0)::int k
                         from trk join ev using (game_id, play_id) where ev.t0 is not null) where k in (0, 5, 10) group by all)
            select k.season, k.season_type, sp.game_id, sp.play_id, sp.m, case when a.nfl_position in {EDGE} then 'edge' else 'tackle' end grp,
                   p.lined_up_position al, k.gun, k.y, coalesce(ev.fake, 0) fake, k.B, sp.s0, sp.s5, sp.s10, r.forty, r.combine_weight wt,
                   p.coverage_assignment cover
            from sp join ev using (game_id, play_id) join keep_t k using (game_id, play_id)
            join 'data/pq/players.parquet' a on a.nfl_id = sp.m join 'data/pq/player_play.parquet' p
              on p.game_id = sp.game_id and p.play_id = sp.play_id and p.nfl_id = sp.m
            left join 'data/pq/combine_results.parquet' r on r.nfl_id = sp.m
            where a.nfl_position in {EDGE + TACKLE} and coalesce(p.play_nullified_by_penalty, 'N') <> 'Y'""").df())
    d = pd.concat(parts, ignore_index=True)
    rushing = (d.grp == "tackle") | (d.y == 0) | d.cover.fillna("NO_ASSIGNMENT").eq("NO_ASSIGNMENT")
    return d[rushing & (d.s0.fillna(0) < MAX_SET_SPEED)].reset_index(drop=True)[TABLE]


def main() -> None:
    d = odds(plays(duckdb.connect()))
    for kind, g in d.groupby("season_type"):
        print(f"{kind}: {len(g):,} plays, {g.y.mean():.0%} passes, AUC {roc_auc_score(g.y, g.p):.3f}, with the exact formation {roc_auc_score(g.y, g.p_form):.3f}, and receivers {roc_auc_score(g.y, g.p_seen):.3f}")
    d.drop(columns="txt").to_parquet("data/pq/own_odds.parquet")


if __name__ == "__main__":
    main()
