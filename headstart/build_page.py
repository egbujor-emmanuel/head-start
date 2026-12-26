"""Pack the opponent page into one file with no outside requests. It holds snap counts only: how many, how many passes, how many expected."""
from __future__ import annotations

import base64
import json
from pathlib import Path

import duckdb
import pandas as pd

from headstart import habits

GAME = Path("game")


def packed(o: pd.DataFrame, season: int) -> dict:
    """For each offense: its games from week 5 on, and for each look the weekly [week, snaps, passes, passes expected]."""
    a = o[(o.season_type == "REG") & (o.season == season)]
    w = a.groupby(["off", *habits.LOOK, "week"]).agg(n=("y", "size"), y=("y", "sum"), p=("p", "sum")).reset_index()
    games = duckdb.sql(f"select week, home_team_abbr home, visitor_team_abbr away from 'data/pq/games.parquet' where season = {season} and season_type = 'REG' and week >= {habits.FIRST_WEEK} order by week").fetchall()
    out = {}
    for off, g in w.groupby("off"):
        weeks = [[wk, away if off == home else home, int(off == away)] for wk, home, away in games if off in (home, away)]
        looks = {f"{int(d)}|{t}|{form}": [[int(r.week), int(r.n), int(r.y), round(float(r.p), 3)] for r in v.itertuples()] for (d, t, form), v in g.groupby(habits.LOOK)}
        out[off] = {"weeks": weeks, "looks": looks}
    return out


def build() -> Path:
    r = json.loads(Path("results/habits.json").read_text())
    last = r["does it last"]["next game"]
    font = lambda w: base64.b64encode((GAME / f"vendor/saira-semi-condensed-latin-{w}-normal.woff2").read_bytes()).decode()
    fill = {"FONT500": font(500), "FONT700": font(700), "GSAP": (GAME / "vendor/gsap.min.js").read_text(encoding="utf-8").replace("</script", "<\\/script"),
            "EST": f"{last['est']:.2f}", "LO": f"{last['range90'][0]:.2f}", "HI": f"{last['range90'][1]:.2f}", "FAKES": str(r["under-center first-down passes that were play fakes, %"]),
            "BEAT": str(r["page against the situation alone"]["%"]), "SHEET": str(r["page against the situation alone"]["the same on every look seen 15 times"]["%"]), "TEAM": habits.EXAMPLE["off"], "DOUBT": str(habits.FULL_TRUST), "DATA": json.dumps(packed(habits.snaps(), habits.EXAMPLE["season"]), separators=(",", ":"))}
    page = (GAME / "sheet_template.html").read_text(encoding="utf-8")
    for name, value in fill.items():
        if "{{" + name + "}}" not in page:
            raise ValueError(f"template has no slot {name}")
        page = page.replace("{{" + name + "}}", value)
    out = GAME / "opponent_page.html"
    out.write_text(page, encoding="utf-8", newline="\n")
    return out


if __name__ == "__main__":
    out = build(); print(out, round(out.stat().st_size / 1024), "KB")
