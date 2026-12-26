Second quarter in Buffalo, first week of the 2025 season. The Bills trail Baltimore by ten and have 1st and 10 at the Ravens' 12-yard line. Tavius Robinson lines up on the edge. It could be a run or a pass. It is a pass, and one second after the snap he is moving at 3.59 yards per second.

Now there are five minutes left. The Bills trail by 15 and have 1st and 10 at the 18. Same shotgun, same three receivers to one side, but now everyone in the stadium knows what is coming. One second after the snap Robinson is moving at 4.07.

Same man, same game, same look. The Combine tells us how fast he is. It does not tell us how much of a fast start came from his legs and how much came from knowing.

One pair of plays proves nothing. So we measured it on every edge rush by the young players the contest tracks, priced it in Combine speed, and then found a head start rushers still leave behind.

## Every man races himself

![Animated race. 25 lanes, one per edge rusher. An open dot shows his average on coin-flip downs, a yellow dot his average on near-sure passes. After 1.5 seconds yellow leads in 24 of 25 lanes and one is level, by 16 inches on average.](https://www.googleapis.com/download/storage/v1/b/kaggle-user-content/o/inbox%2F38923214%2F4f30d681ba37909bd25f93450f3696f3%2F0_race.gif?generation=1798319048370217&alt=media)

We estimate the chance of a pass from what anyone can see before the snap: down, distance, field position, score, clock, win probability, shotgun and hurry-up. Then we compare each edge rusher with himself. On *coin-flip* downs the chance was 41% to 62%. On *near-sure* downs it was 87% or more. Every play in the race is a real pass with no fake handoff.

All 25 men with 15 or more rushes of each kind were moving faster after one second when a pass was near sure, by 0.37 yards per second on average. They were 10 inches further upfield. Put another way, they reached the same spot 0.07 seconds sooner. (Marshawn Kneeland died in November 2025. We keep his lane here with respect.)

## Is it really knowing?

Obvious passing downs differ in other ways, so we asked what a line coach would ask. Each answer compares a man with himself in the same game. The gain is for each doubling of the odds: from even, to 2 to 1, to 4 to 1, to 8 to 1. Overall it is 0.12 yards per second.

- **Is it just the down?** No. On 1st and 10 from shotgun alone it is 0.15.
- **Is it the formation?** No. With the exact formation in the odds and held fixed, it is 0.13. On shotgun snaps alone, all 19 men were still faster.
- **Is it a wider stance?** Mostly not. Where a center or quarterback is tracked (one rush in ten), holding his width from the ball fixed moves the gain from 0.15 to 0.12.
- **Is it hurry-up?** No. Without no-huddle plays it is still 0.12.
- **Does the league's own get-off time agree?** Yes. He is off the ball 0.02 seconds sooner per doubling.

We found this in regular-season games. Then we fixed the code and ran it once on preseason and playoff games, with mostly the same men.

![Two panels of four estimates each. Edge rushers gain about 0.12 yards per second per doubling on real passes in both sets of games. On runs they gain 0.043, then 0.025 in the test. Tackles gain less on passes and little or nothing on runs.](https://www.googleapis.com/download/storage/v1/b/kaggle-user-content/o/inbox%2F38923214%2Fd31b36483fdf6f018f80611d7112f1cb%2F2_knowing.png?generation=1798318990117530&alt=media)

On passes it repeated almost exactly: 0.118, then 0.126.

Runs were meant to be the cleaner test: a man who starts faster on a run must be acting on what he expected. That test came out weak. In the new games the edge rushers' gain over tackles on runs was close to nothing (+0.007, 90% range -0.028 to 0.041), and some of those runs are draws, where the blockers show pass. So we rest nothing on runs.

What stands: when a pass is easy to see coming, and it comes, he starts faster. Part of that is freedom. On an obvious pass he has no run to stop. We count that as part of what knowing is worth.

## What is it worth in Combine speed?

Take a down that goes from a coin flip to 8 to 1. That adds 0.36 yards per second to his start. But tackles, who know the play, also move quicker on likely passes. We take away what they gain and count the rest: 0.124. (In the new games tackles gained less, so more was left: 0.073 per doubling, against 0.039.)

How much faster would a man have to be at the Combine to start that well while guessing? Edge rushers with a higher tracked top speed in the 40-yard dash also start faster in regular-season games, and that line gives the answer.

![Scatter plot of 31 edge rushers. Tracked Combine top speed across, speed one second after the snap up, with a rising line. Arrows show that 0.12 yards per second of extra start equals 0.33 of Combine speed.](https://www.googleapis.com/download/storage/v1/b/kaggle-user-content/o/inbox%2F38923214%2Fec2baf64e365989f8896ac171f734cba%2F3_price.png?generation=1798319051125258&alt=media)

**Counted in yards per second, knowing is worth 0.33 yards per second of Combine top speed** (90% range 0.13 to 0.57, from the choice of men alone). On a stopwatch that is about 0.08 seconds of 40 time.

![Dot chart of the price when one choice changes. Ours is 0.33. Listed positions give 0.17, exact formation 0.35, equal weight 0.37, all games 0.46, tackles not subtracted 0.96, tackles subtracted as a share of speed -0.08. Two choices give no price.](https://www.googleapis.com/download/storage/v1/b/kaggle-user-content/o/inbox%2F38923214%2Ffa8d6ea3c630632bc34a4d702b1e5304%2F4_choices.png?generation=1798319053827589&alt=media)

This is a price tag, not a law, and the tackles decide it. Take nothing away for them and it is 0.96. But a tackle is slower at that moment, and as a share of his own speed he gains as much as the rusher does. Counted that way, nothing is left. The head start itself does not depend on the tackles. Only its price does. Leaving out any one man moves ours between 0.24 and 0.36.

After the test we changed two choices: the unit, from 40 time to tracked top speed, and the men, from everyone *listed* as an end or outside linebacker to snaps where a man lined up on the edge. The second doubled the price. In the new games Combine speed and game starts did not line up (r = -0.12, 29 men). So the head start is confirmed in new games. The price is a regular-season estimate.

## Using it on Tuesday

**What he already uses: the situation.** Here is how far each down moves him. The chance of a pass is most of it, not all: on 3rd and 1 to 3 a pass is 74% likely, yet he starts as fast as on 3rd and 7 to 9, at 96%.

![Call sheet chart: inches gained one second after the snap in thirteen situations. 4th and 4 to 6 is highest at 15. 1st and 10 gives 5 from shotgun, but is 8 behind from pistol and 13 behind from under center.](https://www.googleapis.com/download/storage/v1/b/kaggle-user-content/o/inbox%2F38923214%2F63b794617ebc0afa80d2eb5c8d6e014a%2F5_call_sheet.png?generation=1798319056792864&alt=media)

**What he leaves behind: the opponent.** Every offense has habits, looks where it passes more or less than others would at the same down, distance, score and formation. We took each habit from an offense's *earlier* games only, then watched its next game.

![Two panels. Left: habits from earlier games against what offenses then did; the dots lie close to the line of perfect prediction. Right: a doubling of the odds from the situation adds 0.13 yards per second to a start, a doubling from the opponent's habit adds 0.01.](https://www.googleapis.com/download/storage/v1/b/kaggle-user-content/o/inbox%2F38923214%2F9fec945698ef54571eca804dd0c8781b%2F6_habits.png?generation=1798319059599921&alt=media)

The habits came through at full size: 1.11 times what we predicted (90% range 1.01 to 1.21). That held in all three seasons, in the playoffs, and whether the offense was ahead or behind. But rushers show no sign of using them. A doubling that comes from the situation adds 0.13 yards per second. A doubling that comes from this opponent's habit adds 0.01 (-0.05 to 0.08). The gap is clear over three seasons together, and on its own only in 2025. We found this after the test, and the playoffs hold too few rushes to settle it (0.06, range -0.14 to 0.27).

So there is a head start left to teach. This page, live in the notebook for any 2025 offense, teaches it.

![Animated capture of the opponent page for Carolina. On 1st and 10 from under center it settles on a 22% chance of a pass, against 33% for others. Then the real snaps land in the run and pass zones.](https://www.googleapis.com/download/storage/v1/b/kaggle-user-content/o/inbox%2F38923214%2Fc3b3d344d01662a67a33af841ff3f50b%2F7_opponent_page.gif?generation=1798319062996875&alt=media)

Take the strongest habit each way before the last week of 2025, on 100 snaps or more. From under center on 1st and 10, others would pass 33% of the time. Carolina had called 27 passes in 146. *Plan for 22%.* From shotgun on 1st and 10, others would pass 66%. Denver had called 156 in 187. *Plan for 80%.* That week Carolina passed on 2 of 9, and Denver on 5 of 8: one hit, one miss.

Over three seasons the hits win. In 950 team-weeks with a clear habit (5 points or more), the page landed closer to the real number of passes than the situation alone 59% of the time (56 to 62). If habits were only noise it would be 40%. If every habit were exactly true, 59%. Staffs already print tendency sheets, so we tested one, the offense's own pass rate in each look. The page beat it in 59% of weeks.

One snap in five carries a clear habit, and half of those point to the run. In inches the gain is small, about one per snap. The page's job is the plan: which looks to play as run, and which as pass. One warning for the line coach: 86% of first-down passes from under center are play fakes, so he still has to find the ball.

**For the scout.** Before crediting a fast start to the man, check the down. On real drop-backs, take this much off his speed one second after the snap:

| Chance of a pass | 50% | 67% | 80% | 89% or more |
|---|---|---|---|---|
| Take off (yards per second) | 0 | 0.12 | 0.24 | 0.36 |

Use it on single plays and short tapes. Over 100 rushes or more it hardly changes the order of the men.

**How much does it matter?** For the same man in the same game, the full jump from a coin flip to 8 to 1 goes with about 1.5 more pressures per 100 rushes (1.1 to 1.8), on a base of 12.

## Where the numbers come from

All data is from the contest files. The tracked men are the 2023 to 2025 draft classes, so this describes young players: 10,213 real pass rushes from the edge by 56 men in the regular season. The chance of a pass comes from gradient-boosted trees, and no game helps to estimate its own (AUC 0.82; 0.80 in preseason, 0.83 in the playoffs). The habits use odds that also know the exact formation. Ranges come from resampling men, or offenses for the habits. The gain nearly stops growing at about 9 in 10, so we stop counting there. The opening plays were picked by rule: of the 2025 pairs with the same down, formation and receiver set, the closest to a man's own averages (one game left out, out of respect). The attached notebook rebuilds every number and chart here.

It ends with a ten-second game. For six snaps you are the rusher. Half the time we tell you what is coming, and half the time you guess. Then you race yourself, as Robinson did. His legs did not change between the second quarter and the last five minutes. What he knew did.
