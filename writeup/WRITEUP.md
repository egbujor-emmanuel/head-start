# Head Start

**What knowing a pass is coming is worth, in Combine speed**

It is the last week of the 2025 season, and Tampa Bay leads Carolina by six in the third quarter. YaYa Diaby lines up on the edge for 1st and 10. It could be a run or a pass. It is a pass, and one second after the snap he is moving at 3.79 yards per second.

Now there are 18 seconds left. Carolina is down two, on its own 3-yard line. It is 1st and 10 again, from the same shotgun look, and everyone in the stadium knows what is coming. One second after the snap Diaby is moving at 4.27.

Same man, same game, same down and distance. The Combine tells us how fast he is. It does not tell us how much of a fast start came from his legs and how much came from knowing.

One pair of plays proves nothing. So we measured it on every edge rush by the young players the contest tracks, priced it in a unit scouts already use, and turned it into something a staff can open on a Tuesday.

## Every man races himself

![Animated race. 23 lanes, one per edge rusher. In each lane a grey dot shows his average on coin-flip downs and a blue dot his average on near-sure passes. After 1.5 seconds blue leads in 22 of 23 lanes, by 16 inches on average.](../figures/0_race.gif)

We estimate the chance of a pass from what anyone can see before the snap: down, distance, field position, score, clock, win probability, shotgun and hurry-up. Then we compare each edge rusher with himself. On *coin-flip* downs the chance of a pass was 41% to 62%. On *near-sure* downs it was 87% or more. Every play in the race is a real pass with no fake handoff.

All 23 men with at least 15 rushes of each kind were moving faster after one second when a pass was near sure, by 0.36 yards per second on average. They were 9 inches further upfield. Put another way, they reached the same spot 0.07 seconds sooner. (Marshawn Kneeland died in November 2025. We keep his lane here with respect.)

## Is it really knowing?

Obvious passing downs differ in other ways, so we asked what a line coach would ask. All of these compare a man with himself in the same game. The gain is for each doubling of the odds: from even, to 2 to 1, to 4 to 1, to 8 to 1.

- **Is it just the down?** No. On 1st and 10 from shotgun alone, each doubling adds 0.16 yards per second. Across all downs it is 0.12.
- **Is it a wider stance?** Mostly not. Where tracking shows the ball, holding his width fixed moves the gain from 0.15 to 0.12.
- **Is it hurry-up?** No. Without no-huddle plays it is still 0.12.
- **Does the league's own get-off time agree?** Yes. He is off the ball 0.02 seconds sooner per doubling.

We found this in regular-season games. Then we fixed the code and ran it once on preseason and playoff games.

![Two panels of four estimates each. Edge rushers gain about 0.12 yards per second per doubling on real passes in both sets of games. On runs they gain 0.043 in the regular season and 0.025 in the test. Tackles gain less on passes and little or nothing on runs.](../figures/2_knowing.png)

On passes it repeated almost exactly: 0.119, then 0.125.

Runs were meant to be the cleaner test, because a man who starts faster on a run must be acting on what he expected. That test is weak. In the new games the edge rushers' gain over tackles on runs was close to nothing (+0.006, 90% range -0.029 to 0.040). And many runs on passing downs are draws, where the blockers show pass. When we took out runs on which a tracked lineman dropped back, the gain fell from 0.039 to 0.022, and to zero in the new games. So we rest nothing on runs.

What stands is this: when a pass is easy to see coming, and it comes, he starts faster. Part of that is freedom. On 1st and 10 he also has a run to stop. On an obvious pass he can simply go. We count that as part of what knowing is worth.

## What is it worth in Combine speed?

Take a down that goes from a coin flip to 8 to 1. That adds 0.37 yards per second to his start. But tackles, who had nothing to guess, also move quicker on likely passes. We take away what they gain and count only the rest: 0.12.

How much faster would a man have to be at the Combine to start that well while guessing? Edge rushers with a higher tracked top speed in the 40-yard dash also start faster in regular-season games, and that line gives the answer.

![Scatter plot of 31 edge rushers. Tracked Combine top speed on the horizontal axis, speed one second after the snap on the vertical axis, with a rising line. Arrows show that 0.12 yards per second of extra start equals 0.33 yards per second of Combine speed.](../figures/3_price.png)

**Knowing is worth 0.33 yards per second of Combine top speed (90% range 0.13 to 0.59).** That is about nine-tenths of the usual spread among edge rushers.

