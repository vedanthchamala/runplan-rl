# runplan-rl: spec

## In one sentence

Take a small open-source model that writes poor running training plans and make it write sound ones with RL post-training, measured on runners it never trained on.

## Purpose

The headline is the improvement: a before/after number for a real open model on a held-out test. The environment, the reward and the evaluation exist to make that number real and believable.

## What exists when this is done

| Part | What it is |
|---|---|
| Rule card | `rules.yaml`: every rule with its parameters, source and evidence tier |
| Environment | Profile sampler, rule builder, prompt renderer, plan parser, checker, reference planner |
| Results | Before/after table on held-out profiles with baselines alongside |
| Model | The trained LoRA adapter on Hugging Face with a model card |
| Evidence | Training curves, per-rule pass rates, side-by-side plans, failure examples |

## The task

```
profile = sample_profile()      # race, experience, weekly miles, days available, weeks to race
rules   = build_rules(profile)  # profile -> rule parameters
prompt  = render(profile)       # the runner's request; a fixed system prompt gives the output format; rules are hidden
plan    = model(prompt)
reward  = check(plan, rules)    # generic, knows nothing about the runner
```

- **Races.** Half marathon and marathon.
- **Hidden rules.** The model is never shown the rule parameters. It has to learn sound practice from the reward.
- **No single right plan.** Rules are ranges, so many different plans score full marks.
- **Two-part prompt.** A fixed system prompt gives the output format and what the gates require. The user message is the runner's request in one wording: "I'm training for a marathon that's 16 weeks away. I'm an intermediate runner, currently running 24 miles a week, and I can run 3 days a week. Write me a 16-week training plan."

## Profiles

Race and experience are drawn uniformly, then days available, then current weekly miles from the range below, capped by the days.

| Experience | Days available | Weekly miles, half | Weekly miles, marathon | Cap on weekly miles by days |
|---|---|---|---|---|
| Beginner | 3-6 | 9-18 | 15-25 | 3: 21, 4: 24, 5: 25, 6: 25 |
| Intermediate | 3-6 | 14-30 | 20-40 | 3: 27, 4: 32, 5: 37, 6: 40 |
| Advanced | 3-6 | 28-50 | 30-60 | 3: 33, 4: 42, 5: 50, 6: 60 |

Weeks to race: 8-12 for a half, 12-18 for a marathon.

The beginner floors are stated prerequisites: Higdon asks for 3 miles three or four times a week before his novice half plan, and 15 to 25 miles a week before a marathon plan. The other ranges are centred on the first week of the published plans (Higdon intermediate half 17 and marathon 24, Pfitzinger 18/55 about 33). The widths and the caps by days are judgment calls. Days are not tied to experience: Hansons' beginner plan runs 6 days, and FIRST, for experienced runners, runs 3.

## Plan format

One line per week, all seven days, then the stated weekly total in miles:

```
W1: Mon rest | Tue easy 4 | Wed easy 5 | Thu rest | Fri easy 3 | Sat rest | Sun long 8 | total 20
```

Workouts: `rest`, `easy`, `long`, `race`. Lines that do not start with `W<n>:` are ignored. v1 has no tempo or interval sessions; a plan that contains one does not parse.

## Reward

1. **Gates.** Parses, right number of weeks, run days within days available, race on the final week. Any failure gives 0.
2. **Rules.** The unweighted mean of per-rule scores in [0, 1]. A rule scores 1.0 inside its range and falls in a straight line to 0 at 25% past the limit; a rule can set its own width in `rules.yaml`. Rules scored week by week take the mean over the weeks.

Rules marked `heldout` in `rules.yaml` are never rewarded. They are measured to test whether gains carry over to rules the reward never saw.

Every sampled profile must be satisfiable: a deterministic reference planner has to score 1.0 on it, or the sampler rejects it.

## Held-out runners

A runner is held out by weeks to race alone: every half marathon runner with 10 weeks and every marathon runner with 15. That is 340 of the 2,036 distinct runners. Training never samples them. Holding out a whole value means a test runner's nearest training neighbours need a plan of a different length, which a random split would not guarantee. Both values sit inside their ranges, so this tests interpolation, not extrapolation.

The test set is the first 200 distinct held-out runners from seed 0.

## Metrics

All on held-out profiles.

| Metric | Definition |
|---|---|
| Mean reward | Average reward |
| Valid-plan rate | Fraction passing all gates |
| Per-rule pass rate | Fraction of valid plans meeting each rule |
| Held-out rule pass rate | Same, for rules never rewarded |
| Diversity | How much plans differ across samples for the same profile |

## Baselines

Untrained model; untrained model with the rules written in the prompt; reference planner; supervised fine-tuning on reference-planner plans; a larger model as a ceiling.

## Phases

| # | Phase | Done when |
|---|---|---|
| 0 | Rule card | Every rule has a source and tier; contested rules flagged |
| 1 | Environment | Reference planner scores 1.0 on 1,000 profiles; each rule has a test plan that breaks only that rule; encoded published plans score high |
| 2 | Baselines | Results table; a model picked with headroom and non-zero reward |
| 3 | v1 training | Held-out reward clearly above the untrained baseline on 2 seeds |
| 4 | Analysis and release | README with results; adapter published |
| 5 | v2 | Revision turns improve final reward; throughput measured |
| S | Stretch | From-scratch GRPO reproduces the v1 curve |

Phase 2 is a hard gate. If the chosen model already scores high, or scores zero on every rule, pick another model or adjust the task before any training.

## Compute

- Everything except training runs on a laptop.
- Training runs on Modal within about $30 a month. Target model size 1-2B parameters on a 24 GB GPU.
- The model is Qwen3 1.7B (Apache 2.0), chosen from the local screening recorded in STATUS.md: about half its plans pass the gates, and its valid plans score low on the rules.
- The first Modal job is a 10-minute timed pilot. Run sizes are set from its measured cost per step.
- Every run has a timeout, a spend cap, checkpoints and resume.

## Non-goals

- Replacing a coach. Plans are not medical or training advice.
- Pace prescription. v1 models distance and workout type only.
- Workouts. v1 plans have easy runs, long runs and the race. Tempo and interval sessions, and the rules that cap them, are deferred in `rules.yaml`.
- Adapting to experience. It is in the profile and the prompt, but with workouts deferred no rule uses it, so two runners who differ only in experience are graded the same.
- Race distances other than half and marathon, and age adjustments, in v1.
