"""Every number in the entry, next to the result file it comes from.  python -m headstart.check_entry

It reads only results/ and the writeup, so it needs no contest data. It stops with an error if one number does not match."""

from __future__ import annotations

import json
import re
import sys

R = lambda n: json.load(open(f"results/{n}.json", encoding="utf-8"))
reg, new, price, race, men, val, lt, cs = (R(n) for n in ("own_regular", "own_unseen", "price", "race", "men", "value", "long_third", "call_sheet"))
s = open("writeup/WRITEUP.md", encoding="utf8").read()
H = price["headline"]
raw = price["one change at a time"]["raw"]
o = lt["opening pair"]
g = lt["third and 10+ against shorter"]["regular season"]
c = lambda d, t, f="shotgun": next(x for x in cs if (x["down"], x["to go"], x["from"]) == (d, t, f))
ck = R("checks")
A, B = ck["regular season"], ck["preseason and playoffs"]
P = A["real passes"]
one = price["one change at a time"]
cl = ck["Combine numbers against game starts"]
am = R("habits")["page against the situation alone"]["average miss, passes"]
hb = R("habits")
la = hb["does it last"]
U = hb["do rushers use it"]
us = U["edge rushers"]
rec = hb["page against the situation alone"]
X, Y = hb["the two examples"]
sw = one["stopwatch 40 time"]
ppr = val["regular season"]["points per yd/s"]
jp = val["regular season"]["points on the full jump"]
sc = ck["a season of rushes after the scout's correction"]
k3 = "odds know the exact formation, and it is held fixed"
r2 = lambda v, n=2: f"{round(v, n) + 0:.{n}f}"
pc = lambda v: f"{100 * v:.0f}%"
rg = lambda v, n=2: f"{r2(v[0], n)} to {r2(v[1], n)}"
assert one["as a share of speed"]["lo"] < 0 < one["as a share of speed"]["hi"] and one["preseason and playoffs"]["link_sure"] < 0.95
assert min(v["range90"][0] for v in la["by season"].values()) > 0.5 and all(la[k]["range90"][0] < 1.05 < la[k]["range90"][1] + 0.1 for k in ("ahead", "behind"))
assert (
    U["2025 only"]["difference"]["range90"][0] > 0
    and all(U[f"{y} only"]["difference"]["range90"][0] <= 0 for y in (2023, 2024))
    and us["difference"]["range90"][0] > 0
)
assert o["man"] == "Tavius Robinson" and o["formation"] == "shotgun" and o["receivers"] == "3x1"
solo = rec["against one number per offense"]
public = json.load(open("site/src/data/opponents.json", encoding="utf-8"))  # the website's own counts, from public play-by-play
then = next(w for w in public["teams"]["DEN"]["looks"]["1|10+|shotgun"] if w[0] == 18)
third = {k: v["yards per second"] for k, v in lt["third and 10+ against shorter"].items()}
assert all(third[k]["range90"][1] < 0 for k in ("regular season", "preseason and playoffs")) and third["2024"]["range90"][1] > 0
want = [
    ("flip", o, f"moving at {r2(o['coin flip']['speed after 1.0 s'])} yards"),
    ("sure", o, f"moving at {r2(o['near sure']['speed after 1.0 s'])}."),
    ("men", men, f"All {men['men']} men"),
    ("gain", men, f"by {r2(men['mean gain'])} yards per second on average"),
    ("ahead", race["ahead after 1.5 s"], f"leads in {race['ahead after 1.5 s']} of {race['men']} lanes"),
    ("9in", race["lead after 1.0 s, inches"], f"{race['lead after 1.0 s, inches']:.0f} inches"),
    ("16in", race["lead after 1.5 s, inches"], "16 inches"),
    ("sooner", race["head start in seconds, to the spot he reaches in 1.0 s when guessing"], "0.07 seconds"),
    ("all", P["all"], f"Overall it is {r2(P['all']['est'])}"),
    ("down held", P["down and distance held fixed"], f"With down and distance held fixed it is {r2(P['down and distance held fixed']['est'])}"),
    ("by down", 0, f"first down ({r2(P['1st down from shotgun']['est'])}) and weakest on third ({r2(P['3rd down from shotgun']['est'])})"),
    ("form", P[k3], f"held fixed, it is {r2(P[k3]['est'])}"),
    ("width", P["ball position known"], f"from {r2(P['ball position known']['est'])} to {r2(P['ball position known, width held fixed']['est'])}"),
    ("center tracked", P["ball position known"]["rows"] / P["all"]["rows"], "one rush in ten"),
    ("hurry", P["no hurry-up"]["est"], "still 0.12"),
    ("getoff", P["league get-off time, seconds"]["est"], "0.02 seconds"),
    ("passes", 0, f"{reg['edge pass']['est']:.3f}, then {new['edge pass']['est']:.3f}"),
    ("runs", 0, f"{reg['edge run']['est']:.3f}, then {new['edge run']['est']:.3f}"),
    ("gap runs", 0, f"{new['edge minus tackle, run']['est']:+.3f}, 90% range {rg(new['edge minus tackle, run']['range90'], 3)}"),
    ("raw", 0, f"adds {r2(one['raw']['speed'])} yards"),
    ("net", 0, f"the rest: {H['speed']:.3f}"),
    ("price", 0, f"{r2(H['price'])} yards per second of Combine top speed** (90% range {r2(H['lo'])} to {r2(H['hi'])}"),
    ("40", 0, f"about {r2(sw['price'])} seconds of 40 time"),
    (
        "choices",
        0,
        f"give {r2(one['listed DE or OLB']['price'])}, all games {r2(one['all games']['price'])}, tackles not subtracted {r2(one['raw']['price'])}, tackles subtracted as a share of speed {r2(one['as a share of speed']['price'])}",
    ),
    (
        "links",
        0,
        f"top speed (r = {r2(cl['sensor_top']['r'])}), the stopwatch 40 ({r2(cl['forty']['r'])}) and the broad jump ({r2(cl['broad_jump']['r'])}). Sensor speed one second into the 40 shows none ({r2(cl['sensor_one_second']['r'])})",
    ),
    ("new link", 0, f"r = {one['preseason and playoffs']['r']:.2f}, {one['preseason and playoffs']['men']} men"),
    ("doubled", H["price"] / one["listed DE or OLB"]["price"], "doubled the price"),
    (
        "sheet",
        (c(1, "10+"), c(1, "10+", "pistol"), c(1, "10+", "under center")),
        f"gives {c(1, '10+')['inches']:.0f} from shotgun, but is {-c(1, '10+', 'pistol')['inches']:.0f} behind from pistol and {-c(1, '10+', 'under center')['inches']:.0f} behind",
    ),
    ("rows", len(cs), "thirteen situations"),
    (
        "67/71",
        0,
        f"on 3rd and 1 to 3 ({pc(c(3, '1 to 3')['chance'])}) as on 1st and 10 ({pc(c(1, '10+')['chance'])}), yet he gains {c(3, '1 to 3')['inches']:.0f} inches on the first and {c(1, '10+')['inches']:.0f} on the second",
    ),
    ("lasts", 0, f"{la['next game']['est']} times what we predicted (90% range {rg(la['next game']['range90'])})"),
    ("use", 0, f"adds {r2(us['opponent']['est'])} ({rg(us['opponent']['range90'])})"),
    ("use2", 0, f"situation adds {r2(us['situation']['est'])} yards"),
    ("use playoffs", 0, f"({r2(U['edge rushers, playoffs']['opponent']['est'])}, range {rg([v for v in U['edge rushers, playoffs']['opponent']['range90']])})"),
    ("car", X, f"pass {pc(X['others'])} of the time. Carolina had called {X['passes']} passes in {X['snaps']}. *Plan for {pc(X['plan'])}.*"),
    ("den", Y, f"pass {pc(Y['others'])}. Denver had called {Y['passes']} in {Y['snaps']}. *Plan for {pc(Y['plan'])}.*"),
    ("then", 0, f"Carolina passed on {X['passes_then']:.0f} of {X['snaps_then']:.0f}, and Denver on {Y['passes_then']:.0f} of {Y['snaps_then']:.0f}"),
    ("weeks", 0, f"In {rec['pages with a clear habit used that week']} team-weeks"),
    ("%", 0, f"{rec['%']}% of the time ({rec['range90, offenses resampled'][0]} to {rec['range90, offenses resampled'][1]})"),
    ("noise", 0, f"noise would give {rec['if habits were only noise, %']}%"),
    ("miss", 0, f"miss was {r2(am['page'])} passes, against {r2(am['situation'])} for the situation alone and {r2(am['tendency sheet'])} for"),
    ("one number", 0, f"misses by {r2(solo['average miss, passes'])}, and the page beats it only {solo['page closer, %']}% of the time ({solo['range90'][0]} to {solo['range90'][1]})"),
    ("public counts", 0, f"counts that Denver game as {then[2]} of {then[1]}.)"),
    ("public weeks", 0, f"or {public['proof']['closer']}% on the site's public counts"),
    ("fifth", la["share of snaps where the habit moves the chance by 5 points"], "One snap in five"),
    ("half", hb["clear habits that lean to the run, % of snaps"], "half of those point to the run"),
    ("inch", hb["worth, if he started on it as he does on the situation, yd/s"] * race["lead after 1.0 s, inches"] / men["mean gain"], "about one per snap"),
    ("fakes", 0, f"{hb['under-center first-down passes that were play fakes, %']}% of first-down"),
    ("scout", sc, "hardly changes the order"),
    (
        "jump",
        0,
        f"with {jp['est']} more pressures per 100 rushes ({jp['range90'][0]} to {jp['range90'][1]}), on a base of {val['regular season']['pressure rate']:.0f}",
    ),
    ("table", 0, "| 0 | " + " | ".join(r2(P["all"]["est"] * i) for i in (1, 2, 3)) + " |"),
    (
        "1.5",
        0,
        f"a start {r2(one['raw']['speed'])} faster goes with about {ppr['est'] * one['raw']['speed']:.1f} more ({ppr['range90'][0] * one['raw']['speed']:.1f} to {ppr['range90'][1] * one['raw']['speed']:.1f})",
    ),
    ("rushes", val["regular season"]["rushes"], f"{val['regular season']['rushes']:,} real pass rushes from the edge by {P['all']['men']} men"),
]
bad = 0
for n, v, t in want:
    ok = t in s
    bad += not ok
    print("ok " if ok else "MISSING", n, v, "->", t)
print(
    "words",
    len(re.sub(r"!\[.*?\]\(.*?\)", "", s).split()),
    "with captions",
    len(s.split()),
    "| figures",
    s.count("!["),
    "tables",
    s.count("\n|---"),
    "| problems",
    bad,
)
if bad:
    sys.exit(1)
