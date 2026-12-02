# Status

## Start here

As of 2 December 2026.

The environment is built and tested, the model is chosen (Qwen3 1.7B), the held-out runners are fixed, and the baseline is measured: mean reward 0.549 on the 200 held-out runners, 86.5% valid plans. Nothing is trained and `runplan/train` is empty.

Next step: the training loop in `runplan/train`. It has to sample several plans per training runner (`sample_train_profile`), score each with `check`, and update a LoRA adapter toward the higher-scoring plans. Pick the RL library by checking what currently supports this, then dry-run it locally on Qwen3 0.6B (already in the Hugging Face cache) before any Modal job. Modal is not installed and needs `modal setup` under the owner's account.

Not committed yet: the held-out split, the baseline code, the `ml` dependency group, the system prompt change and the docs that go with them. `git status` shows 11 files. Commit and push only when asked.

Things to know before changing anything:

- Changing the system prompt or the sampling settings invalidates the baseline. Re-run it, about 25 minutes on the Mac.
- Compare prompt or reward variants on training runners, never on the held-out set.
- `uv run pytest` needs only the default groups. Anything that loads a model needs `uv run --group ml`. Transformers is version 5: pass `dtype=` to `from_pretrained` and `enable_thinking=False` to `apply_chat_template`.
- Run outputs are in `runs/` (git-ignored): `runs/screen` and `runs/experiments/race_example` for the Ollama screening, `runs/baseline` for the official baseline, `runs/baseline_v1_prompt` for the one before the prompt change, `runs/experiments/run_days` for the run-days check.
- README.md is the public write-up. Add a few plain sentences under a date header when something is decided or measured.

## Current phase

Phase 0 (rule card) at draft v1, waiting for review. Phase 1 (environment) done apart from the reference planner. Phase 2 (baselines): untrained baseline measured; the supervised, rules-in-prompt and larger-model baselines are not. Model: Qwen3 1.7B.

## Done

- Project scaffold: uv, pytest, ruff.
- `rules.yaml` draft v1: 4 gates, 12 rules (10 rewarded, 2 held out), each with sources, tier and status. Five tempo and interval rules are kept under `deferred`.
- `runplan/env/profile.py`: profile dataclass and seeded sampler. Every experience level draws 3 to 6 days; mileage ranges are by race and experience, capped by the days.
- `runplan/env/parse.py`: plan format (rest, easy, long, race), parser and formatter.
- `runplan/env/rules.py`: builds one runner's gate and rule parameters from a profile and `rules.yaml`.
- `runplan/env/check.py`: gates, then a score per rule on a linear slide, then the mean of the rewarded rules.
- `runplan/env/render.py`: a fixed system prompt (output format and what the gates require) and a one-wording user message built from the profile. No rule numbers.
- `runplan/eval/`: local screening harness. `screen.py` runs models through Ollama on a fixed set of runners and saves every output; `report.py` summarizes and can re-score saved outputs; `rules_text.py` writes a runner's rules in words for the rules-shown condition.
- `runplan/env/split.py`: held-out runners (half marathon with 10 weeks to race, marathon with 15) and the fixed test set.
- `runplan/eval/hf.py` and `baseline.py`: score a model's real weights on the test set with Transformers. Needs `uv sync --group ml`.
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

## Baseline on the real weights, 2 December 2026

`uv run --group ml python -m runplan.eval.baseline --model Qwen/Qwen3-1.7B --n 200 --batch-size 16 --max-tokens 1000`, then `uv run python -m runplan.eval.report runs/baseline`. Qwen3 1.7B from Hugging Face, float16 on Apple MPS, thinking off, temperature 0.7, top-p 0.8, top-k 20, one plan per runner, the 200 held-out runners from seed 0, with the system prompt now in `render.py`.

| Measure | Value |
|---|---|
| Mean reward, all plans | 0.549 (95% bootstrap interval 0.516 to 0.581) |
| Valid plans | 173 of 200 (86.5%) |
| Mean reward, valid plans | 0.63 |
| Gate failures | race_day 17, parses 7, run_days 3, week_count 0 |

Mean score per rule on valid plans: start near current 0.23, weekly increase cap 1.00, build streak cap 0.83, peak weekly floor 0.25, longest run range 0.30, long-run step cap 1.00, taper 0.63, one long run 1.00, long-run share cap 1.00, total matches sum 0.10. Held out: minimum run length 1.00, light day before the race 0.80.

- Half marathon runners: 109 of 110 valid, mean reward 0.68. Marathon runners: 64 of 90 valid, mean reward 0.39.
- By days available: 3 days 0.50, 4 days 0.56, 5 days 0.53, 6 days 0.58.
- The model writes 3 run days for most runners whatever they have available (56 of 62 six-day runners got a 3-day plan).

### The prompt before this one

The first baseline used a system prompt that said only "Never schedule more run days in a week than the runner can run." It scored 0.417 with 127 of 200 valid, and every parsed plan had 4 run days, so all 38 three-day runners scored 0. On 8 training runners with 3 days, 8 plans each: 0 of 64 plans fit within 3 days at temperature 0.7 or 1.0, and 0 of 64 when the request itself said "no more than 3 runs a week". Rewording the system prompt gave 63 of 64. Prompt variants were compared on training runners, not on the held-out set. Saved under `runs/baseline_v1_prompt` and `runs/experiments/run_days`.

## Next

1. Review the rule card numbers, especially the items under "Open questions".
2. `runplan/env/reference.py`: reference planner, then add feasibility rejection to the sampler.
3. Training loop in `runplan/train`, dry-run locally on a tiny model.
4. Modal job with timeout, spend cap, checkpoints and resume, then the 10-minute timed pilot.
5. Add Higdon Marathon 3, HM3 and the Hansons plans as fixtures.

## Open questions

- Peak floor is keyed on days available, so a runner who states 6 days is held to 6-day volume even if the plan uses 5. The alternative is to key it on the plan's own run days, which would let every plan choose the 3-day floor.
- Fixtures follow the conventions in `tests/fixtures/README.md` for what the plan format lacks. Whether to add tune-up races to the format instead is open.
- Scoring choices that are defaults, not decisions: equal weight per rule, one 25% slide for every rule, the mean over weeks, and no partial credit for gates.
- The 3-day and 6-day long-run share caps rest on peak weeks only. The Marathon 3, FIRST and Hansons tables have not been encoded.
- The taper ceiling (75% of peak the week before a marathon) is looser than Bosquet and Higdon. It stays until the Hansons tables are checked.
- With workouts deferred, no rule uses experience. It stays in the profile and the prompt for v2.
- The held-out runners test interpolation in weeks to race only. Nothing is held out by race, days or mileage.
- The sampler's range widths and caps by days are judgment calls.
- Daniels figures were checked against the 4th edition text but not yet against a copy in hand. The BJSM paper has still not been opened, and Pfitzinger's books have not been read.
- The sampler does not yet reject infeasible profiles (needs the reference planner).
- The model does not read days available. It writes 3 run days for most runners. The peak floor rises with days available, which is the only pressure on it to use more.
- The system prompt's two example lines are fixed (an 11-mile first week and a half-marathon race week). Models copy their numbers. Only one prompt wording exists. Paraphrased templates with one held out would test whether gains depend on the wording.

## Not started

Baselines, training, Modal app, analysis.
