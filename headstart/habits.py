"""An opponent's habits: where it passes more or less than the situation says, whether that lasts, and how much of it rushers already use."""
from __future__ import annotations

import json

import duckdb
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from headstart import figures as F, own_games, sheet, test_price as t

LOOK = ["down", "togo", "form"]       # one row of the page: down, distance and exact formation
KEY = ["season", "off"] + LOOK
FULL_TRUST = 50                       # snaps of doubt: a habit seen on 50 snaps counts for half
FIRST_WEEK = 5                        # four weeks of film before a page is worth printing
CAP = (-1, 3.2)                       # the head start stops growing here
CLEAR, LEAST = .05, 15                # a clear habit is 5 points or more, seen on 15 snaps or more
REPLAYS = 400                         # made-up seasons behind the two yardsticks
EXAMPLE = {"season": 2025, "off": "CAR", "week": 18}


def snaps() -> pd.DataFrame:
    """Every regular-season and playoff snap: the chance of a pass for anyone in that spot and formation (p), what was called (y), and the gap."""
    o = pd.read_parquet("data/pq/own_odds.parquet"); o = o.assign(p=o.p_form)
    who = duckdb.sql("select distinct on (game_id, play_id) game_id, play_id, possession_team as off from 'data/pq/player_play.parquet' order by all").df()
    week = duckdb.sql("select game_id, week from 'data/pq/games.parquet'").df()
    o = o[o.season_type != "PRE"].merge(who, on=["game_id", "play_id"]).merge(week, on="game_id").dropna(subset=["off"])
    return o.assign(togo=pd.cut(o.ytg, sheet.CUTS, labels=sheet.NAMES).astype(str), gap=o.y - o.p, team=o.season.astype(str) + o.off)


def from_earlier_weeks(o: pd.DataFrame) -> pd.DataFrame:
    """Each snap with the habit its offense had shown in that look in the weeks before."""
    w = o.groupby(KEY + ["week"]).agg(sum=("gap", "sum"), size=("gap", "size"), passes=("y", "sum")).reset_index().sort_values(KEY + ["week"])
    past = w.groupby(KEY)[["sum", "size", "passes"]].cumsum() - w[["sum", "size", "passes"]]
    w = w.assign(habit=past["sum"] / (past["size"] + FULL_TRUST), seen=past["size"], rate=past["passes"] / past["size"])
    team = o.groupby(["season", "off", "week"]).gap.agg(["sum", "size"]).reset_index().sort_values(["season", "off", "week"])
    before = team.groupby(["season", "off"])[["sum", "size"]].cumsum() - team[["sum", "size"]]
    team = team.assign(lean=before["sum"] / (before["size"] + FULL_TRUST))       # the simple rival: one number for the whole offense
    q = o.merge(w[KEY + ["week", "habit", "seen", "rate"]], on=KEY + ["week"]).merge(team[["season", "off", "week", "lean"]], on=["season", "off", "week"])
    return q[q.week >= FIRST_WEEK].sort_values(["game_id", "play_id"], ignore_index=True)


def slope(x: pd.Series, y: pd.Series, unit: pd.Series, seed: int = 27) -> dict:
    """How much of a predicted gap shows up. 1 means all of it. Offenses are resampled whole, a season at a time."""
    k, u = pd.factorize(unit, sort=True)
    xy, xx = np.bincount(k, x * y), np.bincount(k, x * x)
    i = np.random.default_rng(seed).integers(0, len(u), (t.DRAWS, len(u)))
    r = t.row(xy.sum() / xx.sum(), xy[i].sum(1) / xx[i].sum(1), 2)
    return {"snaps": len(x), "offenses": len(u), "est": r["est"], "range90": r["range90"]}


