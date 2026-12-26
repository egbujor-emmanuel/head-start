"""The locked test: is knowing worth speed, is it really knowing, and what is it worth in 40-yard-dash time?"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.stats import norm

CLUE = 3.0          # three doublings of the odds: a coin flip becomes 8-in-9 sure
MIN_RUSHES = 30     # rushes a man needs to enter the price of 40 time
DRAWS = 4000


def within(q: pd.DataFrame, cols: list[str]) -> pd.DataFrame:
    """Remove line-up spot, shotgun and the man's own average in that game."""
    cats = pd.get_dummies(q[["al", "gun"]].astype(str), drop_first=True, dtype=float)
    z = pd.concat([q[cols].astype(float), cats], axis=1)
    z = z - z.groupby([q.m, q.game_id]).transform("mean")
    c, v = z[cats.columns].to_numpy(), z[cols].to_numpy()
    if c.shape[1]:
        v = v - c @ np.linalg.lstsq(c, v, rcond=None)[0]
    return pd.DataFrame(v, columns=cols, index=q.index)


def by_man(q: pd.DataFrame, y: str) -> tuple[np.ndarray, np.ndarray]:
    q = q.dropna(subset=[y])
    r = within(q, [y, "B"])
    g = pd.DataFrame({"m": q.m, "xy": r.B * r[y], "xx": r.B**2}).groupby("m").sum()
    return g.xy.to_numpy(), g.xx.to_numpy()


def slope(q: pd.DataFrame, y: str, rng: np.random.Generator) -> tuple[float, np.ndarray]:
    """Speed gained per doubling of the pass odds, with resampled men."""
    a, b = by_man(q, y)
    i = rng.integers(0, len(a), (DRAWS, len(a)))
    return a.sum() / b.sum(), a[i].sum(1) / b[i].sum(1)


def speed_per_tenth(q: pd.DataFrame, y: str, rng: np.random.Generator, hold_weight=False) -> tuple[float, np.ndarray, int]:
    """Game speed that goes with a 40 that is 0.1 s faster, man against man."""
    need = [y, "forty"] + (["wt"] if hold_weight else [])
    q = q.dropna(subset=need)
    g = q.groupby("m").agg(v=(y, "mean"), f=("forty", "first"), w=("wt", "first"), n=(y, "size"))
    g = g[g.n >= MIN_RUSHES]
    x = np.column_stack([np.ones(len(g)), g.f] + ([g.w] if hold_weight else [])).astype(float)
    v, n = g.v.to_numpy(float), g.n.to_numpy(float)

    def fit(i):
        w = np.sqrt(n[i])[:, None]
        return -np.linalg.lstsq(x[i] * w, v[i] * w[:, 0], rcond=None)[0][1] / 10

    return fit(np.arange(len(g))), np.array([fit(rng.integers(0, len(g), len(g))) for _ in range(DRAWS)]), len(g)


def one_sided(est: float, draws: np.ndarray) -> float:
    return float(norm.sf(est / draws.std()))


def run(d: pd.DataFrame, seed: int = 27) -> dict:
    rng = np.random.default_rng(seed)
    edge, tackle = d[d.grp == "edge"], d[d.grp == "tackle"]
    real = lambda q: q[(q.y == 1) & (q.fake == 0)]
    runs = lambda q: q[q.y == 0]
    h1, h1d = slope(real(edge), "s10", rng)
    t1, t1d = slope(real(tackle), "s10", rng)
    h2, h2d = slope(runs(edge), "s5", rng)
    t2, t2d = slope(runs(tackle), "s5", rng)
    unit, unit_d, men = speed_per_tenth(real(edge), "s10", rng)
    unit_w, unit_wd, _ = speed_per_tenth(real(edge), "s10", rng, hold_weight=True)
    price = lambda e, u: 0.1 * CLUE * e / u
    q = lambda x: [round(float(v), 3) for v in np.quantile(x, [0.05, 0.95])]
    row = lambda e, dr: {"est": round(float(e), 4), "range90": q(dr), "p": one_sided(e, dr)}
    return {
        "rushes": int(len(real(edge))), "runs": int(len(runs(edge))), "edge_men": int(edge.m.nunique()), "men_with_40": men,
        "H1 real passes, speed at 1.0 s": row(h1, h1d),
        "H2 runs that looked like passes, speed at 0.5 s": row(h2, h2d),
        "H3 same runs, edge minus tackle": row(h2 - t2, h2d - t2d),
        "tackles, real passes 1.0 s": row(t1, t1d),
        "tackles, runs 0.5 s": row(t2, t2d),
        "0.1 s of 40 in game speed": row(unit, unit_d),
        "H4 price in 40 s, minus tackles": {"est": round(price(h1 - t1, unit), 3), "range90": q(price(h1d - t1d, unit_d)), "p": one_sided(h1 - t1, h1d - t1d)},
        "price, raw": {"est": round(price(h1, unit), 3), "range90": q(price(h1d, unit_d))},
        "price, minus tackles, equal weight": {"est": round(price(h1 - t1, unit_w), 3), "range90": q(price(h1d - t1d, unit_wd))},
    }
