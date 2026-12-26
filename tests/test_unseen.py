"""Planted answers for the preseason and playoff test."""
import numpy as np
import pandas as pd
import pytest

from headstart import own_games, test_price
from headstart.test_unseen import holm, locked, verdict


def made_up(edge_pass, edge_run, tackle_pass, tackle_run, seed=4, n=9000):
    rng = np.random.default_rng(seed); grp = rng.choice(["edge", "tackle"], n); y = rng.integers(0, 2, n); B = rng.uniform(-1, 3.2, n)
    true = np.select([(grp == "edge") & (y == 1), grp == "edge", y == 1], [edge_pass, edge_run, tackle_pass], tackle_run)
    m = rng.integers(0, 30, n) + 100 * (grp == "tackle"); s = 3 + .01 * m + true * B + rng.normal(0, .4, n)
    return pd.DataFrame({"season": 2024, "game_id": rng.integers(0, 8, n), "play_id": np.arange(n), "m": m, "grp": grp, "al": rng.choice(["a", "b"], n),
                         "gun": rng.integers(0, 2, n), "y": y, "fake": 0, "B": B, "s5": s, "s10": s})


def test_planted_effects_are_found_and_hold_up():
    out = locked(made_up(.12, .08, .05, .0))
    for name, want in (("edge pass", .12), ("edge run", .08), ("tackle pass", .05), ("tackle run", 0), ("edge minus tackle, both", .075)):
        assert out[name]["est"] == pytest.approx(want, abs=.025)
    assert out["verdict"] == "holds up"


def test_same_effect_in_tackles_is_only_partly():
    out = locked(made_up(.10, .10, .13, .13))
    assert out["passed"]["H1"] and not out["passed"]["H3"] and out["verdict"] == "partly"


def test_nothing_planted_falls():
    assert locked(made_up(0, 0, 0, 0))["verdict"] == "falls"


def test_holm_stops_at_the_first_failure():
    assert holm({"a": .001, "b": .03, "c": .04}) == {"a": True, "b": False, "c": False}
    assert verdict({"H1": True, "H2": False, "H3": True}) == "falls"


def test_shared_slope_matches_the_first_locked_code():
    d = made_up(.12, .08, .05, .0); q = d[(d.grp == "edge") & (d.y == 1)]
    assert locked(d)["edge pass"]["est"] == pytest.approx(test_price.slope(q, "s10", np.random.default_rng(0))[0], abs=1e-4)


def test_other_games_never_train_the_odds(monkeypatch):
    rng = np.random.default_rng(1); n = 400; seen = []
    d = pd.DataFrame(rng.normal(size=(n, len(own_games.FEATURES))), columns=own_games.FEATURES).assign(
        game_id=np.arange(n) // 10, y=rng.integers(0, 2, n), season_type=["REG"] * 300 + ["PRE"] * 100, form=rng.choice(["shotgun", "pistol"], n), receivers=rng.choice(["2x2", "3x1"], n))
    d["down"] = d.game_id
    class Spy:
        def fit(self, x, y): seen.append(set(x[:, 0].astype(int))); return self
        def predict_proba(self, x): seen.append(set(x[:, 0].astype(int))); return np.full((len(x), 2), .5)
    monkeypatch.setattr(own_games, "model", Spy)
    own_games.odds(d)
    assert len(seen) == 30       # three recipes, each trained and used five times
    for trained, scored in zip(seen[::2], seen[1::2]):
        assert not trained & scored and max(trained) < 30
