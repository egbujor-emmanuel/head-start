"""Run the locked test.  python -m headstart.run_locked explored | unseen <folder with the 2022 files>"""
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


def main(which: str, raw: str | None = None) -> None:
    con = duckdb.connect()
    con.execute("set threads = 2; set memory_limit = '1200MB'; set preserve_insertion_order = false")
    d = table.explored(con) if which == "explored" else table.unseen(con, raw, public_combine(con))
    out = test_price.run(d)
    with open(f"results/locked_{which}.json", "w") as f:
        json.dump(out, f, indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:])
