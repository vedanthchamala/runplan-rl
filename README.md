# runplan-rl

I'm trying to take a small open-source language model that writes bad running training plans and make it write good ones with reinforcement learning. The thing I care about is the before/after number: how much better the model gets, measured on runners it never saw during training.

Nothing is trained yet. So far I've built the environment that scores plans, picked a model, and found out a few of my early assumptions were wrong. This README is a running write-up that I add to as I go. Longer notes on each step are in [`devlog/`](devlog).

Why running plans? Mostly because I run and I like the topic. It also happens to be a good fit: a plan is easy to write badly, there's a lot of published coaching to check against, and you can score one with plain code.

## The problem

Ask a model with 1 or 2 billion parameters for a training plan and you get something that looks right and isn't. This is what Qwen3 1.7B wrote for a marathoner who already runs 35 miles a week:

```
W1: Mon rest | Tue easy 3 | Wed rest | Thu easy 3 | Fri rest | Sat easy 3 | Sun long 5 | total 11
W2: Mon rest | Tue easy 4 | Wed rest | Thu easy 4 | Fri rest | Sat easy 4 | Sun long 6 | total 13
W3: Mon rest | Tue easy 5 | Wed rest | Thu easy 5 | Fri rest | Sat easy 5 | Sun long 7 | total 15
...
W14: Mon rest | Tue easy 16 | Wed rest | Thu easy 16 | Fri rest | Sat easy 16 | Sun long 18 | total 37
race 26.2
```

Week 1 is 11 miles for someone running 35. It adds a mile to every run each week with no easier weeks and no taper, the weekly totals don't add up, and the race is stuck on the end instead of being in a week. It's neat and it ignores the runner completely.

## How it fits together

```
sampler --> runner --+--> prompt ----------> model --> plan --+
                     |                                        v
rules.yaml ----------+--> rule builder --> rules --------> checker --> reward
                          (the model never sees these)                   |
                                                                         +--> nudges the model
```

The sampler makes up a runner: which race, experience level, current weekly miles, how many days they can run, and how many weeks they have. That runner goes two ways. One way it becomes a prompt, written the way a person would ask. The other way it goes to the rule builder, which looks up what a sound plan for that runner needs: where week 1 should start, how high the biggest week should get, how long the longest run should be, what the taper should look like.

The model only sees the prompt. It writes a plan, the checker scores the plan against that runner's rules, and the score is the reward.

A few choices I made early that everything else hangs on:

The rules are hidden from the model. If I put them in the prompt I'd be testing whether it can follow instructions. Hidden, it has to pick up good practice from the reward alone.

The rules are ranges. "Longest run between 16 and 22 miles", that kind of thing. There's no single right plan, and lots of different plans can get full marks, so the model isn't being pushed toward one template.

The checker never sees the runner. It gets the plan and the rules built for that runner and nothing else, which keeps it a dumb, reusable grader.

## Scoring

Four things have to be true or the plan gets a flat 0: it parses, it has the right number of weeks, no week uses more run days than the runner has, and the race is in the last week.

After that there are ten rules, each scored from 0 to 1. Inside the allowed range is a 1. Outside it the score slides down in a straight line and hits 0 at 25% past the limit:

```
score
 1.0 |----------------.
     |                 \
     |                  \
 0.0 |___________________\___________
       inside the range   ^
                          25% past the limit
```

So a peak week of 33 miles against a floor of 36 gets 0.67, not zero. I went with a slide over bands ("within 10% gets 0.75") because with bands the model gets nothing for moving from 19% off to 11% off. The reward is just the average of the ten.

The ten rules cover: starting near the runner's current mileage, not ramping weekly mileage too fast, taking an easier week every so often, getting the peak week high enough, getting the longest run into the right range, not jumping the long run too much at once, tapering, having exactly one long run a week, not letting the long run eat too much of the week, and making the stated weekly total match the days.

Two more rules get scored but never count toward the reward: no run under 2 miles, and an easy day before the race. If those improve after training, the model learned something I didn't pay it for. If they get worse, it's probably gaming the other ten.

All the numbers live in [`rules.yaml`](rules.yaml), each with where it came from and how well I checked it.

## Things I got wrong, or didn't expect

**My first set of rules failed the plans it was based on.** I wrote the rules from Hal Higdon's plans and a pile of summaries, then finally scored Higdon's actual plans against them. They failed. His novice marathon plan has a week where the long run is 52% of the mileage and my cap was 50%. The race itself broke my "don't jump the long run more than 30%" rule, because 20 miles to 26.2 is 31%. Now the published plans are test cases and the rules have to fit them. [More in the notes.](devlog/02-the-rule-card-failed-its-sources.md)

