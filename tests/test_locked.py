"""Plant known answers in made-up files shaped like the real ones; the locked code must find them."""
import duckdb
import numpy as np
import pandas as pd
import pytest

from headstart import table, test_price

EDGE_PASS, EDGE_RUN, TACKLE = 0.12, 0.08, 0.05   # yd/s per doubling
FORTY = -4.0                                      # yd/s of game speed per second of 40
EDGES, TACKLES = np.arange(100, 124), np.arange(200, 212)


def odds(folder, rows, season):
    pd.DataFrame(rows, columns=["game_id", "play_id", "shotgun", "y", "B"]).assign(season=season).to_parquet(folder / "odds.parquet")
    return (folder / "odds.parquet").as_posix()


def passing_files(folder, rng, games=40, plays=45):
    forty = {m: rng.normal(4.7, 0.12) for m in EDGES}
    P, J, T, O = [], [], [], []
    for g in range(2021090900, 2021090900 + games):
        men = [*rng.choice(EDGES, 2, False), *rng.choice(TACKLES, 2, False)]
        for k in range(1, plays + 1):
            B, fake, left = rng.uniform(-1, 3.2), int(rng.random() < .2), rng.random() < .5
            P.append((g, k, "text", fake)); O.append((g, k, int(rng.random() < .6), 1, B))
            for i, m in enumerate([*men, None]):
                edge = i < 2
                base = 3 + FORTY * (forty[m] - 4.7) + EDGE_PASS * B if edge else 2 + TACKLE * B
                if m is not None:
                    J.append((g, k, m, "Pass Rush" if edge else "Pass Block", ["LEO", "REO", "LT", "RT"][i]))
                x0 = 50 + (0 if m is None else (1 if edge else -1) * (-1 if left else 1))
                for f in range(1, 17):
                    since = f - 6
                    s = 0.0 if m is None or since <= 0 else (base + rng.normal(0, .15)) * min(1, since / 8)
                    T.append((g, k, m, f, x0, s, "ball_snap" if since == 0 else None, "left" if left else "right"))
    save = lambda d, c, n: pd.DataFrame(d, columns=c).to_csv(folder / n, index=False, na_rep="NA")
    save([(m, "DE" if m % 2 else "OLB") for m in EDGES] + [(m, "T") for m in TACKLES] + [(300, "QB")], ["nflId", "officialPosition"], "players.csv")
    save(P, ["gameId", "playId", "playDescription", "pff_playAction"], "plays.csv")
    save(J, ["gameId", "playId", "nflId", "pff_role", "pff_positionLinedUp"], "pffScoutingData.csv")
    pd.DataFrame(T, columns=["gameId", "playId", "nflId", "frameId", "x", "s", "event", "playDirection"]).astype({"nflId": "Int64"}).to_csv(folder / "week1.csv", index=False, na_rep="NA")
    combine = pd.DataFrame({"m": list(forty), "forty": list(forty.values()), "wt": rng.normal(260, 12, len(forty))})
    return combine, odds(folder, O, 2021)


def running_file(folder, rng, games=60, plays=40):
    R, O = [], []
    for g in range(2017090700, 2017090700 + games):
        men = [*rng.choice(EDGES, 2, False), *rng.choice(TACKLES, 2, False)]
        for k in range(1, plays + 1):
            B = rng.uniform(-1, 3.2); held = int(rng.integers(1, 3)); O.append((g, k, int(rng.random() < .5), 0, B))
            for i, m in enumerate(men):
                s = (3 + EDGE_RUN * B if i < 2 else 2 + TACKLE * B) + .5 * held + rng.normal(0, .3)
                R.append((g, f"{g}{k:04d}", m, ["DE", "OLB", "T", "OT"][i], s, 26.65 + [6, -6, 4, -4][i], "2017-09-08T00:44:05.000Z", f"2017-09-08T00:44:{5 + held:02d}.000Z"))
    pd.DataFrame(R, columns=["GameId", "PlayId", "NflId", "Position", "S", "Y", "TimeSnap", "TimeHandoff"]).to_csv(folder / "train.csv", index=False)
    return odds(folder, O, 2017)


@pytest.fixture(scope="module")
def passes(tmp_path_factory):
    folder = tmp_path_factory.mktemp("passes"); combine, o = passing_files(folder, np.random.default_rng(1))
    d = table.passes_2021(duckdb.connect(), folder.as_posix(), combine, o)
    return d, test_price.passes(d)


@pytest.fixture(scope="module")
def runs(tmp_path_factory):
    folder = tmp_path_factory.mktemp("runs"); o = running_file(folder, np.random.default_rng(2))
    d = table.runs_2017_2019(duckdb.connect(), folder.as_posix(), o)
    return d, test_price.runs(d)


def covers(result, truth, slack=.012):
    lo, hi = result["range90"]
    return lo - slack <= truth <= hi + slack


def test_every_planted_row_is_read_once(passes, runs):
    assert len(passes[0]) == 40 * 45 * 4 and len(runs[0]) == 60 * 40 * 4
    for d in (passes[0], runs[0]):
        assert not d.duplicated(["game_id", "play_id", "m"]).any()


def test_passes_find_the_planted_clue(passes):
    assert covers(passes[1]["H1 edge, speed at 1.0 s per doubling"], EDGE_PASS)
    assert covers(passes[1]["tackles, same"], TACKLE)


def test_price_is_the_planted_ratio(passes):
    want = .1 * 3 * (EDGE_PASS - TACKLE) / (-FORTY / 10)
    assert passes[1]["H4 price in 40 s, minus tackles"]["est"] == pytest.approx(want, rel=.3)


def test_runs_find_the_planted_expectation(runs):
    assert covers(runs[1]["H2 edge, speed at handoff per doubling"], EDGE_RUN)
    assert covers(runs[1]["H3 edge minus tackle"], EDGE_RUN - TACKLE)


def test_no_clue_means_no_finding():
    rng = np.random.default_rng(3); n = 6000
    d = pd.DataFrame({"m": rng.integers(0, 30, n), "game_id": rng.integers(0, 20, n), "al": rng.choice(["a", "b"], n),
                      "gun": rng.integers(0, 2, n), "B": rng.uniform(-1, 3, n), "s5": rng.normal(2, .5, n)})
    e, draws = test_price.slope(d, "s5", rng)
    assert abs(e) < 3 * draws.std()


def same_table(a, b):
    order = ["game_id", "play_id", "m"]
    a, b = (d.sort_values(order).reset_index(drop=True).astype({"gun": float, "B": float}) for d in (a, b))
    pd.testing.assert_frame_equal(a[sorted(a.columns)], b[sorted(a.columns)], check_dtype=False, rtol=1e-9)


def test_kaggle_loader_reads_exactly_the_same_passes(tmp_path):
    from headstart import table_pandas
    combine, o = passing_files(tmp_path, np.random.default_rng(5), games=8, plays=20)
    same_table(table.passes_2021(duckdb.connect(), tmp_path.as_posix(), combine, o), table_pandas.passes_2021(tmp_path, combine, pd.read_parquet(o)))


def test_kaggle_loader_reads_exactly_the_same_runs(tmp_path):
    from headstart import table_pandas
    o = running_file(tmp_path, np.random.default_rng(6), games=8, plays=20)
    same_table(table.runs_2017_2019(duckdb.connect(), tmp_path.as_posix(), o), table_pandas.runs_2017_2019(tmp_path, pd.read_parquet(o)))
