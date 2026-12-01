# Starting out: what the task is

*28 Nov 2026*

The goal in one line: take a small open model that writes poor running plans, train it with RL until it writes sound ones, and measure the difference on runners it never trained on.

I want to be clear with myself about what the point is. It's the improvement. I chose running plans because I like the topic, but what I'm trying to show is that a real open model gets measurably better at a task. The environment and the scoring are there to make that number believable, they aren't the project.

## One episode

```
profile = sample_profile()      # race, experience, weekly miles, days available, weeks to race
rules   = build_rules(profile)  # this runner's numbers
prompt  = render(profile)       # the runner's request, no rules in it
plan    = model(prompt)
reward  = check(plan, rules)
```

It's a single step. The model reads the request, writes the whole plan in one go, and gets one score back. There's no back and forth in version 1. I might add revision turns later.

## Choices I made on day one

I'm hiding the rules from the model. If they were in the prompt this would turn into an instruction-following test, which isn't what I'm after. The model should have to learn what a sound plan is from the reward.

Rules are ranges, not answers. Real coaches disagree, and there are many reasonable plans for the same runner. A rule says something like "longest run between 16 and 22 miles" and a plan passes if it's inside.

The checker doesn't get to see the runner. It gets the plan and that runner's rules. I want it to be a generic grader, with everything runner-specific handled in one place before it.

Before any rule is scored, four basic things have to hold: the output parses, the number of weeks is right, no week has more run days than the runner has free, and the race is in the last week. Miss any and the reward is 0.

## Guardrails

A couple of rules will be scored but left out of the reward, to see if training improves things I never rewarded.

There's a hard stop before training. If the model I pick already scores well, or scores zero on everything, I change the model or the task before spending anything on GPUs. (That stop did fire. See the [screening notes](05-screening-five-models.md).)

And the budget is small. Everything except training has to run on my laptop. Training gets about $30 a month of rented GPU, which means a 1 to 2 billion parameter model with a LoRA adapter, and a 10-minute timed test run before anything bigger so I know what it costs.
