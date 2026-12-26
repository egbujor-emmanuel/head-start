# Head Start

**What knowing a pass is coming is worth, in Combine speed**

It is the last week of the 2025 season, and Tampa Bay leads Carolina by six in the third quarter. YaYa Diaby lines up on the edge for 1st and 10. It could be a run or a pass. It is a pass, and one second after the snap he is moving at 3.79 yards per second.

Now there are 18 seconds left. Carolina is down two, on its own 3-yard line. It is 1st and 10 again, from the same shotgun look, and everyone in the stadium knows what is coming. One second after the snap Diaby is moving at 4.27.

Same man, same game, same down and distance. The Combine tells us how fast he is. It does not tell us how much of a fast start came from his legs and how much came from knowing.

One pair of plays proves nothing. So we measured it on every edge rush by the young players the contest tracks, priced it in Combine speed, and then looked for the head start rushers still leave behind.

## Every man races himself

![Animated race. 23 lanes, one per edge rusher. In each lane an open dot shows his average on coin-flip downs and a yellow dot his average on near-sure passes. After 1.5 seconds yellow leads in 22 of 23 lanes, by 16 inches on average.](../figures/0_race.gif)

We estimate the chance of a pass from what anyone can see before the snap: down, distance, field position, score, clock, win probability, shotgun and hurry-up. Then we compare each edge rusher with himself. On *coin-flip* downs the chance of a pass was 41% to 62%. On *near-sure* downs it was 87% or more. Every play in the race is a real pass with no fake handoff.

All 23 men with 15 or more rushes of each kind were moving faster after one second when a pass was near sure, by 0.36 yards per second on average. They were 9 inches further upfield. Put another way, they reached the same spot 0.07 seconds sooner. (Marshawn Kneeland died in November 2025. We keep his lane here with respect.)

## Is it really knowing?

Obvious passing downs differ in other ways, so we asked what a line coach would ask. All of these compare a man with himself in the same game. The gain is for each doubling of the odds: from even, to 2 to 1, to 4 to 1, to 8 to 1.

- **Is it just the down?** No. On 1st and 10 from shotgun alone, each doubling adds 0.16 yards per second. Across all downs it is 0.12.
- **Is it a wider stance?** Mostly not. Where a center or quarterback is tracked (one rush in ten), holding his width from the ball fixed moves the gain from 0.15 to 0.12.
- **Is it hurry-up?** No. Without no-huddle plays it is still 0.12.
- **Does the league's own get-off time agree?** Yes. He is off the ball 0.02 seconds sooner per doubling.

We found this in regular-season games. Then we fixed the code and ran it once on preseason and playoff games, with mostly the same men.

![Two panels of four estimates each. Edge rushers gain about 0.12 yards per second per doubling on real passes in both sets of games. On runs they gain 0.043 in the regular season and 0.025 in the test. Tackles gain less on passes and little or nothing on runs.](../figures/2_knowing.png)

On passes it repeated almost exactly: 0.119, then 0.125.

Runs were meant to be the cleaner test, because a man who starts faster on a run must be acting on what he expected. That test is weak. In the new games the edge rushers' gain over tackles on runs was close to nothing (+0.006, 90% range -0.029 to 0.040). And many runs on passing downs are draws, where the blockers show pass. When we took out runs on which a tracked lineman dropped back, the gain fell from 0.039 to 0.022, and to zero in the new games. So we rest nothing on runs.

What stands is this: when a pass is easy to see coming, and it comes, he starts faster. Part of that is freedom. On 1st and 10 he also has a run to stop. On an obvious pass he can simply go. We count that as part of what knowing is worth.

## What is it worth in Combine speed?

Take a down that goes from a coin flip to 8 to 1. That adds 0.37 yards per second to his start. But tackles, who had nothing to guess, also move quicker on likely passes. We take away what they gain and count only the rest: 0.124, a third of the total. That is cautious, since a tackle moves mostly backward on a pass. In the new games tackles gained less, so the part left over was larger (0.072 per doubling, against 0.039).

How much faster would a man have to be at the Combine to start that well while guessing? Edge rushers with a higher tracked top speed in the 40-yard dash also start faster in regular-season games, and that line gives the answer. (Tracked speed one second into the 40 sounds closer, but it did not line up with game starts at all, r = 0.06.)

![Scatter plot of 31 edge rushers. Tracked Combine top speed on the horizontal axis, speed one second after the snap on the vertical axis, with a rising line. Arrows show that 0.12 yards per second of extra start equals 0.33 yards per second of Combine speed.](../figures/3_price.png)

**Knowing is worth 0.33 yards per second of Combine top speed (90% range 0.13 to 0.59).** That is about nine-tenths of the usual spread (one standard deviation) among edge rushers. On a stopwatch it is about 0.08 seconds of 40 time (0.03 to 0.13).

