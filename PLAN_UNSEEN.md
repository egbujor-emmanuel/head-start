# Locked test plan: does the head start show up in games we never used?

**Version 3, locked 2026-12-26 before any speed from these games was read.** Versions 1 and 2 are kept below. Their files (2022, 2021 and 2017 to 2019 tracking) could not be downloaded and were never opened.

## The unseen games
The contest files also hold **preseason and playoff games, 2023 to 2025**. Every finding so far came from the regular season only. Before locking we read only counts of these games, missing values and how well the pass odds predict pass or run (AUC 0.80 preseason, 0.83 playoffs). No speeds.

| | Rows | Men |
|---|---|---|
| Edge rushers, real passes | 3,769 | 61 preseason, 23 playoffs |
| Edge rushers, runs | 3,179 | 61, 22 |
| Tackles, real passes | 3,396 | 50, 11 |
| Tackles, runs | 2,965 | 50, 12 |

These are new games, mostly the same men (5% of edge rows and 18% of tackle rows are men absent from our regular-season table). So this tests whether the effect repeats in new games. It does not test new men.

## Fixed in advance
- **Code:** `headstart/own_games.py` reads the regular season and the unseen games with one recipe. `headstart/test_unseen.py` is the test. `tests/test_unseen.py` plants known answers and finds them.
- **Pass odds:** contest fields only (down, distance, field position, score, clock, quarter, win probability, home, no-huddle, shotgun). The model is trained on regular-season plays only.
- **Men:** listed DE or OLB, not in coverage on passes; blockers listed T. Not already moving at the snap. Plays wiped out by penalty are out.
- **Comparison:** a man against himself in the same game, line-up spot and shotgun held fixed. Ranges come from resampling men.
- **Clock:** 1.0 s after the snap on real passes (no play action), 0.5 s on runs, before most handoffs change what he sees.

## What the regular season says, same code (`results/own_regular.json`)
| yd/s per doubling of the pass odds | Estimate | 90% range |
|---|---|---|
| H1. Edge rushers, real passes | +0.119 | 0.100 to 0.140 |
| H2. Edge rushers, runs that looked like passes | +0.043 | 0.029 to 0.057 |
| H3. Edge minus tackles, average of passes and runs | +0.041 | 0.027 to 0.054 |
| Tackles, real passes | +0.081 | 0.069 to 0.094 |
| Tackles, runs | +0.000 | -0.015 to 0.014 |

**A correction found on the way:** earlier tackle numbers (+0.064 on passes) used only plays with a rookie pass rusher on the field, under half of the tackle plays. All tackle plays give +0.081. We keep the full set, which lowers the blocker-adjusted price from 0.075 s to **0.051 s [0.019, 0.089]** of 40-yard-dash time.

## Decision
- **Holds up:** H1, H2 and H3 all pass Holm at 5%, one-sided.
- **Partly:** H1 and H2 pass, H3 does not. We then say the quicker start repeats, and that the part beyond what blockers do was not confirmed.
- **Falls:** H1 or H2 fails. The claim that goes with it is dropped and the failure is reported.
- Strength, simulated from the regular season at this size, one-sided 5%: H1 about 100%, H2 87%, edge minus tackle on passes alone 48%, on runs alone 57%. That is why H3 averages the two.
- One run. The price itself stays a regular-season number; the unseen edge-minus-tackle gap is printed beside it whichever way it goes.

## Result (one run, 2026-12-26, `results/own_unseen.json`)
| yd/s per doubling of the pass odds | Regular season | Unseen games | 90% range | p, one-sided |
|---|---|---|---|---|
| H1. Edge, real passes | +0.119 | **+0.125** | 0.104 to 0.146 | <0.0001 |
| H2. Edge, runs that looked like passes | +0.043 | **+0.025** | 0.000 to 0.049 | 0.048 |
| H3. Edge minus tackles, both | +0.041 | **+0.039** | 0.014 to 0.064 | 0.004 |
| Edge minus tackles, passes only | +0.039 | +0.072 | 0.042 to 0.101 | <0.0001 |
| Edge minus tackles, runs only | +0.043 | +0.006 | -0.029 to 0.040 | 0.39 |

**Verdict by the locked rule: holds up.** H2 passed with nothing to spare (0.048 against 0.05). H3 is carried by passes; on runs alone the gap over tackles did not repeat. So the headline rests on real passes, and the run result is supporting evidence, always printed with its unseen number.

**After the run, reported as such:** the locked test took men *listed* as DE or OLB, and some of them mostly line up inside. Counting only snaps lined up on the edge, the same test gives +0.125 on passes, +0.039 [0.015, 0.063] on runs and +0.046 [0.021, 0.071] over tackles, and also holds up. The price now uses these edge snaps (0.33 yd/s of Combine sensor speed; 0.17 with listed positions). Both are in `results/price.json`. The unseen games are too few to re-test the Combine link itself.

---

# Version 2 (superseded, never run)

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
