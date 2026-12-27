"""The questions a line coach would ask first: is it the draw, the alignment, the down, or one man?"""
from __future__ import annotations

import json

import duckdb
import numpy as np
import pandas as pd

from headstart import figures as F, own_games, price, test_price as t
from headstart.own_games import SEASONS
from headstart.test_unseen import sums

KINDS = {"regular season": ("REG",), "preseason and playoffs": ("PRE", "POST")}
RETREAT = -.5          # yards: a lineman this much deeper one second after the snap is showing a pass set
LINE = ("T", "G", "C")


def look(con: duckdb.DuckDBPyConnection) -> tuple[pd.DataFrame, pd.DataFrame]:
    """How far tracked linemen moved upfield in the first second of each play, and how wide of the ball each man lined up."""
    plays, spots = [], []
    for y in SEASONS:
        base = f"""with s0 as (select game_id, play_id, min(time) t0 from 'data/pq/game_tracking_{y}.parquet' where event = 'ball_snap' group by all),
            r as (select t.game_id, t.play_id, t.nfl_id m, round(date_diff('millisecond', t0, time) / 100.0)::int k, x, y from 'data/pq/game_tracking_{y}.parquet' t join s0 using (game_id, play_id)),
            p as (select game_id, play_id, nfl_id m, lined_up_position pos, case when play_direction ilike 'l%' then -1 else 1 end way from 'data/pq/player_play.parquet')"""
        plays.append(con.execute(base + f"""select game_id, play_id, avg(up) line_up from (select game_id, play_id, m, way * (max(x) filter (k = 10) - max(x) filter (k = 0)) up
            from r join p using (game_id, play_id, m) where pos in {LINE} and k in (0, 10) group by game_id, play_id, m, way) group by all""").df())
        spots.append(con.execute(base + """, ball as (select game_id, play_id, avg(y) mid from r join (select nfl_id m, nfl_position np from 'data/pq/players.parquet') using (m) where k = 0 and np in ('C', 'QB') group by all)
            select game_id, play_id, m, abs(y - mid) wide from r join ball using (game_id, play_id) where k = 0""").df())
    return pd.concat(plays), pd.concat(spots).drop_duplicates(["game_id", "play_id", "m"])


def slope(q: pd.DataFrame, y: str, hold: str | None = None, seed: int = 27) -> dict:
    """Change per doubling of the pass odds, the same man in the same game; `hold` swaps the line-up label for another thing to hold fixed."""
    q = q.dropna(subset=[y])
    q = q.assign(**{"al": q[hold].astype(str)}) if hold else q
    men = np.sort(q.m.unique())
    a, b = sums(q, y, men)
    i = np.random.default_rng(seed).integers(0, len(men), (t.DRAWS, len(men)))
    r = t.row(a.sum() / b.sum(), a[i].sum(1) / b[i].sum(1), 3)
    return {"rows": len(q), "men": len(men), "est": r["est"], "range90": r["range90"]}


def passes(q: pd.DataFrame) -> dict:
    known = q.dropna(subset=["wide"])
    known = known.assign(band=pd.qcut(known.wide, 8, labels=False))
    return {"all": slope(q, "s10"), "down and distance held fixed": slope(q, "s10", "situation"), "1st and 10 from shotgun only": slope(q[(q.down == 1) & (q.ytg == 10) & (q.form == "shotgun")], "s10"),
            **{f"{name} down from shotgun": slope(q[(q.down == n) & (q.form == "shotgun")], "s10") for n, name in ((1, "1st"), (2, "2nd"), (3, "3rd"))},
            "odds know the exact formation, and it is held fixed": slope(q.assign(B=q.B_form), "s10", "form"), "odds know formation and receivers": slope(q.assign(B=q.B_seen), "s10", "form"),
            "no hurry-up": slope(q[q.nh == 0], "s10"), "ball position known": slope(known, "s10"), "ball position known, width held fixed": slope(known, "s10", "band"),
            "league get-off time, seconds": slope(q, "player_get_off")}


def runs(q: pd.DataFrame) -> dict:
    seen = q.dropna(subset=["line_up"])
    drop = seen.line_up <= RETREAT
    likely = seen.B >= 2
    return {"all": slope(q, "s5"), "a lineman is tracked": slope(seen, "s5"), "pass sets removed": slope(seen[~drop], "s5"),
            "share showing a pass set, %": {"pass likely (80% or more)": round(100 * float(drop[likely].mean()), 1), "run likelier than pass": round(100 * float(drop[seen.B < 0].mean()), 1)}}


