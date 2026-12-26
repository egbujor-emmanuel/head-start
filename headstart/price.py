"""One price for knowing, in Combine sensor speed, and every other reasonable way of counting it.

Headline: regular season, snaps where he lined up on the edge, real passes, speed 1.0 s after the snap, edge rushers minus tackles,
divided by the game speed that goes with 1 yd/s of tracked top speed in the 40-yard dash.
"""
from __future__ import annotations

import itertools
import json

import duckdb
import numpy as np
import pandas as pd

from headstart import own_games, test_price as t

GLITCH = 12.5       # yd/s; faster readings in the 40 are sensor errors
MOVING = 1.0        # yd/s; the run starts here
DRAWS, SEED = 1000, 27
GAMES = {"regular season": ("REG",), "preseason and playoffs": ("PRE", "POST"), "all games": ("REG", "PRE", "POST")}
MEASURES = {"sensor top speed": 1, "sensor speed after 1.0 s": 1, "stopwatch 40 time": -1}
SHARE = "as a share of speed"      # what tackles gain, scaled up to a rusher's speed before it is taken away
HEADLINE = dict(who="lined up on the edge", blockers="minus tackles", games="regular season", weight="as he is", measure="sensor top speed", fakes="real passes", compare="same game", least=30)
CHOICES = dict(who=["lined up on the edge", "listed DE or OLB"], blockers=["minus tackles", "raw"], games=list(GAMES), weight=["as he is", "equal weight"], measure=list(MEASURES),
               fakes=["real passes", "all passes"], compare=["same game", "same season"], least=[30, 100])
MIN_LINK = 0.95     # share of resamples in which the Combine measure must go with game speed before it may serve as a unit


def sensor(con: duckdb.DuckDBPyConnection) -> pd.DataFrame:
    """Tracked 40-yard dash, average of a man's runs."""
    s = con.execute("""select nfl_id m, event_id, attempt, s from 'data/pq/combine_tracking.parquet'
                       where entity_type = 'PLAYER' and drill_type = 'FORTY_YARD_DASH' order by nfl_id, event_id, attempt, time""").df()
    rows = []
    for (m, _, _), g in s.groupby(["m", "event_id", "attempt"]):
        v = g.s.to_numpy()
        start = np.flatnonzero(v > MOVING)
        if len(start) and len(v) >= start[0] + 25:
            rows.append((m, v[v < GLITCH].max(), v[start[0] + 10]))
    return pd.DataFrame(rows, columns=["m", "sensor top speed", "sensor speed after 1.0 s"]).groupby("m").mean().reset_index()


