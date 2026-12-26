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


def row(est: float, draws: np.ndarray, digits: int = 4) -> dict:
    lo, hi = np.quantile(draws, [0.05, 0.95])
    return {"est": round(float(est), digits), "range90": [round(float(lo), digits), round(float(hi), digits)], "p": one_sided(est, draws)}


def passes(d: pd.DataFrame, seed: int = 27) -> dict:
    """H1 and H4: real passes, speed one second after the snap."""
    rng = np.random.default_rng(seed)
    d = d[(d.y == 1) & (d.fake == 0)]
    edge, tackle = d[d.grp == "edge"], d[d.grp == "tackle"]
    e, ed = slope(edge, "s10", rng)
    t, td = slope(tackle, "s10", rng)
    unit, unit_d, men = speed_per_tenth(edge, "s10", rng)
    unit_w, unit_wd, _ = speed_per_tenth(edge, "s10", rng, hold_weight=True)
    price = lambda x, u: 0.1 * CLUE * x / u
    out = {"rushes": int(len(edge)), "edge_men": int(edge.m.nunique()), "men_with_40": men,
           "H1 edge, speed at 1.0 s per doubling": row(e, ed),
           "tackles, same": row(t, td),
           "edge, speed at 0.5 s per doubling": row(*slope(edge, "s5", rng)),
           "0.1 s of 40 in game speed": row(unit, unit_d),
           "H4 price in 40 s, minus tackles": row(price(e - t, unit), price(ed - td, unit_d)),
           "price, raw": row(price(e, unit), price(ed, unit_d)),
           "price, minus tackles, equal weight": row(price(e - t, unit_w), price(ed - td, unit_wd))}
    return out


def runs(d: pd.DataFrame, seed: int = 27) -> dict:
    """H2 and H3: runs that looked like passes, speed at the handoff."""
    rng = np.random.default_rng(seed)
    edge, tackle = d[d.grp == "edge"], d[d.grp == "tackle"]
    e, ed = slope(edge, "sh", rng)
    t, td = slope(tackle, "sh", rng)
    return {"edge_rows": int(len(edge)), "tackle_rows": int(len(tackle)), "edge_men": int(edge.m.nunique()),
            "H2 edge, speed at handoff per doubling": row(e, ed), "tackles, same": row(t, td),
            "H3 edge minus tackle": row(e - t, ed - td),
            "edge by season": {int(y): row(*slope(g, "sh", rng)) for y, g in edge.groupby("season")}}
