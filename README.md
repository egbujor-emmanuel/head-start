# Head Start

**The same pass rusher starts faster when he can see a pass coming. We measure that head start, price it in Combine speed, and show one that rushers still leave behind.**

An entry to the NFL Big Data Bowl 2027, Open Track.

[Play the ten-second game](https://head-start-snap.pages.dev) | [Watch the film (2:33)](https://youtu.be/RTJXla8Xn8g) | [Read the entry](writeup/WRITEUP.md) | [Open the notebook](notebook/head-start.ipynb)

![Animated race with one lane per edge rusher. An open dot shows him on coin-flip downs, a yellow dot on near-sure passes. After 1.5 seconds yellow leads in 24 of 25 lanes and one is level.](figures/0_race.gif)

*Every man here races himself, and every play is a real pass. Open dot: a pass was a coin flip. Yellow dot: a pass was near sure.*

## Try it first

**In ten seconds, with nothing to install.** Open [head-start-snap.pages.dev](https://head-start-snap.pages.dev) and play six snaps. Half the time you guess, half the time you know what is coming. Then you race yourself.

**Run the tests, with no contest data.** They plant known answers in made-up games and check that the code finds them. Use Python 3.11.

```
git clone https://github.com/egbujor-emmanuel/head-start.git
cd head-start
python -m pip install -r requirements.txt
python -m pytest tests
```

You should see 27 passed and 2 skipped. The two skipped tests compare the results with the contest files and run once you add them.

**Run the website on your own machine.** You need Node.js.

```
cd site
npm install
npm run dev
```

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

## What we found

| Question | Answer |
|---|---|
| Does knowing make the same man faster? | All 25 men with enough rushes of both kinds were faster one second after the snap when a pass was near sure, by 0.37 yards per second on average |
| How far ahead does it put him? | 10 inches after one second, 16 inches after a second and a half |
| Does it repeat in games we had not used? | On real passes, yes: 0.118 yards per second for each doubling of the odds, then 0.126 in preseason and playoff games. The plan was [locked first](PLAN_UNSEEN.md) |
| What is it worth? | 0.33 yards per second of tracked Combine top speed (90% range 0.13 to 0.57), a regular-season estimate |
| What do rushers leave behind? | Offenses keep their habits from game to game, and rushers show no sign of using them |
| Can a coach use that? | One page per opponent. Over 950 team-weeks with a clear habit, it came closer to the real number of passes than the situation alone 59% of the time |

![Opponent page for Carolina. On 1st and 10 from under center it gives a pass 22%, against 33% for others. Then the real snaps land.](figures/7_opponent_page.gif)

## How it works

1. **Odds.** Gradient-boosted trees estimate the chance of a pass from what anyone can see before the snap. No game helps to estimate its own.
2. **Race.** Each man is compared with himself in the same game, on likely and unlikely passes.
3. **Price.** Tackles know the play, so what they gain is taken away. The rest is turned into the Combine speed that would give the same start.
4. **Page.** Each offense's habits come from its earlier games only, and are then checked against its next game.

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

## Data

The contest data belongs to the NFL and is licensed CC BY-NC 4.0, so it is not in this repository. The website's opponent pages are counted from public play-by-play by [nflverse](https://github.com/nflverse/nflverse-data), with charting by FTN Data (CC BY-SA 4.0). This project is not connected to the NFL.