def lasts(q: pd.DataFrame, playoffs: pd.DataFrame) -> dict:
    one = lambda v: slope(v.habit, v.gap, v.team)
    margin = q.groupby(["team", "week"]).sd.mean().groupby("team").transform(lambda v: v.expanding().mean().shift())
    m = q.join(margin.rename("margin"), on=["team", "week"]).dropna(subset=["margin"])
    held = np.linalg.lstsq(np.c_[m.habit, m.margin - m.margin.mean()], m.gap, rcond=None)[0]
    return {"next game": one(q), "by season": {str(y): one(g) for y, g in q.groupby("season")}, "ahead": one(q[q.sd > 0]), "behind": one(q[q.sd < 0]),
            "game still open (win chance 20 to 80%, first three quarters)": one(q[q.wp.between(.2, .8) & (q.qtr <= 3)]), "past average margin held fixed": round(float(held[0]), 2),
            "playoffs, from the regular season": one(playoffs), "share of snaps where the habit moves the chance by 5 points": round(float((q.habit.abs() >= .05).mean()), 2),
            "by 10 points": round(float((q.habit.abs() >= .1).mean()), 2)}


def steps(q: pd.DataFrame, cuts: list[float]) -> list[dict]:
    b = pd.cut(q.habit, cuts, labels=False)
    return [{"snaps": len(g), "predicted": float(g.habit.mean()), "came": float(g.gap.mean()), "situation": float(g.p.mean()), "passed": float(g.y.mean())} for _, g in q.groupby(b)]


def doublings(p: pd.Series) -> pd.Series:
    return np.log2(p / (1 - p)).clip(*CAP)


def used(q: pd.DataFrame, d: pd.DataFrame, season_type: str, unit: str = "m", seed: int = 27) -> dict:
    """Start speed per doubling of the odds, split in two: the part the situation gives and the part this opponent's habit adds.
    The formation is held fixed, so a slower start against pistol or under center counts for neither."""
    e = d[(d.y == 1) & (d.fake == 0) & (d.season_type == season_type)].dropna(subset=["s10"]).merge(q[["game_id", "play_id", "p", "habit", "team", "form"]], on=["game_id", "play_id"])
    e = e.assign(situation=doublings(e.p.clip(.02, .98)), opponent=doublings((e.p + e.habit).clip(.02, .98)) - doublings(e.p.clip(.02, .98))).sort_values(["m", "game_id", "play_id"])
    names = ["situation", "opponent"]
    form = pd.get_dummies(e.form, drop_first=True, dtype=float)
    a = pd.concat([e[names + ["s10"]], form], axis=1); a = a - a.groupby([e.m, e.game_id]).transform("mean")
    f, v = a[form.columns].to_numpy(), a[names + ["s10"]].to_numpy()
    a = pd.DataFrame(v - f @ np.linalg.lstsq(f, v, rcond=None)[0], columns=names + ["s10"], index=e.index)
    k, u = pd.factorize(e[unit], sort=True)
    x, y = a[names].to_numpy(), a.s10.to_numpy()
    xx, xy = np.zeros((len(u), 2, 2)), np.zeros((len(u), 2))
    np.add.at(xx, k, x[:, :, None] * x[:, None, :]); np.add.at(xy, k, x * y[:, None])
    fit = lambda i: np.linalg.solve(xx[i].sum(0), xy[i].sum(0))
    rng = np.random.default_rng(seed)
    b, est = np.array([fit(rng.integers(0, len(u), len(u))) for _ in range(t.DRAWS)]), fit(np.arange(len(u)))
    row = lambda v, draws: {"est": round(float(v), 3), "range90": np.quantile(draws, [.05, .95]).round(3).tolist()}
    return {"rushes": len(e), {"m": "men", "team": "offenses"}[unit]: len(u), "situation": row(est[0], b[:, 0]), "opponent": row(est[1], b[:, 1]), "difference": row(est[0] - est[1], b[:, 0] - b[:, 1])}


def page(o: pd.DataFrame, season: int, off: str, week: int) -> pd.DataFrame:
    """What a staff would print before the game: this offense against anyone else in the same spots, from the weeks before."""
    a = o[(o.season_type == "REG") & (o.season == season) & (o.off == off)]
    g = a[a.week < week].groupby(LOOK).agg(snaps=("y", "size"), others=("p", "mean"), passes=("y", "sum"), gap=("gap", "sum")).reset_index()
    g = g.assign(passed=g.passes / g.snaps, habit=g.gap / (g.snaps + FULL_TRUST)).assign(plan=lambda v: v.others + v.habit)
    then = a[a.week == week].groupby(LOOK).agg(snaps_then=("y", "size"), passes_then=("y", "sum")).reset_index()
    return g.merge(then, on=LOOK, how="left").sort_values("snaps", ascending=False).drop(columns="gap")


