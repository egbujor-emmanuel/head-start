"""Pass odds from what everyone can see before the snap. Same recipe for every season.

2023-2025 plays get cross-fitted odds (a game never helps predict itself).
2022 plays get odds from a model that has only seen 2023-2025.
"""
from __future__ import annotations

import duckdb
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import log_loss, roc_auc_score

NFLVERSE = "data/ext/nflverse"
OUT = "data/pq/odds_v2.parquet"
SEASONS = (2022, 2023, 2024, 2025)
UNSEEN = 2022
FEATURES = ["down", "ydstogo", "yl", "sd", "hsr", "gsr", "tor", "wp", "qtr", "home", "nh", "shotgun"]


def load_plays() -> pd.DataFrame:
    files = ",".join(f"'{NFLVERSE}/play_by_play_{y}.parquet'" for y in SEASONS)
    return duckdb.sql(f"""
        select old_game_id::bigint game_id, play_id::bigint play_id, season, week, down, ydstogo,
               yardline_100 yl, score_differential sd, half_seconds_remaining hsr,
               game_seconds_remaining gsr, posteam_timeouts_remaining tor, wp, qtr,
               (home_team = posteam)::int home, no_huddle nh, shotgun, xpass,
               (qb_dropback = 1)::int y
        from read_parquet([{files}], union_by_name = true)
        where season_type = 'REG' and (pass = 1 or rush = 1) and xpass is not null
          and coalesce(qb_kneel, 0) = 0 and coalesce(qb_spike, 0) = 0 and down is not null
        order by season, week, game_id, play_id""").df()


def model() -> HistGradientBoostingClassifier:
    return HistGradientBoostingClassifier(max_iter=140, learning_rate=0.08, max_leaf_nodes=24,
                                          min_samples_leaf=60, l2_regularization=1.0, random_state=0)


def add_odds(plays: pd.DataFrame, folds: int = 4) -> pd.DataFrame:
    x, y = plays[FEATURES].to_numpy(float), plays.y.to_numpy()
    seen = (plays.season != UNSEEN).to_numpy()
    fold = pd.factorize(plays.game_id)[0] % folds
    p = np.zeros(len(plays))
    for i in range(folds):
        fit, use = seen & (fold != i), seen & (fold == i)
        p[use] = model().fit(x[fit], y[fit]).predict_proba(x[use])[:, 1]
    p[~seen] = model().fit(x[seen], y[seen]).predict_proba(x[~seen])[:, 1]
    p = p.clip(0.005, 0.995)
    return plays.assign(p=p, B=np.log2(p / (1 - p)).clip(-1, 3.2))


if __name__ == "__main__":
    out = add_odds(load_plays())
    for season, g in out.groupby("season"):
        print(season, "plays", len(g), "AUC", round(roc_auc_score(g.y, g.p), 3),
              "log loss", round(log_loss(g.y, g.p), 3), "nflverse xpass AUC", round(roc_auc_score(g.y, g.xpass), 3))
    out.to_parquet(OUT)
