"""Contest CSVs to compact Parquet files, only the columns this study reads.  python -m headstart.unpack <folder with the CSVs>"""
from __future__ import annotations

import sys
from pathlib import Path

import duckdb

OUT = Path("data/pq")
KEEP = {"game_tracking_2023": "game_id, play_id, nfl_id, time, x, y, s, event", "game_tracking_2024": "game_id, play_id, nfl_id, time, x, y, s, event",
        "game_tracking_2025": "game_id, play_id, nfl_id, time, x, y, s, event", "combine_tracking": "nfl_id, event_id, attempt, entity_type, drill_type, time, s",
        "player_play": "*", "games": "*", "players": "*", "combine_results": "*"}


def main(raw: str) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect()
    con.execute("set threads = 3; set memory_limit = '1500MB'; set preserve_insertion_order = false")
    for name, columns in KEEP.items():
        source, target = Path(raw, f"{name}.csv").as_posix(), (OUT / f"{name}.parquet").as_posix()
        con.execute(f"copy (select {columns} from read_csv('{source}', nullstr = ['NA', ''], sample_size = 200000)) to '{target}' (format parquet, compression zstd)")
        print(f"{name}: {con.execute(f'select count(*) from read_parquet(?)', [target]).fetchone()[0]:,} rows", flush=True)


if __name__ == "__main__":
    main(sys.argv[1])
