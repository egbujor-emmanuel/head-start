"""A page may only use games already played, must find a planted habit, and must print the same numbers in the browser as in the study."""
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from headstart import habits


def season(shift, late=None, seed=3):
    """Made-up offenses that pass `shift` more than others in one look; `late` replaces the calls from week 10 on."""
    rng, rows = np.random.default_rng(seed), []
    for k in range(24):
        lean = shift if k % 2 else -shift
        for week in range(1, 19):
            p = rng.uniform(.35, .65, 12)
            y = (rng.random(12) < p + lean).astype(int)
            if late is not None and week >= 10:
                y[:] = late
            rows.append(pd.DataFrame({"season": 2025, "season_type": "REG", "off": f"T{k:02d}", "team": f"2025T{k:02d}", "week": week, "game_id": 100 * k + week, "play_id": range(12),
                                      "down": 1, "togo": "10+", "form": "shotgun", "p": p, "y": y, "gap": y - p}))
    return pd.concat(rows, ignore_index=True)


def test_a_page_never_sees_this_week_or_later():
    a, b = (habits.from_earlier_weeks(season(.1, late=v)) for v in (0, 1))
    upto = lambda q: q[q.week <= 10].drop_duplicates(["off", "week"]).set_index(["off", "week"]).habit
    pd.testing.assert_series_equal(upto(a), upto(b))
    assert (a[a.week == 11].habit < b[b.week == 11].habit).all()


def test_a_team_wide_lean_is_caught_by_one_number_and_uses_earlier_weeks_only():
    q = habits.from_earlier_weeks(season(.12))
    lean = q.groupby("off").lean.last()
    assert (lean[lean.index.str[1:].astype(int) % 2 == 1] > 0).all() and (lean[lean.index.str[1:].astype(int) % 2 == 0] < 0).all()
    a, b = (habits.from_earlier_weeks(season(.1, late=v)) for v in (0, 1))
    upto = lambda v: v[v.week <= 10].drop_duplicates(["off", "week"]).set_index(["off", "week"]).lean
    pd.testing.assert_series_equal(upto(a), upto(b))
    assert np.allclose(q.lean, q.habit)               # one look per offense, so one number says it all


def test_the_page_beats_one_number_when_habits_differ_by_look():
    s = season(.2); other = season(-.2, seed=4).assign(form="under center", play_id=lambda v: v.play_id + 50)
    rival = habits.record(habits.from_earlier_weeks(pd.concat([s, other], ignore_index=True)))["against one number per offense"]
    assert rival["range90"][0] > 50


def test_planted_habits_last_and_chance_does_not():
    real, none = (habits.slope(q.habit, q.gap, q.team) for q in (habits.from_earlier_weeks(season(s)) for s in (.12, 0)))
    assert real["range90"][0] > .8
    assert none["range90"][0] < 0 < none["range90"][1]


@pytest.mark.skipif(not Path("data/pq/own_odds.parquet").exists(), reason="needs the contest files")
def test_the_packed_page_is_whole_and_agrees_with_the_study():
    from headstart.build_page import build
    page = build().read_text(encoding="utf-8"); r = json.loads(Path("results/habits.json").read_text())
    assert not re.search(r"\{\{[A-Z0-9_]+\}\}", page)
    assert not re.search(r"""(?:src|href)=["']?https?:|url\(\s*["']?https?:|fetch\(|XMLHttpRequest|sendBeacon""", page)
    data = json.loads(re.search(r"const DATA = (\{.*?\}), DOUBT", page).group(1))
    assert len(data) == 32
    for row in r["example"]["rows"]:
        past = [w for w in data["CAR"]["looks"][f"{row['down']}|{row['togo']}|{row['form']}"] if w[0] < r["example"]["week"]]
        n, y, p = (sum(w[i] for w in past) for i in (1, 2, 3))
        assert (n, y) == (row["snaps"], row["passes"])
        assert abs(p / n + (y - p) / (n + habits.FULL_TRUST) - row["plan"]) < .001


@pytest.mark.skipif(not Path("data/pq/player_play.parquet").exists(), reason="needs the contest files")
def test_the_opening_pair_shares_one_formation():
    import duckdb
    o = json.loads(Path("results/long_third.json").read_text())["opening pair"]
    looks = duckdb.sql(f"""select distinct play_id, offense_formation, receiver_alignment, down, yards_to_go from 'data/pq/player_play.parquet'
                           where game_id = {o['game']} and play_id in ({o['coin flip']['play']}, {o['near sure']['play']})""").df()
    assert len(looks) == 2 and len(looks.drop(columns="play_id").drop_duplicates()) == 1


def test_pistol_and_shotgun_are_never_one_look():
    s = season(.1)
    mixed = pd.concat([s.assign(form="pistol", play_id=s.play_id + 50), s], ignore_index=True)
    q = habits.from_earlier_weeks(mixed)
    assert q.groupby(["off", "week", "form"]).seen.first().max() == 17 * 12