![Dot chart of the price when one choice changes. Ours is 0.33. Listed positions give 0.17, equal weight 0.37, all games 0.46, men with 100 rushes 0.37, fake handoffs kept in 0.70, tackles not subtracted 0.97. Two choices give no price.](../figures/4_choices.png)

This is a price tag, not a law. It moves with the choices above, and leaving out any one man moves it between 0.24 and 0.37. After the test we changed one choice: the test used every man *listed* as an end or outside linebacker, while the price uses snaps where he lined up on the edge. Listed positions give half as much. In preseason and playoff games the link between Combine speed and game starts did not show up (r = -0.12, 29 men). So the head start is confirmed in new games. The price is a regular-season estimate.

## Using it on Tuesday

**Who gives the head start away?** Every offense tells rushers something before the snap. Here is how much each one told them.

![Bar chart of all 32 offenses in 2025, ordered by how much warning they gave. The Rams threw 53% of their passes on coin-flip downs and 25% on near-sure downs. Tennessee threw 20% and 48%.](../figures/6_giveaway.png)

This can be used before the game. We gave each offense a number from its *earlier* games only, then looked at the next one. The same man in the same season started 0.22 yards per second faster for every extra doubling of warning (0.10 to 0.33). None of 500 random reshuffles of the offenses did as well. It showed in 2024 and 2025, but not in 2023, when we had only 18 men. Part of it is simply winning, since a team that is ahead does not have to throw. And it is about starts, not sacks: pressure was no higher against the offenses that gave more warning.

**One opponent, one page.** This is the page we would hand Tampa Bay's staff before that Carolina game. Carolina's snaps are from weeks 1 to 17.

| Carolina's look | Snaps | League | Carolina passed | Rusher's usual start |
|---|---|---|---|---|
| 1st and 10+, under center | 146 | 34% | 18% | 13 inches behind |
| 1st and 10+, shotgun | 202 | 69% | 67% | 4 inches ahead |
| 3rd and 1 to 3, shotgun | 40 | 67% | 60% | 9 inches ahead |
| 3rd and 4 to 6, shotgun | 59 | 93% | 85% | 12 inches ahead |

The league column is the chance of a pass in those same situations. The first row says play the run: under center on first down, Carolina threw about half as often as others would. The third row is the one to warn him about. On passes there, rushers start as fast as on 3rd and 7 to 9, yet Carolina ran on four of every ten.

The last column comes from our call sheet, which pools every opponent over three seasons.

![Call sheet chart. Inches gained one second after the snap against his own coin-flip downs, for twelve situations. 4th and 4 to 6 is highest at 15 inches, 3rd and 4 to 6 gives 12, 1st and 10 in shotgun gives 4, and 1st and 10 under center is 13 inches behind.](../figures/5_call_sheet.png)

**A question for the film room.** On 3rd and 10 or more a pass is as likely as on 3rd and 4 to 6, yet rushers gain 8 inches instead of 12. They may be running a stunt, or guarding against a draw or a screen.

**A caution for the offense.** Passing from under center on 1st and 10 slows the rusher's start, but it did not buy fewer pressures: 11.4 per 100 rushes, against 8.7 from shotgun. A slow start is not the same as a safe pocket.

**For the scout.** Before crediting a fast start to the man, check the down. Take this much off his speed one second after the snap:

| Chance of a pass | 50% | 67% | 80% | 89% or more |
|---|---|---|---|---|
| Take off (yards per second) | 0 | 0.12 | 0.24 | 0.37 |

**How much does it matter?** For the same man in the same game, a start 0.37 yards per second faster goes with about 1.5 more pressures per 100 rushes, on a base of 12.

## Where the numbers come from

All data is from the contest files. The tracked men are the 2023 to 2025 draft classes, so this describes young players: 10,213 real pass rushes from the edge by 56 men in the regular season. The chance of a pass comes from gradient-boosted trees, and no game helps to estimate its own (AUC 0.82; 0.80 in preseason, 0.83 in the playoffs). Ranges come from resampling men. The gain stops growing at about 9 in 10, so we stop counting there. The opening plays were picked by rule, as the pair closest to the man's own averages. The attached notebook rebuilds every number and figure here.

The notebook ends with a ten-second game. For six snaps you are the rusher. Half the time we tell you what is coming, and half the time you guess. Then you race yourself, as Diaby did. His legs did not change between the third quarter and the last 18 seconds. What he knew did.