def printed(q: pd.DataFrame) -> pd.DataFrame:
    """One row per offense, week and look it used: snaps, passes, and four forecasts made before the game: the situation, the page, one number for the whole offense, and the plain tendency sheet."""
    g = q.assign(both=(q.p + q.habit).clip(.01, .99)).groupby(["season", "off", "week"] + LOOK).agg(n=("y", "size"), y=("y", "sum"), p=("p", "sum"), var=("p", lambda v: float((v * (1 - v)).sum())),
                 both=("both", "sum"), var_both=("both", lambda v: float((v * (1 - v)).sum())), habit=("habit", "first"), seen=("seen", "first"), rate=("rate", "first"), lean=("lean", "first")).reset_index()
    return g[g.seen >= LEAST].assign(said=lambda v: v.p + v.n * v.habit, tendency=lambda v: v.n * v.rate, single=lambda v: v.p + v.n * v.lean)


def record(q: pd.DataFrame, seed: int = 27) -> dict:
    """Print the page for every offense and week. How often does it land closer to the passes then called than the situation alone, than one number per offense, or than a plain tendency sheet?"""
    g = printed(q); rng = np.random.default_rng(seed); by = ["season", "off", "week"]
    week = lambda v: v.groupby(by)[["n", "y", "p", "said", "tendency", "single", "var", "both", "var_both"]].sum()
    miss = lambda w, x: (w.y - w[x]).abs()
    share = lambda b: round(100 * float((b > 0).mean()))

    def spread(b: pd.Series) -> list[int]:
        k, u = pd.factorize(b.index.get_level_values(0).astype(str) + b.index.get_level_values(1))
        won, all_ = np.bincount(k, b > 0), np.bincount(k); i = rng.integers(0, len(u), (t.DRAWS, len(u)))
        return [round(100 * float(v)) for v in np.quantile(won[i].sum(1) / all_[i].sum(1), [.05, .95])]

    def yardstick(w: pd.DataFrame, mean: str, var: str) -> int:
        """If calls really followed this forecast, how often would the page win? Passes per week drawn around it."""
        y = np.round(w[mean].to_numpy() + np.sqrt(w[var].to_numpy()) * rng.standard_normal((REPLAYS, len(w)))).clip(0, w.n.to_numpy())
        return round(100 * float((np.abs(y - w.p.to_numpy()) > np.abs(y - w.said.to_numpy())).mean()))

    w, every = week(g[g.habit.abs() >= CLEAR]), week(g)
    b, s, a = miss(w, "p") - miss(w, "said"), miss(w, "tendency") - miss(w, "said"), miss(every, "tendency") - miss(every, "said")
    c = miss(w, "single") - miss(w, "said")
    return {"pages with a clear habit used that week": len(b), "page closer": int((b > 0).sum()), "%": share(b), "range90, offenses resampled": spread(b), "by season": {str(y): {"weeks": len(v), "%": share(v)} for y, v in b.groupby("season")},
            "snaps a week": round(float(w.n.mean()), 1), "average miss, passes": {x: round(float(miss(w, k).mean()), 2) for x, k in (("situation", "p"), ("page", "said"), ("tendency sheet", "tendency"))},
            "if habits were only noise, %": yardstick(w, "p", "var"), "if every habit were exactly true, %": yardstick(w, "both", "var_both"),
            "closer than the tendency sheet, %": share(s), "the same on every look seen 15 times": {"weeks": len(a), "%": share(a), "range90": spread(a), "average miss, passes": {"page": round(float(miss(every, "said").mean()), 2), "tendency sheet": round(float(miss(every, "tendency").mean()), 2)}},
            "against one number per offense": {"page closer, %": share(c), "range90": spread(c), "average miss, passes": round(float(miss(w, "single").mean()), 2)}}


