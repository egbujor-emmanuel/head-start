# Head Start

**What knowing a pass is coming is worth, in Combine speed**

It is the last week of the 2025 season, and Tampa Bay leads Carolina by six in the third quarter. YaYa Diaby lines up on the edge for 1st and 10. It could be a run or a pass. It is a pass, and one second after the snap he is moving at 3.79 yards per second.

Now there are 18 seconds left. Carolina is down two, on its own 3-yard line. It is 1st and 10 again, from the same shotgun look, and everyone in the stadium knows what is coming. One second after the snap Diaby is moving at 4.27.

Same man, same game, same down and distance. The Combine tells us how fast he is. It does not tell us how much of a fast start came from his legs and how much came from knowing.

One pair of plays proves nothing, even one picked by rule: of 565 such pairs, it is the closest to the man's own averages. So we measured it on every edge rush by the young players the contest tracks, and put it in a unit scouts already use.

## Every man races himself

![Animated race. 23 lanes, one per edge rusher. In each lane a grey dot shows his average on coin-flip downs and a blue dot his average on near-sure passes. After 1.5 seconds blue leads in 22 of 23 lanes, by 16 inches on average.](../figures/0_race.gif)

We estimate the odds of a pass from what anyone can see before the snap: down, distance, field position, score, clock, win probability, shotgun and hurry-up. Then we compare each edge rusher with himself on two kinds of down. On *coin-flip* downs a pass was 41% to 62% likely. On *near-sure* downs it was 87% or more. Every play in the race is a real pass with no fake handoff.

All 23 men with at least 15 rushes of each kind were moving faster after one second when a pass was near sure, by 0.36 yards per second on average. After one second they were 9 inches further upfield. Put another way, they reached the same spot 0.07 seconds sooner.

## Is it really knowing?

Obvious passing downs differ in other ways. Blockers set differently, and rushers line up wider. So we looked for a play that separates what a man *expects* from what he *sees*: **a run on a down that looked like a pass**. If he is only reacting to pass blocking, he should not start quicker there. If he is acting on what he expects, he should.

We also needed men who are on the same field but have nothing to guess. Offensive tackles know the play.

![Two panels of four estimates each. Edge rushers gain speed as the odds of a pass rise, on real passes and, less, on runs. Tackles gain on passes and show little change on runs. The regular season and the unseen preseason and playoff games agree.](../figures/2_knowing.png)