**Days per week matter more than "experience".** I had peak mileage depending on whether you're a beginner or advanced. Then I found that Hansons' beginner marathon plan peaks at 57.5 miles (on 6 days) while FIRST, which is for experienced runners, peaks around 32 (on 3 days). Peak mileage follows how many days you run. The rules key on days now. [Notes.](devlog/02-the-rule-card-failed-its-sources.md)

**Beginners aren't starting from zero.** I assumed beginners run something like 0 to 9 miles a week. Higdon's own beginner plans assume you already run 9 to 12 before a half and 15 to 25 before a marathon. [Notes.](devlog/03-realistic-runners.md)

**I took hard workouts out.** The first version had rules for tempo and interval sessions. None of the published plans I had encoded contain any, so nothing was checking those rules, and every way I tried to score them could be gamed. Version 1 plans are easy runs, long runs and the race. That has a cost: experience level no longer affects the score at all. [Notes.](devlog/04-scoring.md)

**Every model scored zero the first time.** Five models, 600 plans, not one valid. Almost none of them wrote the race inside a week line. My prompt described the race in words but the example I gave was a normal training week, and small models copy examples much better than they follow instructions. One extra example line took Qwen3 from 0% valid plans to 48%. [Notes.](devlog/05-screening-five-models.md)

**Telling the model the rules made it worse.** I also tried writing each runner's rules straight into the prompt. Qwen3 went from 48% valid plans to 2%. The extra text seems to crowd out the format instructions. So for models this size, a better prompt isn't the fix.

**The worst model isn't the one to train.** My plan was to pick whichever model scored lowest, for the biggest improvement. The lowest was SmolLM2, but only 6 of its 60 plans were valid, and a model can't learn much from a reward that's 0 nine times out of ten. Qwen3 gets a valid plan about half the time and is still bad at the right things.

## Notes

The longer write-ups, in order:

1. [Starting out: what the task is](devlog/01-the-task.md)
2. [My rules failed the plans they were based on](devlog/02-the-rule-card-failed-its-sources.md)
3. [What does a realistic runner look like?](devlog/03-realistic-runners.md)
4. [Scoring, and why there are no workouts yet](devlog/04-scoring.md)
5. [Every model scored zero, then one line fixed it](devlog/05-screening-five-models.md)

## Screening numbers

Five models, the same 60 runners each, run on my laptop through Ollama.

| Model | Valid plans | Reward, all plans | Reward, valid plans only |
|---|---|---|---|
| Qwen3 1.7B | 48% | 0.29 | 0.61 |
| Gemma 3 1B | 20% | 0.15 | 0.76 |
| Qwen2.5 1.5B | 18% | 0.12 | 0.64 |
| Llama 3.2 1B | 12% | 0.08 | 0.65 |
| SmolLM2 1.7B | 10% | 0.06 | 0.57 |

I'm going with Qwen3 1.7B. These are rough: one plan per runner, and Ollama runs compressed versions of the models. They're good enough to rank the candidates. The real "before" number has to come from the exact weights I end up training.

## Where things are

- [x] Rules, with sources (`rules.yaml`)
- [x] Runner sampler, plan parser, rule builder, checker, prompt (`runplan/env`)
- [x] Four Higdon plans as test cases, scoring 0.98 to 1.00
- [x] Screening harness and a model picked (`runplan/eval`)
- [ ] Set aside the runners the model never trains on
- [ ] Baseline on the real Qwen3 weights
- [ ] A reference planner, to prove every sampled runner has a plan that scores 1.0
- [ ] Training loop, tried locally on a tiny model first
- [ ] The actual training run, on a rented GPU with a small budget
- [ ] Before/after results and the trained adapter

## Running it

You need [uv](https://docs.astral.sh/uv/).

```
uv sync
uv run pytest
```

To redo the screening, install [Ollama](https://ollama.com), pull a model, and:

```
uv run python -m runplan.eval.screen --models qwen3:1.7b --n 60
uv run python -m runplan.eval.report
```

## Caveats

This is not training advice. The rules are a draft built mostly from published plans, and `rules.yaml` is upfront about which numbers I checked at the source and which are my own judgment.

Version 1 is narrow on purpose: half marathon and marathon only, distances and day types only, no paces, no workouts, one way of wording the request.

[SPEC.md](SPEC.md) has the full design and [STATUS.md](STATUS.md) has the current state.
