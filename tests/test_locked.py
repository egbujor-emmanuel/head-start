"""Plant a known answer in made-up files shaped like the 2022 data; the locked code must find it."""
import duckdb
import numpy as np
import pandas as pd
import pytest

from headstart import table, test_price

EDGE_PASS, EDGE_RUN, TACKLE_ANY = 0.12, 0.05, 0.02   # yd/s per doubling
FORTY = -4.0                                          # yd/s of game speed per second of 40


def make(folder, rng, games=36, plays=60):
    men = [(100 + i, "DE" if i % 2 else "OLB") for i in range(24)] + [(200 + i, "T") for i in range(12)] + [(300, "QB")]
    forty = {m: rng.normal(4.7, 0.12) for m, p in men if p != "T"}
    P, J, T, O = [], [], [], []
    for g in range(games):
        edges, tackles = rng.choice(24, 2, False) + 100, rng.choice(12, 2, False) + 200
        for k in range(plays):
            B = rng.uniform(-1, 3.2); y = int(rng.random() < 2**B / (1 + 2**B)); pa = bool(y and rng.random() < .2); gun = int(rng.random() < .6)
            P.append((g, k, pa, "N")); O.append((g, k, 2022, gun, y, B))
            left = rng.random() < .5; x0 = 50.0; sgn = -1 if left else 1
            for m, w in [(edges[0], 6), (edges[1], -6), (tackles[0], 4), (tackles[1], -4), (None, 0)]:
                if m is None:
                    path = [0] * 16
                elif m < 200:
                    base = 3 + FORTY * (forty[m] - 4.7); slope = EDGE_PASS if y else EDGE_RUN
                    path = [0] * 5 + [(base + slope * B + rng.normal(0, .15)) * min(1, (t - 4) / 5) if t - 5 != 5 else base + slope * B + rng.normal(0, .15) for t in range(5, 16)]
                    path[5] = 0
                else:
                    v = 2 + TACKLE_ANY * B + rng.normal(0, .15); path = [0] * 6 + [v] * 10
                J.append((g, k, m, 1 if m and m < 200 and y else 0))
                for f in range(16):
                    T.append((g, k, m, "football" if m is None else f"man {m}", f + 1, "BEFORE_SNAP" if f < 5 else "SNAP" if f == 5 else "AFTER_SNAP", "left" if left else "right", x0 + (0 if m is None else sgn * (1 if m < 200 else -1)), 26 + w, path[f]))
    pd.DataFrame(men, columns=["nflId", "position"]).to_csv(folder / "players.csv", index=False)
    pd.DataFrame(P, columns=["gameId", "playId", "playAction", "playNullifiedByPenalty"]).to_csv(folder / "plays.csv", index=False)
    pd.DataFrame(J, columns=["gameId", "playId", "nflId", "wasInitialPassRusher"]).dropna().astype(int).to_csv(folder / "player_play.csv", index=False)
    pd.DataFrame(T, columns=["gameId", "playId", "nflId", "displayName", "frameId", "frameType", "playDirection", "x", "y", "s"]).astype({"nflId": "Int64"}).to_csv(folder / "tracking_week_1.csv", index=False)
    pd.DataFrame(O, columns=["game_id", "play_id", "season", "shotgun", "y", "B"]).to_parquet(folder / "odds.parquet")
    return pd.DataFrame({"m": list(forty), "forty": list(forty.values()), "wt": rng.normal(260, 12, len(forty))})


@pytest.fixture(scope="module")
def result(tmp_path_factory):
    folder = tmp_path_factory.mktemp("fake"); combine = make(folder, np.random.default_rng(1))
    d = table.unseen(duckdb.connect(), folder.as_posix(), combine, (folder / "odds.parquet").as_posix())
    return d, test_price.run(d)


def test_table_has_one_row_per_man_and_play(result):
    d, _ = result
    assert list(d.columns) == table.COLUMNS and not d.duplicated(["game_id", "play_id", "m"]).any()
    assert set(d.al) <= {a + b for a in "LR" for b in ("0-3", "3-5", "5-7", "7-9", "9+")}


def test_finds_the_planted_clue_on_real_passes(result):
    h = result[1]["H1 real passes, speed at 1.0 s"]
    assert h["range90"][0] - .01 <= EDGE_PASS <= h["range90"][1] + .01 and h["p"] < .001


def test_finds_the_planted_blocker_drift(result):
    assert result[1]["tackles, runs 0.5 s"]["est"] == pytest.approx(TACKLE_ANY, abs=.012)


def test_price_is_the_planted_ratio(result):
    want = .1 * 3 * (EDGE_PASS - TACKLE_ANY) / (-FORTY / 10)
    assert result[1]["H4 price in 40 s, minus tackles"]["est"] == pytest.approx(want, rel=.3)


def test_no_clue_means_no_finding():
    rng = np.random.default_rng(3); n = 6000
    d = pd.DataFrame({"m": rng.integers(0, 30, n), "game_id": rng.integers(0, 20, n), "al": rng.choice(["a", "b"], n), "gun": rng.integers(0, 2, n), "B": rng.uniform(-1, 3, n), "s5": rng.normal(2, .5, n)})
    e, dr = test_price.slope(d, "s5", rng)
    assert abs(e) < 3 * dr.std()
