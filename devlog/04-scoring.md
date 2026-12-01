# Scoring, and why there are no workouts yet

*30 Nov 2026*

## Who knows what

```
runner --> rule builder --> this runner's rules --+
                                                  v
runner --> prompt --> model --> plan ---------> checker --> reward
```

The rule builder takes a runner and the rule card and works out that runner's numbers. I thought about having it read the runner's details back out of the prompt text, since a real deployed model only has the prompt to go on. But in training I make the runner first and write the prompt from it, so parsing it back out would just add a step that can break, and it would tie the grader to however the prompt happens to be worded.

The checker takes the plan and those rules. It doesn't get the runner.

## Partial credit

Inside a rule's range you get 1.0. Outside, the score drops in a straight line and reaches 0 once you're 25% past the limit. With a peak mileage floor of 36:

| Peak week | Score |
|---|---|
| 36 or more | 1.00 |
| 33 | 0.67 |
| 30 | 0.33 |
| 27 or less | 0.00 |

I considered bands instead, like "within 10% gets 0.75". The trouble is that a plan going from 19% off to 11% off gets nothing for the improvement. For training I want every step in the right direction to count.

The reward is the plain average of the rewarded rules. I'm not weighting rules by how good their evidence is. The evidence is thin all round, and pretending some rules are worth 1.3x others would be made-up precision. The four basic checks still give a flat 0 if they fail.

## The held-out rules

Two rules get scored on every plan and never go into the reward: no run under 2 miles, and rest or a very short run the day before the race. If those go up after training, the model picked up good habits on its own. If they go down, it's probably cheating somewhere, like hitting its weekly mileage with a bunch of half-mile runs.

## Workouts

The first rules included five about hard sessions: tempo runs and intervals, how many a week, how much fast running in one session.

Two problems showed up once I built the checker.

First, none of the published plans I'd encoded have any. Higdon's novice and intermediate plans are all easy runs, long runs and the race. Those five rules had nothing testing them.

Second, I couldn't find a way to score them that didn't have a hole in it. If a plan with no hard sessions gets 1.0 on all five, a third of the reward is free. If I instead skip rules that don't apply, a mediocre plan can add one tiny correct tempo run, pull four perfect scores into its average, and go up without being any better.

There also wasn't any rule saying it's bad to leave workouts out. That would need a properly sourced minimum for advanced runners, and I haven't read a plan table that has workouts in it.

So version 1 has none. A day is `rest`, `easy`, `long` or `race`, and anything else fails the first check. The five rules are still in `rules.yaml` under `deferred` with their sources, waiting for version 2.

## The cost

The cap on hard sessions was the only rule that looked at experience. Without it, a beginner and an advanced runner who are otherwise identical get graded exactly the same. Experience still affects what mileage a runner gets sampled with, and I'm keeping it in the prompt because a real person would mention it. But right now the model can ignore it and lose nothing.

So I should be honest about what version 1 teaches: how to structure volume. The build, the long run, the taper. Not workouts, and not adapting to experience.

That leaves ten rewarded rules, each worth a tenth, and two held out.
