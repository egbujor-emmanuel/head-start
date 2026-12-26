"""The weekly number may only use games already played, and the slope helpers must find what is planted."""
import numpy as np
import pandas as pd

from headstart import checks, tuesday


def weeks(values):
    return pd.DataFrame([{"season": 2025, "off": "AAA", "week": w, "d": v} for w, v in values for _ in range(3)])


def test_a_week_never_sees_itself_or_later_weeks():
    past = [(w, 1.0) for w in range(1, 6)]
    a = tuesday.earlier_weeks(weeks(past + [(6, 1.0), (7, 2.0)])).set_index("week")
    b = tuesday.earlier_weeks(weeks(past + [(6, 3.0), (7, 0.0)])).set_index("week")
    assert a.before[6] == b.before[6] == 1.0
    assert a.before[7] != b.before[7]
    assert min(a.index) == tuesday.FIRST_WEEKS + 1


def planted(slope, seed=1):
    rng, rows = np.random.default_rng(seed), []
    for m in range(30):
        for g in range(8):
            B = rng.uniform(-1, 3.2, 12)
            rows.append(pd.DataFrame({"m": m, "game_id": g, "season": 2025, "al": "EDGE", "gun": rng.integers(0, 2, 12), "B": B, "before": B,
                                      "s10": 3.6 + rng.normal(0, .3) + slope * B + rng.normal(0, .3, 12)}))
    return pd.concat(rows, ignore_index=True)


def test_checks_find_a_planted_slope_and_nothing_when_nothing_is_there():
    got, none = checks.slope(planted(.12), "s10"), checks.slope(planted(0), "s10")
    assert abs(got["est"] - .12) < .02 and got["range90"][0] > 0
    assert none["range90"][0] < 0 < none["range90"][1] or abs(none["est"]) < .02


def test_forecast_finds_a_planted_slope():
    r = tuesday.forecast(planted(.2), "before", ["m", "game_id"])
    assert abs(r["est"] - .2) < .03
