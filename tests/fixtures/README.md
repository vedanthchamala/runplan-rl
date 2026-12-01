# Published plans

Each file is a published plan written in the project's plan format. The profile each one is scored against is in `tests/test_fixtures.py`.

The plan format cannot express everything in the originals, so these conventions apply:

- Cross-training days are written as rest.
- Marathon-pace runs are written as easy runs.
- A tune-up race is written as a long run if it is the longest run of its week, otherwise as an easy run. That leaves the 5K weeks of the half plans, and the 10K week of Half Intermediate 1, without a long run.
- Optional entries ("rest or easy run") are written as rest. Half Novice 1 has an optional Wednesday run, so it appears twice: `3day` without it and `4day` with it.

| File | Source |
|---|---|
| `higdon_marathon_novice_1.txt` | https://www.halhigdon.com/training-programs/marathon-training/novice-1-marathon/ |
| `higdon_marathon_intermediate_1.txt` | https://www.halhigdon.com/training-programs/marathon-training/intermediate-1-marathon/ |
| `higdon_half_novice_1_3day.txt`, `higdon_half_novice_1_4day.txt` | https://www.halhigdon.com/training-programs/half-marathon-training/novice-1-half-marathon/ |
| `higdon_half_intermediate_1.txt` | https://www.halhigdon.com/training-programs/half-marathon-training/intermediate-1-half-marathon/ |