def shares(q: pd.DataFrame, y: str, compare: str, men: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    q = q.dropna(subset=[y])
    if compare == "same season":
        q = q.assign(game_id=q.season)
    r = t.within(q, [y, "B"])
    g = pd.DataFrame({"m": q.m, "xy": r.B * r[y], "xx": r.B**2}).groupby("m").sum().reindex(men, fill_value=0.0)
    return g.xy.to_numpy(), g.xx.to_numpy()


def link(edge: pd.DataFrame, y: str, measure: str, weight: str, least: int, men: np.ndarray, pick: np.ndarray) -> dict:
    """Game speed that goes with one unit of the Combine measure, on the same resampled men as the clue."""
    g = edge.dropna(subset=[y, measure, "wt"]).groupby("m").agg(v=(y, "mean"), f=(measure, "first"), w=("wt", "first"), n=(y, "size"))
    g = g[g.n >= least]
    k = g.reindex(men)
    n = k.n.fillna(0).to_numpy(float)
    x = np.column_stack([np.ones(len(k)), MEASURES[measure] * k.f.fillna(0)] + ([k.w.fillna(0)] if weight == "equal weight" else [])).astype(float)
    v = k.v.fillna(0).to_numpy(float)

    def fit(count):
        w = n * count
        return np.linalg.lstsq((x * w[:, None]).T @ x, x.T @ (w * v), rcond=None)[0][1]

    counts = np.stack([np.bincount(i, minlength=len(men)) for i in pick])
    return {"slope": fit(np.ones(len(men))), "draws": np.array([fit(c) for c in counts]), "sd": float(g.f.std()), "men": len(g),
            "r": float(np.corrcoef(MEASURES[measure] * g.f, g.v)[0, 1])}


class Pricer:
    """Caches the pieces so that hundreds of ways of counting take seconds."""

    def __init__(self, d: pd.DataFrame, y: str = "s10", draws: int = DRAWS):
        self.d, self.y, self.cache, rng = d[d.y == 1], y, {}, np.random.default_rng(SEED)
        self.men = {g: np.sort(d[d.grp == g].m.unique()) for g in ("edge", "tackle")}
        self.pick = {g: rng.integers(0, len(m), (draws, len(m))) for g, m in self.men.items()}

    def rows(self, grp: str, games: str, fakes: str, who: str) -> pd.DataFrame:
        q = self.d[(self.d.grp == grp) & self.d.season_type.isin(GAMES[games])]
        if grp == "edge" and who == "lined up on the edge":
            q = q[q["al"] == "EDGE"]
        return q[q.fake == 0] if fakes == "real passes" else q

    def keep(self, key, make):
        if key not in self.cache:
            self.cache[key] = make()
        return self.cache[key]

    def clue(self, grp: str, games: str, fakes: str, compare: str, who: str = "listed DE or OLB") -> tuple[float, np.ndarray]:
        def make():
            a, b = shares(self.rows(grp, games, fakes, who), self.y, compare, self.men[grp])
            i = self.pick[grp]
            return a.sum() / b.sum(), a[i].sum(1) / b[i].sum(1)
        return self.keep(("clue", grp, games, fakes, compare, who), make)

    def price(self, who, blockers, games, weight, measure, fakes, compare, least) -> dict:
        e, ed = self.clue("edge", games, fakes, compare, who)
        if blockers == "minus tackles":
            b, bd = self.clue("tackle", games, fakes, compare)
            e, ed = e - b, ed - bd
        if blockers == SHARE:
            b, bd = self.clue("tackle", games, fakes, compare)
            up = self.rows("edge", games, fakes, who)[self.y].mean() / self.rows("tackle", games, fakes, who)[self.y].mean()
            e, ed = e - up * b, ed - up * bd
        k = self.keep(("link", who, games, weight, measure, fakes, least), lambda: link(
            self.rows("edge", games, fakes, who), self.y, measure, weight, least, self.men["edge"], self.pick["edge"]))
        unit, unit_d = t.CLUE * e / k["slope"], t.CLUE * ed / k["draws"]
        lo, hi = np.quantile(unit_d, [.05, .95])
        return {"price": float(unit), "lo": float(lo), "hi": float(hi), "gaps": float(unit / k["sd"]), "gaps_lo": float(lo / k["sd"]), "gaps_hi": float(hi / k["sd"]),
                "sd": k["sd"], "men": k["men"], "r": k["r"], "speed": float(t.CLUE * e), "speed_per_unit": float(k["slope"]), "link_sure": float((k["draws"] > 0).mean())}


def curve(p: Pricer) -> pd.DataFrame:
    return pd.DataFrame([{**dict(zip(CHOICES, c)), **p.price(*c)} for c in itertools.product(*CHOICES.values())]).sort_values("gaps").reset_index(drop=True)


def load(con: duckdb.DuckDBPyConnection) -> pd.DataFrame:
    d = own_games.men(con, pd.read_parquet("data/pq/own_odds.parquet"), ("REG", "PRE", "POST"))
    return d.merge(sensor(con), on="m", how="left").rename(columns={"forty": "stopwatch 40 time"})


def main() -> None:
    con = duckdb.connect()
    con.execute("set threads = 2; set memory_limit = '900MB'; set preserve_insertion_order = false")
    d = load(con)
    d.to_parquet("data/pq/own_all.parquet")
    p = Pricer(d)
    out = {"headline": p.price(**HEADLINE), "one change at a time": {}, "leave one season out": {}}
    for name, options in CHOICES.items():
        for o in options:
            if o != HEADLINE[name]:
                out["one change at a time"][str(o)] = p.price(**{**HEADLINE, name: o})
    out["one change at a time"][SHARE] = p.price(**{**HEADLINE, "blockers": SHARE})
    out["one change at a time"][f"{SHARE}, new games"] = p.price(**{**HEADLINE, "blockers": SHARE, "games": "preseason and playoffs"})
    odds = pd.read_parquet("data/pq/own_odds.parquet")
    exact = own_games.with_odds(odds, odds.p_form)[["game_id", "play_id", "B"]]
    out["one change at a time"]["exact formation"] = Pricer(d.drop(columns="B").merge(exact, on=["game_id", "play_id"])).price(**HEADLINE)
    for season in own_games.SEASONS:
        out["leave one season out"][str(season)] = Pricer(d[d.season != season]).price(**HEADLINE)
    every = curve(p)
    c = every[every.link_sure >= MIN_LINK].reset_index(drop=True)
    out["not usable as a unit"] = {f"{m}, {w}, {g}": int(n) for (m, w, g), n in every[every.link_sure < MIN_LINK].groupby(["measure", "weight", "games"]).size().items()}
    c.to_csv("results/price_curve.csv", index=False)
    out["curve"] = {"ways": len(c), "above zero": int((c.gaps > 0).sum()), "range above zero": int((c.gaps_lo > 0).sum()), "median gaps": float(c.gaps.median()),
                    "smallest": float(c.gaps.min()), "largest": float(c.gaps.max()), "headline rank": int((c.gaps < out["headline"]["gaps"]).sum() + 1)}
    with open("results/price.json", "w") as f:
        json.dump(out, f, indent=1)
    show = lambda k, r: print(f"{k:26s} {r['price']:+.2f} [{r['lo']:+.2f},{r['hi']:+.2f}] | gaps {r['gaps']:.2f} [{r['gaps_lo']:.2f},{r['gaps_hi']:.2f}] | r {r['r']:+.2f} men {r['men']} speed {r['speed']:.3f}")
    show("HEADLINE", out["headline"])
    for part in ("one change at a time", "leave one season out"):
        for k, r in out[part].items():
            show(k, r)
    print(out["curve"], "\nleft out, link not sure:", out["not usable as a unit"])
    print(c.groupby(["who", "blockers"]).gaps.describe().round(2).to_string())


if __name__ == "__main__":
    main()
