Second quarter in Buffalo, first week of the 2025 season. The Bills trail Baltimore by ten and have 1st and 10 at the Ravens' 12-yard line. Tavius Robinson lines up on the edge. It could be a run or a pass. It is a pass, and one second after the snap he is moving at 3.59 yards per second.

Now there are five minutes left. The Bills trail by 15 and have 1st and 10 at the 18. Same shotgun, same three receivers to one side, but now everyone in the stadium knows what is coming. One second after the snap Robinson is moving at 4.07.

Same man, same game, same look. The Combine tells us how fast he is. It does not tell us how much of a fast start came from his legs and how much came from knowing.

One pair of plays proves nothing. So we measured it on every edge rush by the young players the contest tracks, priced it in Combine speed, and then found a head start rushers still leave behind.

## Every man races himself

![Animated race, one lane per edge rusher: an open dot for coin-flip downs, a yellow dot for near-sure passes. After 1.5 seconds yellow leads in 24 of 25 lanes and one is level, by 16 inches on average.](https://www.googleapis.com/download/storage/v1/b/kaggle-user-content/o/inbox%2F38923214%2F4f30d681ba37909bd25f93450f3696f3%2F0_race.gif?generation=1798319048370217&alt=media)

We estimate the chance of a pass from what anyone can see before the snap: down, distance, field position, score, clock, win probability, shotgun and hurry-up. Then we compare each edge rusher with himself. On *coin-flip* downs the chance was 41% to 62%. On *near-sure* downs it was 87% or more. Every play in the race is a real pass with no fake handoff.

All 25 men with 15 or more rushes of each kind were moving faster after one second when a pass was near sure, by 0.37 yards per second on average. They were 10 inches further upfield. They reached the same spot 0.07 seconds sooner. (Marshawn Kneeland died in November 2025. We keep his lane here with respect.)

## Is it really knowing?

Obvious passing downs differ in other ways, so we asked what a line coach would ask. Each answer compares a man with himself in the same game. The gain is for each doubling of the odds: from even, to 2 to 1, to 4 to 1, to 8 to 1. Overall it is 0.12 yards per second.

- **Is it just the down?** No. With down and distance held fixed it is 0.11. From shotgun it is strongest on first down (0.14) and weakest on third (0.06).
- **Is it the formation?** No. With the exact formation in the odds and held fixed, it is 0.13.
- **Is it a wider stance?** Mostly not. Where a center or quarterback is tracked (one rush in ten), holding his width from the ball fixed moves the gain from 0.15 to 0.12.
- **Is it hurry-up?** No. Without no-huddle plays it is still 0.12.
- **Does the league's own get-off time agree?** Yes. He is off the ball 0.02 seconds sooner per doubling.

We found this in regular-season games. Then we fixed the code and ran it once on preseason and playoff games, with mostly the same men.

![Edge rushers gain about 0.12 yards per second per doubling on real passes in both sets of games. On runs they gain 0.043, then 0.025 in the test. Tackles gain less on passes and little or nothing on runs.](https://www.googleapis.com/download/storage/v1/b/kaggle-user-content/o/inbox%2F38923214%2Fc11798bddede160c83217f96dc157894%2F2_knowing.png?generation=1798320799199412&alt=media)

On passes it repeated almost exactly: 0.118, then 0.126.

Runs were meant to be the cleaner test, but came out weak: in the new games the rushers' gain over tackles was close to nothing (+0.007, 90% range -0.028 to 0.041). So we rest nothing on them.

What stands: when a pass is easy to see coming, and it comes, he starts faster. Part of that is freedom: on an obvious pass he has no run to stop. We count that in.

## What is it worth in Combine speed?

Take a down that goes from a coin flip to 8 to 1. That adds 0.36 yards per second to his start. But tackles, who know the play, also move quicker on likely passes. We take away what they gain and count the rest: 0.124.

How much faster would a man have to be at the Combine to start that well while guessing? Edge rushers with a higher tracked top speed in the 40-yard dash also start faster in regular-season games, and that line gives the answer.

![Scatter plot of 31 edge rushers, tracked Combine top speed against speed one second after the snap. The line rises: 0.12 of extra start equals 0.33 of Combine speed.](https://www.googleapis.com/download/storage/v1/b/kaggle-user-content/o/inbox%2F38923214%2Fd95340a5394c109fdff18ad2cfedc2bb%2F3_price.png?generation=1798320803175153&alt=media)

**Counted in yards per second, knowing is worth 0.33 yards per second of Combine top speed** (90% range 0.13 to 0.57, from the choice of men alone). On a stopwatch that is about 0.08 seconds of 40 time. The link runs through top speed (r = 0.52), the stopwatch 40 (-0.65) and the broad jump (0.61). Sensor speed one second into the 40 shows none (0.06).

![Dot chart of the price when one choice changes. Ours is 0.33. Listed positions give 0.17, all games 0.46, tackles not subtracted 0.96, tackles subtracted as a share of speed -0.08.](https://www.googleapis.com/download/storage/v1/b/kaggle-user-content/o/inbox%2F38923214%2Fe3fa2fa3955cc16cff949a2ea65679d1%2F4_choices.png?generation=1798320811176473&alt=media)

The tackles decide this price. Take nothing away for them and it is 0.96. But a tackle is slower at that moment, and as a share of his own speed he gains as much as the rusher. Counted that way, nothing is left. Only the price depends on them, not the head start.

After the test we changed two choices: the unit, from 40 time to tracked top speed, and the men, from men *listed* as ends or outside linebackers to snaps lined up on the edge. The second doubled the price. In the new games Combine speed and game starts did not line up (r = -0.12, 29 men). So the head start is confirmed in new games. The price is a regular-season estimate.

## Using it on Tuesday

**What he already uses: the situation.** The chance of a pass is a large part of it, but third down adds its own. From shotgun, a pass is about as likely on 3rd and 1 to 3 (67%) as on 1st and 10 (71%), yet he gains 9 inches on the first and 5 on the second.

![Call sheet chart: inches gained one second after the snap in thirteen situations. 4th and 4 to 6 is highest at 15. 1st and 10 gives 5 from shotgun, but is 8 behind from pistol and 13 behind from under center.](https://www.googleapis.com/download/storage/v1/b/kaggle-user-content/o/inbox%2F38923214%2F85fc89947c689152766b4a5033a2192e%2F5_call_sheet.png?generation=1798320815386354&alt=media)

One puzzle for the film room: on 3rd and 10 or more he starts slower than on shorter third downs just as sure to be passes. That repeated in the new games, but was absent in 2024.

**What he leaves behind: the opponent.** Every offense has habits, looks where it passes more or less than others would at the same down, distance, score and formation. We took each habit from an offense's *earlier* games only, then watched its next game.

![Left: habits from earlier games against what offenses then did, close to perfect prediction. Right: a doubling of the odds from the situation adds 0.13 yards per second, one from the opponent's habit 0.01.](https://www.googleapis.com/download/storage/v1/b/kaggle-user-content/o/inbox%2F38923214%2F9fec945698ef54571eca804dd0c8781b%2F6_habits.png?generation=1798319059599921&alt=media)

The habits came through at full size: 1.11 times what we predicted (90% range 1.01 to 1.21). That held in all three seasons, in the playoffs, and whether the offense was ahead or behind. But rushers show no sign of using them. A doubling that comes from the situation adds 0.13 yards per second. A doubling that comes from this opponent's habit adds 0.01 (-0.05 to 0.08). The gap is clear over three seasons together, and on its own only in 2025. We found this after the test, and the playoffs hold too few rushes to settle it (0.06, range -0.14 to 0.27).

So there is a head start left to teach. This page, live in the notebook for any 2025 offense, teaches it.

![Opponent page for Carolina. On 1st and 10 from under center it gives a pass 22%, against 33% for others. Then the real snaps land.](https://www.googleapis.com/download/storage/v1/b/kaggle-user-content/o/inbox%2F38923214%2F0616922763e2dec014690e2c8ad9bc1b%2F7_opponent_page.gif?generation=1798321021875301&alt=media)

Take the strongest habit each way before the last week of 2025, on 100 snaps or more. From under center on 1st and 10, others would pass 33% of the time. Carolina had called 27 passes in 146. *Plan for 22%.* From shotgun on 1st and 10, others would pass 66%. Denver had called 156 in 187. *Plan for 80%.* That week Carolina passed on 2 of 9, and Denver on 5 of 8: one hit, one miss. (The site and film use public play-by-play. It counts that Denver game as 6 of 9 and has the page closer in 56% of weeks.)

Over three seasons the hits win. In 950 team-weeks with a clear habit (5 points or more), the page landed closer to the real number of passes than the situation alone 59% of the time (56 to 62). Pure noise would give 40%. Its average miss was 1.42 passes, against 1.58 for the situation alone and 1.70 for a plain tendency sheet. Most of that gain is the offense's overall lean: one number per offense misses by 1.44, and the page beats it only 51% of the time (49 to 54). What the page adds is the plan: which looks to play as run, and which as pass.

One snap in five carries a clear habit, and half of those point to the run. In inches the gain is small, about one per snap. The files do not list personnel, so a staff should add it. One warning for the line coach: 86% of first-down passes from under center are play fakes, so he still has to find the ball.

**For the scout.** Before crediting a fast start to the man, check the down. On real drop-backs from shotgun, take this much off his speed one second after the snap:

| Chance of a pass | 50% | 67% | 80% | 89% or more |
|---|---|---|---|---|
| Take off (yards per second) | 0 | 0.12 | 0.24 | 0.36 |

Use it on single plays and short tapes. Over 100 rushes or more it hardly changes the order of the men.

**How much does it matter?** For the same man in the same game, the full jump from a coin flip to 8 to 1 comes with 5.5 more pressures per 100 rushes (3.9 to 7.4), on a base of 12. Much of that is the situation itself. At the same odds and down, a start 0.36 faster goes with about 1.5 more (1.1 to 1.8).

## Where the numbers come from

All data is from the contest files. The tracked men are the 2023 to 2025 draft classes, so this describes young players: 10,213 real pass rushes from the edge by 56 men in the regular season. The chance of a pass comes from gradient-boosted trees, and no game helps to estimate its own (AUC 0.82; 0.80 in preseason, 0.83 in the playoffs). The habits use odds that also know the exact formation. Ranges come from resampling men, or offenses for the habits. The gain nearly stops growing at about 9 in 10, so we stop counting there. The opening plays were picked by rule: of the 2025 pairs with the same down, formation and receiver set, the closest to a man's own averages (one game left out, out of respect). The attached notebook rebuilds every contest-file number and chart here.

It ends with a ten-second game, [live here](https://head-start-snap.pages.dev). For six snaps you are the rusher. Half the time we tell you what is coming, and half the time you guess. Then you race yourself, as Robinson did. His legs did not change between the second quarter and the last five minutes. What he knew did.
