"""A made-up league where the price is known."""
import numpy as np
import pandas as pd
import pytest

from headstart import price, test_price

CLUE, BLOCK, LINK = .10, .04, .80     # yd/s per doubling (edge, tackle); game speed per yd/s of sensor speed


@pytest.fixture(scope="module")
def league():
    rng = np.random.default_rng(8); n = 24000; grp = rng.choice(["edge", "tackle"], n); m = rng.integers(0, 40, n) + 100 * (grp == "tackle")
    top = dict(zip(range(40), rng.normal(9.5, .4, 40))); B = rng.uniform(-1, 3.2, n); f = np.array([top.get(i, 9.5) for i in m])
    s = LINK * f + np.where(grp == "edge", CLUE, BLOCK) * B + rng.normal(0, .4, n)
    wt = np.random.default_rng(9).normal(260, 12, 200)
    return pd.DataFrame({"season": rng.integers(2023, 2026, n), "season_type": "REG", "game_id": rng.integers(0, 10, n), "m": m, "grp": grp, "al": "EDGE", "gun": rng.integers(0, 2, n),
                         "y": 1, "fake": 0, "B": B, "s10": s, "wt": wt[m], "sensor top speed": f, "stopwatch 40 time": 14.5 - f})


def test_price_is_found(league):
    r = price.Pricer(league, draws=300).price(**price.HEADLINE)
    want = test_price.CLUE * (CLUE - BLOCK) / LINK
    assert r["price"] == pytest.approx(want, rel=.2) and r["lo"] < want < r["hi"]
    assert r["gaps"] == pytest.approx(r["price"] / r["sd"])


def test_raw_price_and_stopwatch_agree_with_the_plant(league):
    p = price.Pricer(league, draws=300)
    raw = p.price(**{**price.HEADLINE, "blockers": "raw"}); watch = p.price(**{**price.HEADLINE, "measure": "stopwatch 40 time"})
    assert raw["price"] == pytest.approx(3 * CLUE / LINK, rel=.15)
    assert watch["gaps"] == pytest.approx(p.price(**price.HEADLINE)["gaps"], rel=.05)


def test_a_measure_without_a_link_is_flagged(league):
    d = league.assign(**{"sensor top speed": np.random.default_rng(1).normal(9.5, .4, 200)[league.m]})
    assert price.Pricer(d, draws=300).price(**price.HEADLINE)["link_sure"] < .999
