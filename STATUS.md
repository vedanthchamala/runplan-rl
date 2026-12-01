# Status

## Current phase

Phase 0 (rule card) at draft v1, waiting for review. Model chosen: Qwen3 1.7B. Phase 1 (environment): sampler, parser, rule builder, checker and prompt renderer exist; the reference planner does not.

## Done

- Project scaffold: uv, pytest, ruff.
- `rules.yaml` draft v1: 4 gates, 12 rules (10 rewarded, 2 held out), each with sources, tier and status. Five tempo and interval rules are kept under `deferred`.
- `runplan/env/profile.py`: profile dataclass and seeded sampler. Every experience level draws 3 to 6 days; mileage ranges are by race and experience, capped by the days.
- `runplan/env/parse.py`: plan format (rest, easy, long, race), parser and formatter.
- `runplan/env/rules.py`: builds one runner's gate and rule parameters from a profile and `rules.yaml`.
- `runplan/env/check.py`: gates, then a score per rule on a linear slide, then the mean of the rewarded rules.
- `runplan/env/render.py`: a fixed system prompt (output format and what the gates require) and a one-wording user message built from the profile. No rule numbers.
- `runplan/eval/`: local screening harness. `screen.py` runs models through Ollama on a fixed set of runners and saves every output; `report.py` summarizes and can re-score saved outputs; `rules_text.py` writes a runner's rules in words for the rules-shown condition.
- `tests/fixtures/`: the four Higdon plans (Half Novice 1 in its 3-day and 4-day forms) in the plan format.

## What changed in rule card v1

- Peak weekly floor is keyed on race and days available, not experience.
- Long-run share cap is keyed on the run days in each week, not experience.
- Long-run step cap exempts week 1 and the race.
- Weekly increase allowance raised to 1.25 miles per run day, fitted to the Higdon plans.
- Taper gained lower bounds for the week before the race and for race week.
- Tempo and interval sessions were taken out of the v1 plan format, and their five rules moved to `deferred`.
- Both held-out rules were replaced. The old ones are listed under `retired` with the reason.
- Sources and tiers corrected against a second research pass.

## Published plans against the checker

From `uv run pytest tests/test_fixtures.py` and the scores it checks:

| Plan | Reward | Rules below 1.0 |
|---|---|---|
| Higdon Marathon Novice 1 | 1.000 | none |
| Higdon Marathon Intermediate 1 | 1.000 | none |
| Higdon Half Novice 1, 3 days | 0.991 | one long run per week, 0.909 |
| Higdon Half Novice 1, 4 days | 0.991 | one long run per week, 0.909 |
| Higdon Half Intermediate 1 | 0.982 | one long run per week, 0.818 |

The half plans lose the long-run rule only in tune-up race weeks, which the plan format cannot express.

## Model screening, 1 December 2026

Five models run locally through Ollama (quantized weights), 60 runners from seed 0, one plan each at temperature 0.7, rules hidden. These numbers rank candidates. They are not the baseline, which has to be measured on the weights that get trained.

With the first system prompt, which had no race-week example, every model scored 0 on all 60 runners, with rules hidden and with rules shown. Almost no plan contained a race day in the plan format (at most 6 of 60 for any model).

With a race-week example line added to the system prompt (now the prompt in `render.py`; these runs are saved under `runs/experiments/race_example`):

| Model | Valid plans | Reward, all plans | Reward, valid plans | Gate failed most |
|---|---|---|---|---|
| qwen3:1.7b | 48% | 0.29 | 0.61 | run_days, race_day (14 each) |
| gemma3:1b | 20% | 0.15 | 0.76 | race_day (23) |
| qwen2.5:1.5b | 18% | 0.12 | 0.64 | race_day (19) |
| llama3.2:1b | 12% | 0.08 | 0.65 | parses (35) |
| smollm2:1.7b | 10% | 0.06 | 0.57 | run_days (29) |

- Qwen3's valid plans score lowest on peak weekly floor (0.04), stated totals (0.14), longest run (0.16) and starting mileage (0.23). They score 1.00 on the weekly increase cap, long-run step cap, long-run share cap and one long run per week.
- Writing the runner's rules into the prompt made things worse: Qwen3 fell from 48% valid to 2%, Gemma 3 from 20% to 0%.
- Models other than Qwen3 have 6 to 12 valid plans each, so their per-rule means are noisy.

Commands: `uv run python -m runplan.eval.screen --models <model> --conditions hidden shown --n 60`, then `uv run python -m runplan.eval.report [directory]`.

## Next

1. Review the rule card numbers, especially the items under "Open questions".
2. Fix the held-out set of runners.
3. Measure the baseline on the real Qwen3 1.7B weights, with thinking off.
4. `runplan/env/reference.py`: reference planner, then add feasibility rejection to the sampler.
5. Training loop in `runplan/train`, dry-run locally on a tiny model.
6. Modal job with timeout, spend cap, checkpoints and resume, then the 10-minute timed pilot.
7. Add Higdon Marathon 3, HM3 and the Hansons plans as fixtures.

## Open questions

- Peak floor is keyed on days available, so a runner who states 6 days is held to 6-day volume even if the plan uses 5. The alternative is to key it on the plan's own run days, which would let every plan choose the 3-day floor.
- Fixtures follow the conventions in `tests/fixtures/README.md` for what the plan format lacks. Whether to add tune-up races to the format instead is open.
- Scoring choices that are defaults, not decisions: equal weight per rule, one 25% slide for every rule, the mean over weeks, and no partial credit for gates.
- The 3-day and 6-day long-run share caps rest on peak weeks only. The Marathon 3, FIRST and Hansons tables have not been encoded.
- The taper ceiling (75% of peak the week before a marathon) is looser than Bosquet and Higdon. It stays until the Hansons tables are checked.
- With workouts deferred, no rule uses experience. It stays in the profile and the prompt for v2.
- Held-out profiles are not defined. The sampler can produce 2,036 distinct profiles, so a random split would put near-identical runners on both sides.
- The sampler's range widths and caps by days are judgment calls.
- Daniels figures were checked against the 4th edition text but not yet against a copy in hand. The BJSM paper has still not been opened, and Pfitzinger's books have not been read.
- The sampler does not yet reject infeasible profiles (needs the reference planner).
- The system prompt's two example lines are fixed (an 11-mile first week and a half-marathon race week). Models copy their numbers. Only one prompt wording exists. Paraphrased templates with one held out would test whether gains depend on the wording.

## Not started

Baselines, training, Modal app, analysis.
