"""Build the slides as one file. Numbers come from results/, pictures from figures/. Run from the project root."""
import base64
import json
from pathlib import Path


def read(name: str) -> dict:
    return json.loads(Path(f"results/{name}.json").read_text(encoding="utf8"))


def packed(path: str) -> str:
    return base64.b64encode(Path(path).read_bytes()).decode()


def picture(name: str, alt: str) -> str:
    kind = name.rsplit(".", 1)[1]
    return f'<figure><img alt="{alt}" src="data:image/{kind};base64,{packed(f"figures/{name}")}"></figure>'


def slide(title: str, body: str, right: str) -> str:
    return f'<section class="slide"><div><h2>{title}</h2>{"".join(f"<p>{p}</p>" for p in body.split("|"))}</div>{right}</section>'


race, price, habits, own = read("race"), read("price"), read("habits"), read("own_regular")
new, pair, checks = read("own_unseen"), read("long_third")["opening pair"], read("checks")["regular season"]["real passes"]
men, ahead, inches = race["men"], race["ahead after 1.5 s"], race["lead after 1.5 s, inches"]
P, page, use = price["headline"], habits["page against the situation alone"], habits["do rushers use it"]["edge rushers"]
one, X, step = price["one change at a time"], habits["the two examples"][0], checks["all"]["est"]
off = "".join(f"<td>{step * i:.2f}</td>" for i in range(4)).replace("0.00", "0")
table = f'<table><tr><th>Chance of a pass</th><th>50%</th><th>67%</th><th>80%</th><th>89% or more</th></tr><tr><th>Take off, yards per second</th>{off}</tr></table>'

slides = "".join([
    slide("Same man, same game, same look", f"{pair['man']} against Buffalo, 1st and 10 from shotgun. On a coin-flip down he is moving at <b>{pair['coin flip']['speed after 1.0 s']:.2f}</b> yards per second one second after the snap.|Late in the game, when a pass is near sure: <b>{pair['near sure']['speed after 1.0 s']:.2f}</b>.|How much of a fast start is legs, and how much is knowing?", picture("1_men.png", "Every edge rusher's speed after one second, on coin-flip downs and on near-sure passes")),
    slide(f"{ahead} of {men} men get further when they know", f"Each man races himself. Open dot: a pass was a coin flip. Yellow dot: a pass was near sure.|After a second and a half the lead is {inches:.0f} inches on average.", picture("0_race.gif", "Animated race of 25 edge rushers, each against himself")),
    slide("It repeated in games we had not used", f"Each doubling of the odds of a pass adds <b>{own['edge pass']['est']:.3f}</b> yards per second to his start.|In preseason and playoff games, run once after the code was fixed: <b>{new['edge pass']['est']:.3f}</b>.|On runs the signal is thin, so nothing rests on runs.", picture("2_knowing.png", "Gains per doubling for edge rushers and tackles, regular season and test")),
    slide(f"Worth {P['price']:.2f} yards per second at the Combine", f"Men with a higher tracked top speed in the 40 start faster in regular-season games. That line turns the head start into Combine speed.|90% range {P['lo']:.2f} to {P['hi']:.2f}.", picture("3_price.png", "Combine top speed against speed one second after the snap")),
    slide("The blockers decide the price", f"Tackles move quicker on likely passes too, and we take that away. Take nothing away and the price is {one['raw']['price']:.2f}. Take it away as a share of speed and nothing is left.|The head start itself does not depend on them.", picture("4_choices.png", "The price when one choice changes")),
    slide("What rushers leave behind: the opponent", f"Offenses keep their habits from game to game. Rushers show no sign of using them.|A doubling from the situation adds {use['situation']['est']:.2f}. A doubling from this opponent's habit adds {use['opponent']['est']:.2f}.", picture("6_habits.png", "Habits last, and rushers show no sign of using them")),
    slide("On Tuesday: one page per opponent", f"Carolina, 1st and 10 from under center. Others would pass {100 * X['others']:.0f}% of the time. Plan for <b>{100 * X['plan']:.0f}%</b>.|Over {page['pages with a clear habit used that week']} team-weeks the page landed closer than the situation alone <b>{page['%']}%</b> of the time. Pure noise would give {page['if habits were only noise, %']}%.|One number per offense does nearly as well on the count. The page adds which looks to play as run, and which as pass.", picture("7_opponent_page.gif", "The opponent page for Carolina")),
    slide("For the scout: check the down first", "Before crediting a fast start to the man, take this much off his speed one second after the snap.|For single plays and short tapes. Over 100 rushes or more it hardly changes the order.", f"<figure>{table}</figure>"),
])
SPAN = 5.0  # yards across the title field
curve = race["yards upfield each tenth"]
end = {k: 100 * curve[k][-1] / SPAN for k in curve}
frames = "".join("@keyframes " + n + "{" + "".join(f"{100 * i / (len(curve[k]) - 1):.1f}%{{left:{100 * y / SPAN:.2f}%}}" for i, y in enumerate(curve[k])) + "}" for n, k in (("guess", "coin flip"), ("know", "near sure")))
parts = {"F500": packed("game/vendor/saira-semi-condensed-latin-500-normal.woff2"), "F700": packed("game/vendor/saira-semi-condensed-latin-700-normal.woff2"), "RUN": frames, "G_END": f"{end['coin flip']:.1f}", "K_END": f"{end['near sure']:.1f}", "SLIDES": slides}
html = Path("deck/template.html").read_text(encoding="utf8")
for key, value in parts.items():
    html = html.replace("{{" + key + "}}", value)
if "{{" in html:
    raise ValueError("a slot was left empty")
Path("deck/head-start.html").write_text(html, encoding="utf8", newline="\n")
print(f"{len(html) / 1e6:.1f} MB, {html.count('<section')} slides")
