# Locked test plan: does knowing still buy speed in seasons and in men we have never seen?

Written before any of the files below were on this computer. The code that runs the test is committed with this plan.

**Why this replaced the first version:** the first plan (commit 547373e) used the 2022 season. Kaggle has withdrawn those files; the page now holds a 78-byte README. No 2022 tracking was ever opened. Two other contests still publish their files, and together they cover the same four questions.

## What we already know (2023 to 2025, rookies only, explored freely)
Everything we claim was found here, so these seasons cannot test it. Same code, `results/locked_explored.json`:

| | Estimate | 90% range |
|---|---|---|
| H1. Edge rushers, real passes: speed at 1.0 s per doubling of the pass odds | +0.121 yd/s | 0.103 to 0.141 |
| H2. Edge rushers, runs that looked like passes: speed at the handoff per doubling | +0.081 yd/s | 0.057 to 0.106 |
| H3. Same runs, edge rushers minus offensive tackles | +0.029 yd/s | -0.004 to 0.062 |
| H4. Price: a coin flip becoming 8-in-9 sure, in 40-yard-dash time, minus what tackles do | 0.075 s | 0.042 to 0.116 |

H3 is only a hint in our own seasons. The older run file is about five times larger, so this is a real test that can go either way.

## The unseen data
- **Passes (H1, H4):** Big Data Bowl 2023 files. 2021 season, weeks 1 to 8, passing plays, every player.
- **Runs (H2, H3):** Big Data Bowl 2020 file. 2017 to 2019 seasons, running plays, every player, one reading at the handoff.
- None of the men in our explored set had been drafted yet. Public play-by-play for these seasons was used to compute pass odds; it holds no tracking.

## Fixed in advance
- **Pass odds** come from a model trained only on 2023 to 2025 (`headstart/odds.py`): down, distance, field position, score, clock, timeouts, win probability, quarter, home, no-huddle, shotgun.
- **Men:** listed DE or OLB; blockers listed T (or OT). On passes, only men charted as rushing or pass blocking, within 2 yards of the ball's line and not already moving.
- **Real passes** are charted without play action. Plays wiped out by penalty are out.
- **Comparison:** a man against himself in the same game, with line-up spot and shotgun held fixed. At the handoff, the seconds held are also fixed. Ranges come from resampling men.
- **Price:** three doublings x (edge effect minus tackle effect) / (game speed that goes with 0.1 s of public 40 time), men with 30 or more rushes. This is the smallest of our ways to count, chosen for that reason.

## Decision
- **Holds up:** H1, H2 and H3 are all above zero after Holm correction at 5% (one-sided), and the 90% range of H4 is above zero.
- **Partly:** H1 and H4 hold but H2 or H3 does not. Then "he knows" is not shown on new men. We say only that starts are quicker on likely passes, and keep the price as a price of likely passes.
- **Falls:** H1 fails or H4's range includes zero. The price is dropped from the headline and the failure is reported.
- We also report whether the 2021 price differs from 0.075 s, whichever way it goes.
- One run. If a file quirk forces a code change, the change and its reason are recorded below before the result is read.

## Reported, not decisive
Raw price, price at equal body weight, speed at 0.5 s, the run effect by season (2017 speeds were recorded differently).

## Changes after locking
1. **2026-12-26, before any unseen file was opened.** The files would not download, so the test runs inside a Kaggle notebook (`kaggle/unseen_check.ipynb`, built by `headstart/build_check_notebook.py`). The loader was rewritten with pandas (`headstart/table_pandas.py`) because DuckDB may be missing there. The two loaders return identical tables on made-up files, and all 39 numbers match (`tests/`, `work/try_notebook.py`). The statistics, the rules and the decision are unchanged.
