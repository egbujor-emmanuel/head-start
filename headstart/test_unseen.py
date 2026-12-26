"""The locked test on preseason and playoff games.  python -m headstart.test_unseen regular | unseen"""
from __future__ import annotations

import json
import sys

import duckdb
import numpy as np
import pandas as pd

from headstart import own_games, test_price as t

GROUPS = {"regular": ("REG",), "unseen": ("PRE", "POST")}
SEED = 27


def sums(q: pd.DataFrame, y: str, men: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Each man's share of the slope, lined up on one list of men so that the same men are resampled everywhere."""
    q = q.dropna(subset=[y])
    r = t.within(q, [y, "B"])
    g = pd.DataFrame({"m": q.m, "xy": r.B * r[y], "xx": r.B**2}).groupby("m").sum().reindex(men, fill_value=0.0)
    return g.xy.to_numpy(), g.xx.to_numpy()


def holm(p: dict[str, float], level: float = 0.05) -> dict[str, bool]:
    passed, going = {}, True
    for i, (name, value) in enumerate(sorted(p.items(), key=lambda kv: kv[1])):
        going = going and value <= level / (len(p) - i)
        passed[name] = going
    return passed


def verdict(p: dict[str, bool]) -> str:
    if not (p["H1"] and p["H2"]):
        return "falls"
    return "holds up" if p["H3"] else "partly"


def locked(d: pd.DataFrame, seed: int = SEED) -> dict:
    rng, out, draws, est = np.random.default_rng(seed), {}, {}, {}
    real, run = d[(d.y == 1) & (d.fake == 0)], d[d.y == 0]
    for grp in ("edge", "tackle"):
        men = np.sort(d[d.grp == grp].m.unique())
        pick = rng.integers(0, len(men), (t.DRAWS, len(men)))
        for kind, q, y in (("pass", real, "s10"), ("run", run, "s5")):
            q = q[q.grp == grp]
            a, b = sums(q, y, men)
            est[grp, kind], draws[grp, kind] = a.sum() / b.sum(), a[pick].sum(1) / b[pick].sum(1)
            out[f"{grp} {kind}"] = {"rows": int(len(q)), "men": int(q.m.nunique()), **t.row(est[grp, kind], draws[grp, kind])}
    gap = {k: (est["edge", k] - est["tackle", k], draws["edge", k] - draws["tackle", k]) for k in ("pass", "run")}
    both = tuple((gap["pass"][i] + gap["run"][i]) / 2 for i in (0, 1))
    out |= {"edge minus tackle, pass": t.row(*gap["pass"]), "edge minus tackle, run": t.row(*gap["run"]), "edge minus tackle, both": t.row(*both)}
    passed = holm({"H1": out["edge pass"]["p"], "H2": out["edge run"]["p"], "H3": out["edge minus tackle, both"]["p"]})
    return out | {"passed": passed, "verdict": verdict(passed)}


def main(which: str) -> None:
    con = duckdb.connect()
    con.execute("set threads = 2; set memory_limit = '900MB'; set preserve_insertion_order = false")
    d = own_games.men(con, pd.read_parquet("data/pq/own_odds.parquet"), GROUPS[which])
    out = locked(d)
    with open(f"results/own_{which}.json", "w") as f:
        json.dump(out, f, indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main(sys.argv[1])
