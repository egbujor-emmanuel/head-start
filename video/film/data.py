"""Numbers the film draws: the opening pair, each man's lead, and the price chart. All are averages or results already in the entry."""
from __future__ import annotations

import json

import duckdb
import numpy as np

from headstart import figures as F, race
from headstart.pair import paths


def opening_pair(d) -> dict:
    o = json.load(open("results/long_third.json"))["opening pair"]
    q = d[(d.game_id == o["game"]) & (d.man == o["man"]) & d.play_id.isin([o[k]["play"] for k in ("coin flip", "near sure")])]
    p = paths(duckdb.connect(), q)
    up = {k: p[(p.play_id == o[k]["play"]) & p.k.between(0, 15)].sort_values("k").up.round(3).tolist() for k in ("coin flip", "near sure")}
    return {"guess": up["coin flip"], "know": up["near sure"], "speeds": [o["coin flip"]["speed after 1.0 s"], o["near sure"]["speed after 1.0 s"]]}


def price(d) -> dict:
    r = json.load(open("results/price.json")); h, one = r["headline"], r["one change at a time"]
    q = d[F.ON_EDGE(d)].dropna(subset=["s10", "sensor top speed"])
    g = q.groupby("man").agg(v=("s10", "mean"), f=("sensor top speed", "first"), n=("s10", "size")); g = g[g.n >= 30]
    b = h["speed_per_unit"]; a = np.average(g.v, weights=g.n) - b * np.average(g.f, weights=g.n)
    keep = lambda v: [round(v[k], 4) for k in ("price", "lo", "hi")]
    return {"men": [[round(x, 3), round(y, 3), int(n)] for x, y, n in zip(g.f, g.v, g.n)], "slope": b, "base": a, "from": float(np.quantile(g.f, .30)), "speed": h["speed"], "price": h["price"],
            "rows": [["Our price", *keep(h)], ["Every man listed as DE or OLB", *keep(one["listed DE or OLB"])], ["All games, not only the regular season", *keep(one["all games"])],
                     ["What tackles gain is not taken away", *keep(one["raw"])], ["What tackles gain, as a share of their speed", *keep(one["as a share of speed"])]]}


if __name__ == "__main__":
    d = F.table(); c = race.curves(d); lead = np.sort(((c.loc[True] - c.loc[False])[15] * race.INCHES).to_numpy())
    out = {"pair": opening_pair(d), "leads": [round(float(x), 1) for x in lead], "price": price(d)}
    json.dump(out, open("site/film/data.json", "w"), indent=1)
    print(out["pair"], out["leads"], (lead >= 1).sum(), lead.mean(), out["price"]["rows"], len(out["price"]["men"]))
