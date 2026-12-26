"""Build one self-contained notebook that runs the locked test on Kaggle. It carries no contest data: only pass odds and public 40 times."""
from __future__ import annotations

import base64
import json
import lzma
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

from headstart.run_locked import public_combine

OUT = Path("kaggle/unseen_check.ipynb")
ODDS_TYPES = [("season", "int16"), ("game_id", "int64"), ("play_id", "int16"), ("shotgun", "int8"), ("y", "int8"), ("B", "float32")]
MEN_TYPES = [("m", "int32"), ("forty", "float32"), ("wt", "float32")]

UNPACK = '''from __future__ import annotations
import base64, json, lzma, traceback
from pathlib import Path
import numpy as np, pandas as pd

def unpack(text, types):
    raw = lzma.decompress(base64.b85decode(text)); n = len(raw) // sum(np.dtype(t).itemsize for _, t in types); at, out = 0, {}
    for name, t in types:
        size = n * np.dtype(t).itemsize; out[name] = np.frombuffer(raw[at:at + size], t); at += size
    return pd.DataFrame(out)
'''
ATTACH = '''import kagglehub
for contest in ("nfl-big-data-bowl-2023", "nfl-big-data-bowl-2020"):
    try:
        print("READY:", kagglehub.competition_download(contest))
    except Exception as e:
        print("NOT READY:", contest, "|", str(e)[:300])
'''
RUN = '''ROOT = Path(globals().get("ROOT", "/kaggle/input"))
passing = [p.parent for p in ROOT.rglob("pffScoutingData.csv") if "pff_positionLinedUp" in pd.read_csv(p, nrows=1).columns]
running = [p.parent for p in ROOT.rglob("train.csv") if {"NflId", "TimeHandoff"} <= set(pd.read_csv(p, nrows=1).columns)]
print("passing files found:", bool(passing), "| running file found:", bool(running))
result = {}
if passing: result["passes"] = passes(passes_2021(passing[0], men, odds))
if running: result["runs"] = runs(runs_2017_2019(running[0], odds))
Path("result.json").write_text(json.dumps(result, indent=1))
print("COPY FROM HERE"); print(json.dumps(result)); print("TO HERE")
'''


def pack(d: pd.DataFrame, types: list) -> str:
    return base64.b85encode(lzma.compress(b"".join(d[c].to_numpy(t).tobytes() for c, t in types), preset=9)).decode()


def cell(source: str, kind: str = "code") -> dict:
    base = {"cell_type": kind, "metadata": {}, "source": source.splitlines(keepends=True)}
    return base | ({"execution_count": None, "outputs": []} if kind == "code" else {})


def main() -> None:
    odds = pd.read_parquet("data/pq/odds_unseen.parquet").sort_values(["game_id", "play_id"])
    men = public_combine(duckdb.connect()).sort_values("m")
    data = f"odds = unpack({pack(odds, ODDS_TYPES)!r}, {ODDS_TYPES})\nmen = unpack({pack(men, MEN_TYPES)!r}, {MEN_TYPES})\nprint(len(odds), 'plays with odds,', len(men), 'men')"
    code = [Path(f"headstart/{f}.py").read_text(encoding="utf-8") for f in ("table_pandas", "test_price")]
    cells = [cell("Private check. Click Run All.", "markdown"), *[cell(s) for s in (ATTACH, UNPACK, data, *code, RUN)]]
    meta = {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}, "language_info": {"name": "python"}}
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps({"cells": cells, "metadata": meta, "nbformat": 4, "nbformat_minor": 5}), encoding="utf-8")
    print(OUT, OUT.stat().st_size // 1024, "KB")


if __name__ == "__main__":
    main()