def forward(o: pd.DataFrame) -> dict:
    """The strictest version: for each season, the chance of a pass comes from a model that saw only the seasons before it."""
    x, y = np.hstack([o[own_games.FEATURES].to_numpy(float), pd.get_dummies(o.form, dtype=float).to_numpy()]), o.y.to_numpy()
    out = {}
    for season in sorted(o.season.unique())[1:]:
        past, now = (o.season < season).to_numpy(), (o.season == season).to_numpy()
        p = own_games.model().fit(x[past], y[past]).predict_proba(x[now])[:, 1].clip(.005, .995)
        g = from_earlier_weeks(o[now].assign(p=p, gap=y[now] - p)); r = record(g)
        out[str(season)] = {"lasts": slope(g.habit, g.gap, g.team), "weeks": r["pages with a clear habit used that week"], "page closer, %": r["%"]}
    return out


def two_examples(o: pd.DataFrame, season: int, week: int, least: int = 100) -> list[dict]:
    """The examples in the writeup, picked by rule: before this week, the strongest habit toward the run and toward the pass seen on 100 snaps or more."""
    every = pd.concat([page(o, season, off, week).assign(off=off) for off in sorted(o[o.season == season].off.unique())], ignore_index=True)
    every = every[every.snaps >= least].sort_values("habit")
    return every.iloc[[0, -1]].round(4).to_dict("records")


def loudest(o: pd.DataFrame, season: int) -> pd.DataFrame:
    """The strongest habit each offense showed over a whole regular season."""
    every = pd.concat([page(o, season, off, 99).assign(off=off) for off in sorted(o[o.season == season].off.unique())], ignore_index=True)
    return every.loc[every.habit.abs().groupby(every.off).idxmax()]


def draw(reg: list[dict], post: list[dict], u: dict) -> None:
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(10, 5.2), width_ratios=[1.25, 1]); fig.subplots_adjust(left=.085, right=.965, top=.72, bottom=.14, wspace=.3)
    ax.plot([-22, 24], [-22, 24], color=F.IDLE, lw=1.5, zorder=1); ax.axhline(0, color=F.HAIR, lw=1, zorder=0); ax.axvline(0, color=F.HAIR, lw=1, zorder=0)
    ax.scatter([100 * s["predicted"] for s in reg], [100 * s["came"] for s in reg], s=85, color=F.EDGE, edgecolor="white", lw=1.5, zorder=3, label="Next regular-season game")
    ax.scatter([100 * s["predicted"] for s in post], [100 * s["came"] for s in post], s=85, facecolor="white", edgecolor=F.INK, lw=1.8, zorder=4, label="Playoffs")
    ax.set_xlim(-22, 24); ax.set_ylim(-22, 24); ticks = [-20, -10, 0, 10, 20]; ax.set_xticks(ticks, [f"{v:+d}" if v else "0" for v in ticks]); ax.set_yticks(ticks, [f"{v:+d}" if v else "0" for v in ticks])
    ax.set_xlabel("What earlier games said (points of pass chance)"); ax.set_ylabel("What the offense then did"); ax.spines[["left", "bottom"]].set_visible(False); ax.legend(frameon=False, loc="upper left", fontsize=10.5, handletextpad=.2, borderaxespad=0)
    ax.set_title("The habit is real: it is there next week", loc="left", size=12, weight="bold", color=F.INK, pad=10)
    for y, (k, name) in zip((1, 0), (("situation", "The down, distance and score"), ("opponent", "What this opponent likes"))):
        r = u[k]; bx.hlines(y, *r["range90"], color=F.EDGE, lw=2.4, alpha=.6); bx.scatter(r["est"], y, s=110, color=F.EDGE, edgecolor="white", lw=1.5, zorder=3)
        bx.text(-.07, y + .24, name, size=11, color=F.INK, va="center", bbox=dict(facecolor="white", edgecolor="none", pad=2)); bx.text(r["range90"][1] + .006, y, f"{round(r['est'], 2) + 0:.2f}", va="center", size=11, weight="bold")
    bx.axvline(0, color=F.SOFT, lw=1.2); bx.set_xlim(-.075, .195); bx.set_ylim(-.5, 1.6); bx.set_yticks([]); bx.set_xticks([-.05, 0, .05, .1, .15]); bx.xaxis.grid(True, color=F.HAIR); bx.set_axisbelow(True); bx.spines[["left", "bottom"]].set_visible(False)
    bx.set_xlabel("Extra start speed per doubling (yd/s)"); bx.set_title("What a rusher starts on", loc="left", size=12, weight="bold", color=F.INK, pad=10)
    F.heading(fig, "Offenses keep their habits. Edge rushers show no sign of using them.", "A habit is how much more or less often a team passes than others would in the same spot and formation. Left: habits from earlier games\nagainst the next game, grouped by size; on the line means as predicted. Right: what moves the same man's start on real passes, with 90% ranges.")
    F.save(fig, "6_habits")


