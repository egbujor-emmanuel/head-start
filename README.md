# Head Start

**The same pass rusher starts faster when he can see a pass coming. We measure that head start, price it in Combine speed, and show one that rushers still leave behind.**

[![Tests](https://github.com/egbujor-emmanuel/head-start/actions/workflows/tests.yml/badge.svg)](https://github.com/egbujor-emmanuel/head-start/actions/workflows/tests.yml)
[![Licence: MIT](https://img.shields.io/badge/licence-MIT-blue.svg)](LICENSE)
[![Python 3.11](https://img.shields.io/badge/python-3.11-blue.svg)](requirements.txt)

An entry to the NFL Big Data Bowl 2027, Open Track.

[Play the ten-second game](https://head-start-snap.pages.dev) | [Watch the film (2:33)](https://youtu.be/RTJXla8Xn8g) | [Read the entry](writeup/WRITEUP.md) | [Run the notebook on Kaggle](https://www.kaggle.com/code/emmanuelegbujor/head-start-what-knowing-a-pass-is-coming-is-worth)

**Contents:** [Try it first](#try-it-first) | [For judges](#for-judges) | [What we found](#what-we-found) | [How it works](#how-it-works) | [Rebuild every number](#rebuild-every-number) | [What is in here](#what-is-in-here) | [Data and licence](#data-and-licence)

![Animated race with one lane per edge rusher. An open dot shows him on coin-flip downs, a yellow dot on near-sure passes. After 1.5 seconds yellow leads in 24 of 25 lanes and one is level.](figures/0_race.gif)

*Every man here races himself, and every play is a real pass. Open dot: a pass was a coin flip. Yellow dot: a pass was near sure.*

## Try it first

**In ten seconds, with nothing to install.** Open [head-start-snap.pages.dev](https://head-start-snap.pages.dev) and play six snaps. Half the time you guess, half the time you know what is coming. Then you race yourself.

**Check our work, with no contest data.** The tests plant known answers in made-up games and check that the code finds them. The last command compares every number in the entry with the result file it comes from. Use Python 3.11.

```
git clone https://github.com/egbujor-emmanuel/head-start.git
cd head-start
python -m pip install -r requirements.txt
python -m pytest tests
python -m headstart.check_entry
```

You should see 30 passed and 2 skipped, then "problems 0". The two skipped tests need the contest files and run once you add them.

**Run the website on your own machine.** You need Node.js.

```
cd site
npm install
npm run dev
```

## For judges

Five minutes, in this order:

| Time | Do this | It shows |
|---|---|---|
| 0:00 | [Play six snaps](https://head-start-snap.pages.dev) | What knowing is worth to you |
| 1:00 | [Watch the film](https://youtu.be/RTJXla8Xn8g) | The problem, how we solved it and who uses it |
| 3:30 | [Pick an opponent](https://head-start-snap.pages.dev) lower on the same page | What a line coach opens on Tuesday |
| 4:00 | [Open the notebook](https://www.kaggle.com/code/emmanuelegbujor/head-start-what-knowing-a-pass-is-coming-is-worth) | Every number and chart, rebuilt from the contest files |

| What is scored | Where to look |
|---|---|
| Combine sensor data linked to NFL games | [`price.py`](headstart/price.py), [`price.json`](results/price.json) and the chart in [How it works](#how-it-works) |
| Football | [The opponent page](headstart/habits.py), [the call sheet](figures/5_call_sheet.png) and [the questions a line coach would ask](headstart/checks.py) |
| Data science | [The locked test plan](PLAN_UNSEEN.md), [every way of counting the price](figures/4_choices.png) and [tests with planted answers](tests/) |
| Writeup | [The entry](writeup/WRITEUP.md) |
| Visuals | [The race](figures/0_race.gif), [the opponent page](figures/7_opponent_page.gif) and [the live site](https://head-start-snap.pages.dev) |

## What we found

| Question | Answer |
|---|---|
| Does knowing make the same man faster? | All 25 men with enough rushes of both kinds were faster one second after the snap when a pass was near sure, by 0.37 yards per second on average |
| How far ahead does it put him? | 10 inches after one second, 16 inches after a second and a half |
| Does it repeat in games we had not used? | On real passes, yes: 0.118 yards per second for each doubling of the odds, then 0.126 in preseason and playoff games. The plan was [locked first](PLAN_UNSEEN.md) |
| What is it worth? | 0.33 yards per second of tracked Combine top speed (90% range 0.13 to 0.57), a regular-season estimate |
| What do rushers leave behind? | Offenses keep their habits from game to game, and rushers show no sign of using them |
| Can a coach use that? | One page per opponent. Over 950 team-weeks with a clear habit, it came closer to the real number of passes than the situation alone 59% of the time. One number per offense does nearly as well on the count; the page shows which looks to play as run and which as pass |

![Opponent page for Carolina. On 1st and 10 from under center it gives a pass 22%, against 33% for others. Then the real snaps land.](figures/7_opponent_page.gif)

## How it works

```mermaid
flowchart LR
    A["Contest files: 10 Hz tracking and play records"] --> B["Odds: how likely a pass looked before the snap"]
    C["Combine: sensor top speed in the 40"] --> E
    B --> D["Race: each man against himself in the same game"]
    D --> E["Price: what knowing is worth in Combine speed"]
    D --> T["Locked test: preseason and playoff games"]
    B --> F["Habits: what each offense does more than others"]
    F --> G["Opponent page for the coach"]
    E --> H["Call sheet and scout table"]
```

1. **Odds.** Gradient-boosted trees estimate the chance of a pass from what anyone can see before the snap. No game helps to estimate its own.
2. **Race.** Each man is compared with himself in the same game, on likely and unlikely passes.
3. **Price.** Tackles know the play, so what they gain is taken away. The rest is turned into the Combine speed that would give the same start.
4. **Page.** Each offense's habits come from its earlier games only, and are then checked against its next game.

![Scatter plot of 31 edge rushers, tracked Combine top speed against speed one second after the snap. The line rises: 0.12 of extra start equals 0.33 of Combine speed.](figures/3_price.png)

*The link between the two worlds: each dot is one edge rusher, his tracked top speed at the Combine against his start in regular-season games.*

**Built with** Python, DuckDB, pandas and scikit-learn for the study, matplotlib for the charts, and React, TypeScript, three.js and GSAP for the site.

## Rebuild every number

Download the files from the [competition page](https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/data), then run these from the top folder, in this order. Put your own folder in the first line.

```
python -m headstart.unpack "path/to/the/contest/csv/files"
python -m headstart.own_games
python -m headstart.test_unseen regular
python -m headstart.test_unseen unseen
python -m headstart.price
python -m headstart.figures
python -m headstart.checks
python -m headstart.race
python -m headstart.sheet
python -m headstart.habits
python -m headstart.build_page
python -m headstart.tuesday
python -m headstart.long_third
python -m headstart.value
python -m headstart.build_game
```

Numbers land in `results/` and charts in `figures/`. The notebook runs the same files in the same order on Kaggle.

## What is in here

| Folder | What it holds |
|---|---|
| `headstart/` | The study, one file per question. `price.py` sets the price, `race.py` the race, `habits.py` the opponent habits |
| `tests/` | Tests with planted answers |
| `results/` | Every number in the entry |
| `figures/` | Every chart in the entry |
| `writeup/`, `notebook/` | The entry's text and its notebook |
| `site/` | The website: React, TypeScript and three.js |
| `game/` | The one-file game and opponent page used in the notebook |
| `video/`, `deck/` | The film's code and script, and the slides |

## Data and licence

Our code and text are under the [MIT licence](LICENSE). These parts belong to others and keep their own terms:

| Part | Terms |
|---|---|
| Contest data | Belongs to the NFL, CC BY-NC 4.0. It is not in this repository; get it from the [competition page](https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/data) |
| Opponent counts on the site, `site/public/opponents.json` | CC BY-SA 4.0. Counted from public play-by-play by [nflverse](https://github.com/nflverse/nflverse-data), with charting by FTN Data |
| Saira typeface | [SIL Open Font License 1.1](game/vendor/FONT_LICENSE) |
| GSAP, `game/vendor/gsap.min.js` | [GSAP standard licence](https://gsap.com/standard-license) |

Made by [Emmanuel Egbujor](https://github.com/egbujor-emmanuel). This project is not connected to the NFL.
