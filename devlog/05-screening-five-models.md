# Every model scored zero, then one line fixed it

*1 Dec 2026*

## The prompt

My first prompt was one long message: the runner's details, then format rules, then an example. But nobody asking for a training plan types out a format spec. So it's split the way an actual app would do it.

```
system prompt (fixed, written once)        user message (changes per runner)
+--------------------------------+         +----------------------------------+
| You write running plans.       |         | I'm training for a marathon      |
| One line per week, like this:  |         | that's 16 weeks away. I'm an     |
|   W1: Mon rest | Tue easy 3 ...|         | intermediate runner, currently   |
| Each day is rest, easy, long   |         | running 24 miles a week, and I   |
| or race. ...                   |         | can run 3 days a week. Write me  |
+--------------------------------+         | a 16-week training plan.         |
                                           +----------------------------------+
```

The system prompt carries the format. The user message is just what a runner would say.

## Picking a model

I wanted the model with the most room to improve, so I ran five small open ones on the same 60 runners on my laptop and scored everything.

First run: 0 valid plans out of 600. Every model. I ran it both with the rules hidden and with the rules written into the prompt, and it was zero either way.

That's exactly the situation I'd said should stop the project before training, so I needed to know if the models were hopeless or my prompt was. I checked each of the four basic requirements separately. Qwen3 1.7B was fine on most of it: 58 of 60 plans parsed, 53 had the right number of weeks. What nearly nobody did was put the race inside a week. At most 6 of 60 for any model. Qwen3 would write a clean plan and then do this:

```
W14: Mon rest | Tue easy 16 | Wed rest | Thu easy 16 | Fri rest | Sat easy 16 | Sun long 18 | total 37
race 26.2
```

My system prompt explained the race in a sentence, but the one example line I showed was a normal training week. Small models copy examples far better than they follow written instructions.

## One more example line

I added a second example showing a final week with the race in it:

```
W12: Mon rest | Tue easy 3 | Wed rest | Thu easy 2 | Fri rest | Sat rest | Sun race 13.1 | total 18.1
```

and ran all five again.

| Model | Valid plans | Reward, all plans | Reward, valid plans only |
|---|---|---|---|
| Qwen3 1.7B | 48% | 0.29 | 0.61 |
| Gemma 3 1B | 20% | 0.15 | 0.76 |
| Qwen2.5 1.5B | 18% | 0.12 | 0.64 |
| Llama 3.2 1B | 12% | 0.08 | 0.65 |
| SmolLM2 1.7B | 10% | 0.06 | 0.57 |

## Why I'm not training the worst one

The original idea was to train whichever scored lowest. That's SmolLM2 at 0.06. But only 6 of its 60 plans were valid. If nine tries out of ten come back as a flat 0, there's almost nothing to learn from.

Qwen3 1.7B gets a valid plan about half the time, which is enough to get started, and at 0.29 it still has a long way to go. It's also bad at the right things. On its valid plans:

| Rule | Score |
|---|---|
| Peak week high enough | 0.04 |
| Weekly total matches the days | 0.14 |
| Longest run in range | 0.16 |
| Week 1 near current mileage | 0.23 |
| Taper | 0.56 |

It writes neat plans that pay no attention to the runner. Someone running 35 miles a week gets a first week of 11 (which is the number in my example line), a little more each week, no taper, and totals that don't add up. All of that is what the reward is for.

## Two things I didn't expect

Writing the rules into the prompt made it worse. With each runner's rules spelled out, Qwen3 dropped from 48% valid to 2% and Gemma 3 from 20% to 0%. My guess is the extra text pushes the format instructions out of focus. Either way, for models this small a better prompt isn't going to do it, which is a decent argument for training.

Some rules are nearly free. Every model got about 1.0 on the weekly increase limit and the long run jump limit, because a timid plan passes those without trying. That's why valid plans start around 0.6. On valid plans the real room to improve is 0.6 to 1.0.

## Keep in mind

These numbers are from 60 runners, one plan each, on the compressed versions of the models that Ollama runs. Good enough to rank them. The real "before" number needs the exact weights I train.

## Next

Training Qwen3 1.7B. Before that: set aside the test runners, measure the baseline on the real weights, and write a reference planner so I know every sampled runner has a plan that can score 1.0.
