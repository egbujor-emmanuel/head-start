"""Run the locked test.  python -m headstart.run_locked explored | unseen <2021 passes folder> <2017-2019 runs folder>"""
from __future__ import annotations

import json
import sys

import duckdb

from headstart import table, test_price

NFLVERSE = "data/ext/nflverse"


def public_combine(con: duckdb.DuckDBPyConnection):
    """Public 40 times and weights, keyed by the league's player id."""
    return con.execute(f"""
        select p.nfl_id::bigint m, max(c.forty) forty, max(c.wt) wt
        from '{NFLVERSE}/players.parquet' p join '{NFLVERSE}/combine.parquet' c using (pfr_id)
        where p.nfl_id is not null group by 1""").df()


def main(which: str, raw_passes: str = "", raw_runs: str = "") -> None:
    con = duckdb.connect()
    con.execute("set threads = 2; set memory_limit = '1200MB'; set preserve_insertion_order = false")
    if which == "explored":
        out = {"passes": test_price.passes(table.explored(con)), "runs": test_price.runs(table.runs_explored(con))}
    else:
        out = {"passes": test_price.passes(table.passes_2021(con, raw_passes, public_combine(con))),
               "runs": test_price.runs(table.runs_2017_2019(con, raw_runs))}
    with open(f"results/locked_{which}.json", "w") as f:
        json.dump(out, f, indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:])
