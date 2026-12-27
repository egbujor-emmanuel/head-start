"""The opponent page for the website, rebuilt from public records only, so nothing from the contest files goes online.

Plays come from nflverse play-by-play. Where the quarterback stood comes from FTN charting, which nflverse shares under CC BY-SA 4.0.
The recipe is the one in habits.py: the chance of a pass for anyone in that spot, then this offense's own habit from earlier weeks.
"""
from __future__ import annotations

import json
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

from headstart import habits, sheet
from headstart.own_games import SEASONS, model

FOLDER = "data/ext/nflverse"
SEASON = 2025
OUT = Path("site/src/data/opponents.json")
FEATURES = ["down", "ytg", "yl", "sd", "gsr", "hsr", "qtr", "wp", "home", "nh", "gun"]
SHORT = {"LA": "LAR"}     # nflverse writes the Rams as LA


def plays() -> pd.DataFrame:
    files = lambda name: "[" + ",".join(f"'{FOLDER}/{name}_{y}.parquet'" for y in SEASONS) + "]"
    d = duckdb.sql(f"""
        select b.game_id, b.play_id::int play_id, b.season, b.season_type, b.week, b.posteam as off, b.home_team, b.away_team,
               b.down::int down, b.ydstogo::int ytg, b.yardline_100 yl, b.score_differential sd, b.game_seconds_remaining gsr,
               b.half_seconds_remaining hsr, b.qtr, b.wp, (b.home_team = b.posteam)::int home, b.no_huddle nh, b.shotgun gun, (b.qb_dropback = 1)::int y,
               case when f.qb_location = 'U' then 'under center' when f.qb_location = 'P' then 'pistol'
                    when f.qb_location = 'S' and f.n_offense_backfield = 0 then 'empty' when f.qb_location = 'S' then 'shotgun' end form
        from read_parquet({files('play_by_play')}, union_by_name = true) b
        join read_parquet({files('ftn_charting')}, union_by_name = true) f on f.nflverse_game_id = b.game_id and f.nflverse_play_id = b.play_id
        where (b."pass" = 1 or b.rush = 1) and b.down between 1 and 4 and coalesce(b.qb_kneel, 0) = 0 and coalesce(b.qb_spike, 0) = 0
          and b.play_type is distinct from 'no_play' and b.wp is not null and b.two_point_attempt is distinct from 1
        order by b.season, b.week, b.game_id, b.play_id""").df().dropna(subset=["form", "off"])
    return d.replace({"off": SHORT, "home_team": SHORT, "away_team": SHORT}).reset_index(drop=True)


def with_chance(d: pd.DataFrame, folds: int = 4) -> pd.DataFrame:
    """No game helps to estimate its own chance of a pass."""
    x, y = np.hstack([d[FEATURES].to_numpy(float), pd.get_dummies(d.form, dtype=float).to_numpy()]), d.y.to_numpy()
    fold, p = pd.factorize(d.game_id)[0] % folds, np.zeros(len(d))
    for i in range(folds):
        p[fold == i] = model().fit(x[fold != i], y[fold != i]).predict_proba(x[fold == i])[:, 1]
    d = d.assign(p=p.clip(.005, .995), season_type=np.where(d.season_type == "REG", "REG", "POST"))
    return d.assign(gap=d.y - d.p, togo=pd.cut(d.ytg, sheet.CUTS, labels=sheet.NAMES).astype(str), team=d.season.astype(str) + d.off)


def packed(d: pd.DataFrame) -> dict:
    """For each offense: its games from week 5 on, and for each look the weekly [week, snaps, passes, passes expected]."""
    a = d[(d.season == SEASON) & (d.season_type == "REG")]
    games = a[["week", "home_team", "away_team"]].drop_duplicates()
    w = a.groupby(["off", *habits.LOOK, "week"]).agg(n=("y", "size"), y=("y", "sum"), p=("p", "sum")).reset_index()
    out = {}
    for off, g in w.groupby("off"):
        mine = games[(games.week >= habits.FIRST_WEEK) & ((games.home_team == off) | (games.away_team == off))].sort_values("week")
        weeks = [[int(r.week), r.away_team if r.home_team == off else r.home_team, int(r.away_team == off)] for r in mine.itertuples()]
        looks = {f"{int(k[0])}|{k[1]}|{k[2]}": [[int(r.week), int(r.n), int(r.y), round(float(r.p), 3)] for r in v.itertuples()] for k, v in g.groupby(habits.LOOK)}
        out[off] = {"weeks": weeks, "looks": looks}
    return out


def main() -> None:
    d = with_chance(plays())
    reg = d[d.season_type == "REG"]
    q = habits.from_earlier_weeks(reg)
    lasts, r = habits.slope(q.habit, q.gap, q.team), habits.record(q)
    every = r["the same on every look seen 15 times"]
    out = {"season": SEASON, "doubt": habits.FULL_TRUST, "clear": habits.CLEAR, "least": habits.LEAST,
           "proof": {"snaps": len(reg), "auc": round(float(roc_auc_score(reg.y, reg.p)), 2), "lasts": lasts["est"], "lasts_range": lasts["range90"],
                     "weeks": r["pages with a clear habit used that week"], "closer": r["%"], "closer_range": r["range90, offenses resampled"], "noise": r["if habits were only noise, %"],
                     "miss": r["average miss, passes"], "closer_than_sheet": every["%"]},
           "teams": packed(d)}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, separators=(",", ":")), encoding="utf-8")
    print(json.dumps(out["proof"], indent=1)); print(json.dumps(habits.two_examples(d, SEASON, 18), indent=1, default=str)); print(len(out["teams"]), "teams", OUT.stat().st_size // 1024, "KB")


if __name__ == "__main__":
    main()
