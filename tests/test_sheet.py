"""The call sheet's chance of a pass, and pressure on the full jump, on made-up plays with known answers."""
import numpy as np
import pandas as pd

from headstart import sheet, value


def test_chance_counts_every_snap_and_not_only_passes(monkeypatch):
    odds = pd.DataFrame({"season_type": ["REG"] * 4 + ["PRE"], "down": 1, "ytg": 10, "form": ["shotgun", "empty", "shotgun", "shotgun", "shotgun"],
                         "p_form": [.8, .8, .4, .4, .0], "y": [1, 1, 0, 0, 0]})
    monkeypatch.setattr(sheet.pd, "read_parquet", lambda *_: odds)

    got = sheet.chances().loc[(1, "10+", "shotgun")]

    assert got.snaps == 4
    assert np.isclose(got.chance, .6) and np.isclose(got.passes, .5)


def test_spots_keeps_pistol_and_under_center_apart():
    plays = pd.DataFrame({"form": ["empty", "pistol", "under center"], "ytg": [3, 4, 25]})

    got = sheet.spots(plays)

    assert got["look"].tolist() == ["shotgun", "pistol", "under center"] and got.togo.tolist() == ["1 to 3", "4 to 6", "10+"]


def test_pressure_on_the_jump_finds_a_planted_effect():
    rng, n = np.random.default_rng(3), 6000
    plays = pd.DataFrame({"m": np.repeat(np.arange(30), n // 30), "game_id": np.tile(np.arange(10), n // 10), "al": "EDGE", "gun": 1.0, "B": rng.uniform(-1, 3, n)})
    plays = plays.assign(press=10 + 2 * plays.B + rng.normal(0, 3, n))

    got = value.pressure_on_the_jump(plays)

    assert abs(got["est"] - 6) < .3 and got["range90"][0] < 6.2 and got["range90"][1] > 5.8
