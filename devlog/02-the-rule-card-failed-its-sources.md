# My rules failed the plans they were based on

*29 Nov 2026*

The first version of the rules had 17 of them. The numbers came from Hal Higdon's plans, summaries of Daniels, Pfitzinger and Hansons, a 2025 injury study and a couple of taper meta-analyses. I'd tagged each rule with how well I'd checked it, and the tags were not flattering: 1 checked against the actual source, 8 against summaries, 8 that were basically my judgment.

The plan was to pick the numbers first and test them against published plans later. That was backwards.

## Scoring Higdon against my own rules

I pulled the full week-by-week tables for four of Higdon's plans (marathon Novice 1 and Intermediate 1, half Novice 1 and Intermediate 1) and scored them. Since the rules were meant to be built on these plans, they should have passed easily.

The long run share cap failed. Novice 1 hits 52% in week 10 and my cap for beginners was 50%. Intermediate 1 hits 47% in both of its 20-mile weeks against a cap of 45%. I'd measured the wrong week: the highest-mileage week (18 of 44 miles) instead of the week where the long run takes the biggest share (20 of 43).

The race broke a rule all by itself. I had "no run more than 30% longer than your longest recent run". Going from a 20-mile long run to the 26.2 mile race is 31%. Same for 10 miles to a half.

And Intermediate 1 goes 30, 26, 36 miles over three weeks, which was one mile over my weekly increase limit.

## Other things that turned up

Both of my held-out rules were bad picks. One was the "10% rule" for single runs, which Higdon breaks 7 to 9 times per plan. The other was "long run under 30% of the week", which at best 4 of 11 weeks in any of his plans meet. A 16-mile long run would need a 53-mile week. Worse, the rules I *was* rewarding force you to break both, so those scores would have dropped as the model got better. That tells you nothing about generalization.

I'd also cited Daniels for a weekly mileage rule he doesn't have. His guideline is to add about a mile per run every third or fourth week, and he argues against increasing every week. My rule was really fitted to Higdon.

The big one: I had peak mileage depending on experience level. Then I lined up the plans I could find by how many days a week they run.

| Run days | Marathon peak | Half peak |
|---|---|---|
| 3 | 32 to 37 | 20 to 27 |
| 4 | 40 | 23 to 26 |
| 5 | 44 to 45 | 30 to 34 |
| 6 | 55 to 61.5 | 36 to 50 |

Hansons' *beginner* marathon plan peaks at 57.5 miles on 6 days. FIRST, which is aimed at experienced runners, peaks around 32 on 3. Experience barely matters next to days per week.

## One coach, or several?

I went back and forth on this. One coach gives you a consistent rulebook, but then "good plan" just means "Higdon plan". Taking the best number from each coach is worse, because you end up with combinations nobody recommends. I already had one: a 16-mile minimum long run borrowed from Hansons, who only argues for that because his runners are doing six days a week at high volume, sitting next to Higdon's low mileage.

What I landed on is treating the coaches as an envelope. A rule's range has to be wide enough that every decent published plan passes it. A plan only counts as unsound if all of them would reject it. And each published plan becomes a test case that has to score about 1.0, otherwise the rule is what's wrong.

## What changed

- Peak mileage floor depends on the race and days available, set about 10% under the lowest published peak for that many days.
- The long run share cap depends on how many days you run that week: 60% on three days down to 45% on six.
- The race and week 1 are exempt from the long run jump rule.
- New held-out rules that the published plans actually satisfy: no run under 2 miles, and an easy day before the race.
- The taper has a lower bound too, since the studies say to keep running, just less.

Higdon's plans now score 1.000, 1.000, 0.991, 0.991 and 0.982 (the half novice plan is in there twice, with and without its optional midweek run). The half plans lose a little in weeks where he schedules a 5K or 10K race, which my plan format can't represent.

What I took from this: encode the real plans first, then fit the rules to them.