We count in *doublings* of the odds of a pass, because people slow down roughly in step with the logarithm of what they have to weigh up ([Hick, 1952](https://doi.org/10.1080/17470215208416600)). Each man is compared only with himself in the same game, with his line-up spot and the shotgun held fixed. Ranges come from resampling men, not plays.

In the regular season, each doubling adds 0.119 yards per second to an edge rusher's start on real passes. On runs that looked like passes it still adds 0.043 after half a second, while tackles gain nothing.

**Then we tried to break it.** All of this was found in regular-season games. We fixed the code and the pass marks, and only then opened the speeds from preseason and playoff games, once. Three things had to hold after correcting for asking three questions. All three did:

| | Regular season | Unseen games | 90% range, unseen |
|---|---|---|---|
| Edge rushers, real passes | +0.119 | **+0.125** | 0.104 to 0.146 |
| Edge rushers, runs that looked like passes | +0.043 | **+0.025** | 0.000 to 0.049 |
| Edge rushers minus tackles, both kinds of play | +0.041 | **+0.039** | 0.014 to 0.064 |

The result on passes is firm. The result on runs only just passed: its range touches zero, and tackles crept up a little on those runs too (+0.019). So we use it as support and rest the price on passes. Most of these men also played in the regular season, so this is a test on new games rather than on new men.

## What is it worth in Combine speed?

Take a down that goes from a coin flip to 8-in-9 sure: three doublings. In all, that adds 0.37 yards per second to a man's start. But tackles, who had nothing to guess, also move quicker on likely passes. So we take away what they gain and count only what is left: 0.12 yards per second. It is a deliberately strict count.

How much faster would a man have to be at the Combine to start that well while guessing? The sensors give us the exchange rate. Edge rushers with a higher tracked top speed in the 40-yard dash also start faster in regular-season games (r = 0.52, 31 men).

![Scatter plot of 31 edge rushers. Tracked Combine top speed on the horizontal axis, speed one second after the snap on the vertical axis, with a rising line. Arrows show that 0.12 yards per second of extra start equals 0.33 yards per second of Combine speed.](../figures/3_price.png)

**Knowing is worth 0.33 yards per second of Combine top speed (90% range 0.13 to 0.59).** The typical gap between two edge rushers is 0.38. So knowing covers about nine-tenths of the gap between one edge rusher and the next.

A price like this depends on choices, so we tried 576 ways of counting. They differ in who counts as an edge rusher, whether tackles are subtracted, which games, which Combine measure, whether body weight is held fixed, and more. In 292 of them the Combine measure has no sure link to game speed, so there is no exchange rate. That covers every version that uses speed one second into the 40, which is worth knowing by itself: the first second of a sprint said little about the first second of a rush. In the 284 that do give a price, ours is the 47th smallest.

![Chart of the 284 ways that give a price, sorted from smallest to largest, each with its 90% range. The headline is marked near the low end. Marks below show which choices each version makes.](../figures/4_ways.png)

One choice matters most, and we changed it after the test above. The test took every man *listed* as an end or outside linebacker. Some of those men mostly line up inside. The price uses only snaps where he lined up on the edge, which is the job we are talking about. With listed positions the price is 0.17. The test holds up either way. The unseen games have too few rushes per man to measure the link to the Combine again, so the price itself comes from the regular season.

## Using it on Tuesday

![Call sheet chart. Inches gained one second after the snap against his own coin-flip downs, for twelve situations. 4th and 4 to 6 is highest at 15 inches, 3rd and 4 to 6 gives 12, 1st and 10 in shotgun gives 4, and 1st and 10 under center is 13 inches behind.](../figures/5_call_sheet.png)

A quicker start matters. For the same man in the same game, at the same odds, down and distance, each extra yard per second after one second goes with 4.1 more pressures per 100 rushes, on a base of 12. In the unseen games it was 5.2.

**For the defense.** The call sheet shows where the head start already comes free and where it is being left on the field. On 3rd and 10 or more a pass is as likely as on 3rd and 4 to 6, 93% in both. Yet rushers gain only 8 inches instead of 12. Compare the same man in the same season at the same odds, and he is still 0.10 yards per second slower, or about 2 inches. The preseason and playoff games show the same, though 2024 on its own does not. Rushers may be guarding against a draw or a screen. We noticed this after looking, so it is a question for a line coach to take to the film, not a verdict.

**For the offense.** A 1st and 10 pass from shotgun hands the rusher 4 inches. The same down thrown from under center, with no fake at all, puts him 13 inches behind his own coin-flip start. Part of that is the lower odds of a pass (37% against 73%), and part may be the formation itself. For a tackle facing a faster man, those 17 inches are worth a call or two on early downs.

**For the scout.** Before crediting a fast start to the man, check the down. A highlight reel of third downs flatters everyone on it. The adjustment is simple: take off 0.12 yards per second for every doubling of the odds. What is left is closer to the speed he brings when he has to guess, and that is the number to put beside his 40.

## Try it on yourself

The same thing happens at a traffic light, on a starting line, or when a colleague finishes your sentence. The last section of our notebook has a ten-second game. You get six snaps. Half the time you are told what is coming, and half the time you guess. It then races your two selves side by side, next to the NFL's.

## Where the numbers come from

All data is from the contest files: 2023 to 2025 player tracking, Combine tracking, Combine results and play records. The tracked men are the 2023 to 2025 draft classes, so this describes young players. In the regular season that is 10,213 real pass rushes from the edge by 56 men. The odds come from gradient-boosted trees, and no game helps to estimate its own odds (AUC 0.82; 0.80 in preseason and 0.83 in the playoffs). Before running the test we planted known answers in made-up plays and checked that it found them, and found nothing when nothing was planted. The attached notebook rebuilds every number and figure here from the contest files alone.