![Dot chart of the price when one choice changes. Ours is 0.33. Listed positions give 0.17, equal weight 0.37, all games 0.46, men with 100 rushes 0.37, fake handoffs kept in 0.70, tackles not subtracted 0.97. Two choices give no price.](../figures/4_choices.png)

This is a price tag, not a law. We counted it 576 ways; about half used a Combine measure with no sure link to game starts and gave no price. Leaving out any one man moves ours between 0.24 and 0.37. After the test we changed two choices: the unit, from 40 time to tracked top speed, and the men, from everyone *listed* as an end or outside linebacker to snaps where a man lined up on the edge. The second doubled the price. In preseason and playoff games the link between Combine speed and game starts did not show up (r = -0.12, 29 men). So the head start is confirmed in new games. The price is a regular-season estimate.

## Using it on Tuesday

**What he already uses: the situation.** Here is how far each down moves him.

![Call sheet chart: inches gained one second after the snap in twelve situations. 4th and 4 to 6 is highest at 15, 1st and 10 in shotgun gives 4, and 1st and 10 under center is 13 behind.](../figures/5_call_sheet.png)

The chance of a pass is most of the story, not all of it. On 3rd and 1 to 3 a pass is 71% likely, yet he starts as fast as on 3rd and 7 to 9, at 96%.

**What he mostly leaves behind: the opponent.** Every offense has habits, looks where it passes more or less than others would at the same down, distance, score and formation. We took each habit from an offense's *earlier* games only, then watched its next game.

![Two panels. Left: habits from earlier games against what offenses then did; the dots lie close to the line of perfect prediction. Right: a doubling of the odds from the situation adds 0.15 yards per second to a start, a doubling from the opponent's habit adds 0.03.](../figures/6_habits.png)

The habits came through at full size: 1.09 times what we predicted (90% range 0.99 to 1.19). That held in each of the three seasons, in the playoffs, and whether the offense was ahead or behind. But rushers make far less use of them. A doubling of the odds that comes from the situation adds 0.15 yards per second. A doubling that comes from this opponent's habit adds 0.03 (-0.02 to 0.10). The gap between the two is clear over three seasons together (0.05 to 0.18), and on its own only in 2025. We found this after the test, and the playoffs hold too few rushes to check the rushers' side.

So there is a head start left to teach. This page, live in the notebook for any 2025 offense, teaches it.

![Animated capture of the opponent page for Carolina. On 1st and 10 from under center it settles on a 22% chance of a pass, against 34% for others. Then the real snaps land in the run and pass zones.](../figures/7_opponent_page.gif)

Tampa Bay's staff could have printed this before that Carolina game. On 1st and 10 from under center, others would pass 34% of the time. Carolina had passed on 27 of 146. *Plan for 22%.* In the game it passed on 2 of 9. On 3rd and 4 to 6, where rushers start fast, Carolina had run on 9 of 59 where others would run on 4: remind him.

Does it work? Over three seasons, in the 988 team-weeks where an offense used a look with a clear habit (5 points or more), the page landed closer to the real number of passes than the situation alone did 63% of the time. The gain is small and frequent: one snap in four carries a clear habit, and starting on it as he starts on the situation would be worth about 2 inches. One warning for the line coach: 85% of first-down passes from under center are play fakes, so he still has to find the ball.

We also tried ranking offenses by how much warning they give. Most of that was the score, because teams that trail must throw.

**For the scout.** Before crediting a fast start to the man, check the down. Take this much off his speed one second after the snap, on real drop-backs:

| Chance of a pass | 50% | 67% | 80% | 89% or more |
|---|---|---|---|---|
| Take off (yards per second) | 0 | 0.12 | 0.24 | 0.37 |

This removes everything that comes with an obvious pass, not only the third of it we price as knowing.

**How much does it matter?** For the same man in the same game, a start 0.37 yards per second faster goes with about 1.5 more pressures per 100 rushes (1.1 to 1.8), on a base of 12.

## Where the numbers come from

All data is from the contest files. The tracked men are the 2023 to 2025 draft classes, so this describes young players: 10,213 real pass rushes from the edge by 56 men in the regular season. The chance of a pass comes from gradient-boosted trees, and no game helps to estimate its own (AUC 0.82; 0.80 in preseason, 0.83 in the playoffs). Ranges come from resampling men. The gain stops growing at about 9 in 10, so we stop counting there. The opening plays were picked by rule, as the pair closest to the man's own averages. The attached notebook rebuilds every number and chart here from the contest files.

The notebook ends with a ten-second game. For six snaps you are the rusher. Half the time we tell you what is coming, and half the time you guess. Then you race yourself, as Diaby did. His legs did not change between the third quarter and the last 18 seconds. What he knew did.