def main() -> None:
    o = snaps(); reg = o[o.season_type == "REG"]
    q = from_earlier_weeks(reg)
    whole = reg.groupby(KEY).gap.agg(["sum", "size"]).reset_index(); whole = whole.assign(habit=whole["sum"] / (whole["size"] + FULL_TRUST))
    post = o[o.season_type == "POST"].merge(whole[KEY + ["habit"]], on=KEY, how="left").fillna({"habit": 0}).sort_values(["game_id", "play_id"], ignore_index=True)
    d = F.table(); edge, tackle = d[(d.grp == "edge") & (d["al"] == "EDGE")], d[d.grp == "tackle"]
    use = used(q, edge, "REG")
    example = page(o, **EXAMPLE)
    loud = loudest(o, EXAMPLE["season"])
    first = d[(d.grp == "edge") & (d.season_type == "REG") & (d.y == 1)].merge(o[["game_id", "play_id", "down", "ytg", "form"]], on=["game_id", "play_id"]).query("down == 1 and ytg >= 10 and form == 'under center'")
    bins, wide = [-1, -.15, -.1, -.05, .05, .1, .15, 1], [-1, -.1, -.05, .05, .1, 1]
    out = {"does it last": lasts(q, post), "page against the situation alone": record(q), "odds from earlier seasons only": forward(reg), "steps": {"next game": steps(q, bins), "playoffs": steps(post, wide)}, "do rushers use it": {"edge rushers": use, "edge rushers, offenses resampled": used(q, edge, "REG", "team"), "fake handoffs kept in": used(q, edge.assign(fake=0), "REG"), "half a second after the snap": used(q, edge.assign(s10=edge.s5), "REG"),
           **{f"{y} only": used(q[q.season == y], edge, "REG") for y in sorted(q.season.unique())}, "tackles": used(q, tackle, "REG"), "edge rushers, playoffs": used(post, edge, "POST"), "shotgun only": used(q[q.form == "shotgun"], edge, "REG")},
           "under-center first-down passes that were play fakes, %": round(100 * float(first.fake.mean())), "example": EXAMPLE | {"snaps": int(example.snaps.sum()), "rows": example.round(5).to_dict("records")}, "the two examples": two_examples(o, EXAMPLE["season"], EXAMPLE["week"]), "loudest habit, 2025": loud.round(4).to_dict("records")}
    clear = q[q.habit.abs() >= CLEAR]
    moved = float((doublings((clear.p + clear.habit).clip(.02, .98)) - doublings(clear.p.clip(.02, .98))).abs().mean())
    out["a clear habit moves the odds by, doublings"] = round(moved, 2)
    out["worth, if he started on it as he does on the situation, yd/s"] = round(moved * use["situation"]["est"], 3)
    out["clear habits that lean to the run, % of snaps"] = round(100 * float((clear.habit < 0).mean()))
    draw(out["steps"]["next game"], out["steps"]["playoffs"], use)
    with open("results/habits.json", "w") as f:
        json.dump(out, f, indent=1)
    for part in ("does it last", "page against the situation alone", "odds from earlier seasons only", "do rushers use it"):
        print(part); [print("  ", k, v) for k, v in out[part].items()]
    print({k: v for k, v in out.items() if not isinstance(v, (dict, list))})
    print("steps", pd.DataFrame(out["steps"]["next game"]).round(3).to_string(), pd.DataFrame(out["steps"]["playoffs"]).round(3).to_string(), sep="\n")
    print(f"\n{EXAMPLE}\n", example.round(2).head(10).to_string(index=False)); print("\nEvery offense's loudest habit, 2025\n", loud.sort_values("habit")[["off", *LOOK, "snaps", "others", "passed", "plan"]].round(2).to_string(index=False))


if __name__ == "__main__":
    main()
