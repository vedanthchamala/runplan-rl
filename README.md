# runplan-rl

I'm trying to take a small open-source language model that writes bad running training plans and make it write good ones with reinforcement learning.

Nothing is trained yet, this is where I write down what I've done so far.

Why running plans? Mostly because I run and I like the topic. It also happens to be a good fit bc a plan is easy to write badly, there's a lot of published coaching to check against, and you can score one with plain code.

Small models are bad at this. Here is what Qwen3 1.7B wrote for someone who runs 35 miles a week and has a marathon in 14 weeks:

```
W1: Mon rest | Tue easy 3 | Wed rest | Thu easy 3 | Fri rest | Sat easy 3 | Sun long 5 | total 11
W2: Mon rest | Tue easy 4 | Wed rest | Thu easy 4 | Fri rest | Sat easy 4 | Sun long 6 | total 13
W3: Mon rest | Tue easy 5 | Wed rest | Thu easy 5 | Fri rest | Sat easy 5 | Sun long 7 | total 15
...
W14: Mon rest | Tue easy 16 | Wed rest | Thu easy 16 | Fri rest | Sat easy 16 | Sun long 18 | total 37
race 26.2
```

The first week is 11 miles. Every run gets a mile longer each week until the end, there is no taper, the totals are wrong, and the race isn't in a week.

Here is the setup:

```
sampler --> runner --+--> prompt ----------> model --> plan --+
                     |                                        v
rules.yaml ----------+--> rule builder --> rules --------> checker --> reward
                          (the model never sees these)
```

I make up a runner (race, experience, weekly miles, days they can run, weeks until the race) and turn that into a request like "I'm training for a marathon that's 16 weeks away, I run 24 miles a week and can run 3 days a week". The model writes a plan. Separately I look up what a reasonable plan for that runner needs, and a checker scores the plan against that. The model is never shown the rules. It only gets the score.

A plan gets 0 if it doesn't parse, has the wrong number of weeks, uses more run days than the runner has, or has no race in the last week. Otherwise it is scored on ten rules. They cover starting near the runner's current mileage, building up slowly, getting the long run long enough, and tapering before the race. A rule gives 1 if the plan is inside its range and less the further outside it is, down to 0 at 25% past the limit. The reward is the average of the ten. The numbers are in `rules.yaml` along with where each one came from.

## Nov 28

Set up the project and wrote a first set of 17 rules from Hal Higdon's plans and summaries of a few other coaches.

## Nov 29

Scored Higdon's actual plans against my rules and they failed. His novice marathon plan has a week where the long run is 52% of the mileage and my limit was 50%. The race broke a rule too, because going from a 20 mile long run to 26.2 is a 31% jump and I allowed 30%. I rewrote the rules so the published plans pass, and those plans are tests now.

I also had peak mileage depend on experience level. Then I saw that Hansons' beginner marathon plan peaks at 57.5 miles on 6 days a week, and FIRST, which is for experienced runners, peaks around 32 on 3 days. Peak mileage depends on days per week now.

## Nov 30

Fixed the made-up runners. I had beginners starting from almost nothing, but Higdon's beginner plans expect 9 to 12 miles a week before a half and 15 to 25 before a marathon.

Took tempo and interval workouts out for now. None of the plans I had encoded use them, so I had no way to test those rules, and every way I tried to score them could be gamed. Plans are only easy runs, long runs and the race at the moment. One side effect is that experience level doesn't change the score yet.

## Dec 1

Ran five small models on the same 60 runners. All of them got 0 on every plan. Almost none wrote the race inside a week line. My prompt explained that in a sentence, but the example line I gave was a normal week. I added one example line with a race in it and Qwen3 went from 0% valid plans to 48%.

| Model | Valid plans | Average reward |
|---|---|---|
| Qwen3 1.7B | 48% | 0.29 |
| Gemma 3 1B | 20% | 0.15 |
| Qwen2.5 1.5B | 18% | 0.12 |
| Llama 3.2 1B | 12% | 0.08 |
| SmolLM2 1.7B | 10% | 0.06 |

I also tried putting the rules in the prompt. That made it worse, Qwen3 dropped to 2% valid.

I'm going to train Qwen3 1.7B. SmolLM2 scored lowest, but only 6 of its 60 plans were valid and that is too few to learn from. These numbers are from compressed versions of the models running on my laptop, so I'll measure again on the real weights.

Set aside the test runners: every half marathon runner with 10 weeks to go and every marathon runner with 15. Training never sees those.

## Dec 2

Measured the real Qwen3 1.7B weights on 200 of the test runners. First try: 64% of plans valid, average reward 0.42. It wrote 4 run days a week for everybody, so all 38 runners who can only run 3 days scored 0. A runner who always scores 0 teaches the model nothing, so I had to fix that before training.

Sampling more plans per runner didn't help, 0 of 64 came out with 3 days. Rewording one sentence in the system prompt did, 63 of 64.

With the new prompt 86% of plans are valid and the average reward is 0.55. That is the number to beat. It now writes 3 days for almost everybody, which passes, but it still isn't reading how many days the runner has.

Next up: write the training loop, try it on a tiny model, then train.

To run the tests you need [uv](https://docs.astral.sh/uv/):

```
uv sync
uv run pytest
```

None of this is training advice.