def combine_links(d: pd.DataFrame) -> dict:
    """Which Combine numbers go with game starts, one man one dot, edge snaps in the regular season?"""
    g = d[F.ON_EDGE(d)].groupby("m").agg(start=("s10", "mean"), rushes=("s10", "count"), sensor_top=("sensor top speed", "first"), sensor_one_second=("sensor speed after 1.0 s", "first"))
    g = g[g.rushes >= t.MIN_RUSHES].join(duckdb.sql("select nfl_id, ten_yd_split, forty, vertical, broad_jump from 'data/pq/combine_results.parquet'").df().set_index("nfl_id"))
    return {c: {"r": round(float(g.start.corr(g[c])), 2), "men": int(g[[c, "start"]].dropna().shape[0])} for c in ("sensor_top", "sensor_one_second", "ten_yd_split", "forty", "vertical", "broad_jump")}


def one_man_out(d: pd.DataFrame) -> dict:
    """Leave each man out in turn, first everywhere and then only from the line between the Combine and the field."""
    men = d[(d.grp == "edge") & (d["al"] == "EDGE") & (d.season_type == "REG") & (d.y == 1) & (d.fake == 0)].dropna(subset=["s10", "sensor top speed"]).groupby("man").size()
    got = {}
    for man in men[men >= price.HEADLINE["least"]].index:
        got[man, "everywhere"] = price.Pricer(d[d.man != man], draws=10).price(**price.HEADLINE)["price"]
        got[man, "from the line"] = price.Pricer(d.assign(**{"sensor top speed": d["sensor top speed"].where(d.man != man)}), draws=10).price(**price.HEADLINE)["price"]
    low = min(got, key=got.get)
    return {"smallest": round(got[low], 2), "largest": round(max(got.values()), 2), "smallest without": " ".join(low)}


def scout_table(d: pd.DataFrame, per_doubling: float) -> dict:
    """Take the head start off every rush, as the scout table does. Does a whole season's order of men change?"""
    q = d[F.ON_EDGE(d)].dropna(subset=["s10"])
    g = q.assign(fair=q.s10 - per_doubling * q.B.clip(0, 3)).groupby("m").agg(rushes=("s10", "size"), raw=("s10", "mean"), fair=("fair", "mean"))
    g = g[g.rushes >= 100].rank()
    return {"men with 100 rushes": len(g), "rank correlation": round(float(g.raw.corr(g.fair)), 2), "largest move, places": int((g.raw - g.fair).abs().max())}


def main() -> None:
    con = duckdb.connect()
    con.execute("set threads = 2; set memory_limit = '900MB'")
    d = F.table()
    line, spots = look(con)
    odds = pd.read_parquet("data/pq/own_odds.parquet")[["game_id", "play_id", "down", "ytg", "nh", "form", "p_form", "p_seen"]]
    odds = odds.assign(B_form=own_games.with_odds(odds, odds.p_form).B, B_seen=own_games.with_odds(odds, odds.p_seen).B).drop(columns=["p_form", "p_seen"])
    off = con.execute("select game_id, play_id, nfl_id m, player_get_off from 'data/pq/player_play.parquet'").df()
    e = d[(d.grp == "edge") & (d["al"] == "EDGE")].merge(odds, on=["game_id", "play_id"]).merge(line, on=["game_id", "play_id"], how="left").merge(spots, on=["game_id", "play_id", "m"], how="left").merge(off, on=["game_id", "play_id", "m"], how="left")
    e = e.assign(situation=e.down.astype(str) + "_" + pd.cut(e.ytg, [0, 3, 6, 9, 99]).astype(str)).sort_values(["m", "game_id", "play_id"], ignore_index=True)
    out = {}
    for name, kinds in KINDS.items():
        q = e[e.season_type.isin(kinds)]
        out[name] = {"real passes": passes(q[(q.y == 1) & (q.fake == 0)]), "runs": runs(q[q.y == 0])}
    same = F.men_side_by_side(e[e.form == "shotgun"])
    out["the race on shotgun snaps only"] = {"men": len(same), "quicker": int((same.gain > 0).sum()), "mean gain": round(float(same.gain.mean()), 2)}
    out["a season of rushes after the scout's correction"] = scout_table(d, out["regular season"]["real passes"]["all"]["est"])
    out["Combine numbers against game starts"] = combine_links(d)
    out["price, leaving out one man at a time"] = one_man_out(d)
    with open("results/checks.json", "w") as f:
        json.dump(out, f, indent=1)
    for part, r in out.items():
        print(part)
        for k, v in r.items():
            if isinstance(v, dict):
                print(" ", k); [print("   ", f"{n:42s}", x) for n, x in v.items()]
            else:
                print("  ", k, v)


if __name__ == "__main__":
    main()
