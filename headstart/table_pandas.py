"""The same two loaders as table.py with pandas only, so the test can run on Kaggle without a download."""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

EDGE, TACKLE = ("DE", "OLB"), ("T", "OT")
MAX_DEPTH, MAX_SET_SPEED, FIELD_MIDDLE = 2.0, 1.0, 26.65
KEY = ["game_id", "play_id", "m"]
PASS_COLUMNS = ["season", "game_id", "play_id", "m", "grp", "al", "gun", "y", "fake", "B", "s5", "s10", "forty", "wt"]
RUN_COLUMNS = ["season", "game_id", "play_id", "m", "grp", "al", "gun", "B", "sh"]
IDS = {"gameId": "game_id", "playId": "play_id", "nflId": "m"}


def group_of(position: pd.Series) -> pd.Series:
    return position.map({**dict.fromkeys(EDGE, "edge"), **dict.fromkeys(TACKLE, "tackle")})


def read_week(path: Path, men: set) -> pd.DataFrame:
    """Speed at the snap, 0.5 s and 1.0 s, and depth from the ball, for the men we need."""
    use = ["gameId", "playId", "nflId", "frameId", "x", "s", "event"]
    t = pd.read_csv(path, usecols=use).rename(columns=IDS)
    f0 = t[t.event.isin(["ball_snap", "autoevent_ballsnap"])].groupby(KEY[:2]).frameId.min().rename("f0")
    t = t.join(f0, on=KEY[:2], how="inner")
    t["k"] = t.frameId - t.f0
    ball = t[t.m.isna() & (t.k == 0)].groupby(KEY[:2]).x.max().rename("bx")
    t = t[t.m.isin(men) & t.k.isin([0, 5, 10])]
    s = t.pivot_table(index=KEY, columns="k", values="s", aggfunc="max").reindex(columns=[0, 5, 10])
    s.columns = ["s0", "s5", "s10"]
    x0 = t[t.k == 0].groupby(KEY).x.max().rename("x0")
    return s.join(x0).reset_index().join(ball, on=KEY[:2], how="inner")


def passes_2021(raw: str, combine: pd.DataFrame, odds: pd.DataFrame) -> pd.DataFrame:
    raw = Path(raw)
    who = pd.read_csv(raw / "players.csv", usecols=["nflId", "officialPosition"])
    who = who.assign(grp=group_of(who.officialPosition)).dropna(subset=["grp"])[["nflId", "grp"]]
    job = pd.read_csv(raw / "pffScoutingData.csv", usecols=["gameId", "playId", "nflId", "pff_role", "pff_positionLinedUp"]).merge(who, on="nflId")
    job = job[((job.grp == "edge") & (job.pff_role == "Pass Rush")) | ((job.grp == "tackle") & (job.pff_role == "Pass Block"))]
    job = job.rename(columns={**IDS, "pff_positionLinedUp": "al"}).drop(columns="pff_role")
    play = pd.read_csv(raw / "plays.csv", usecols=["gameId", "playId", "playDescription", "pff_playAction"]).rename(columns=IDS)
    play = play[~play.playDescription.str.contains("no play", case=False, na=False)]
    play = play.assign(fake=play.pff_playAction.fillna(0).astype(int)).merge(odds.rename(columns={"shotgun": "gun"}), on=KEY[:2])
    weeks = [read_week(p, set(who.nflId)) for p in sorted(raw.glob("week*.csv"))]
    d = pd.concat(weeks, ignore_index=True).astype({"m": "int64"}).merge(job, on=KEY).merge(play, on=KEY[:2]).merge(combine, on="m", how="left")
    d = d[((d.x0 - d.bx).abs() <= MAX_DEPTH) & (d.s0 < MAX_SET_SPEED)]
    return d.reset_index(drop=True)[PASS_COLUMNS]


def runs_2017_2019(raw: str, odds: pd.DataFrame) -> pd.DataFrame:
    use = ["GameId", "PlayId", "NflId", "Position", "S", "Y", "TimeSnap", "TimeHandoff"]
    t = pd.read_csv(Path(raw) / "train.csv", usecols=use, low_memory=False)
    t = t.assign(grp=group_of(t.Position), game_id=t.GameId.astype("int64"), m=t.NflId.astype("int64")).dropna(subset=["grp", "S"])
    t["play_id"] = t.PlayId.astype("int64") - t.game_id * 10000
    snap, hand = (pd.to_datetime(t[c], utc=True, errors="coerce").dt.floor("s") for c in ("TimeSnap", "TimeHandoff"))
    t["held"] = (hand - snap).dt.total_seconds()
    d = t.dropna(subset=["held"]).merge(odds[odds.y == 0].rename(columns={"shotgun": "gun"}), on=KEY[:2])
    spot = pd.cut((d.Y - FIELD_MIDDLE).abs(), [-1, 2, 4, 6, 8, 10, 40]).astype(str)
    return d.assign(al=spot + "_" + d.held.clip(0, 4).astype(int).astype(str), sh=d.S)[RUN_COLUMNS]
