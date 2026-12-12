| parser | intent acc clean | intent acc perturbed (mean) | slot F1 clean | slot F1 perturbed (mean) | worst set F1 | exact clean | OOS rejection | invalid | mean ms | median ms | to LLM (in-scope) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| strict_regex | 100.0 | 87.5 | 83.0 | 68.0 | 56.0 | 56.7 | 100 | 0.0 | 0.1 | 0.11 |  |
| fuzzy_regex | 100.0 | 89.2 | 79.3 | 68.9 | 63.2 | 46.7 | 60 | 0.0 | 0.9 | 0.58 |  |
| qwen0.5b_5shot_free | 80.0 | 65.8 | 38.8 | 34.6 | 30.2 | 10.0 | 50 | 8.9 | 2,285.9 | 1,816.66 |  |
| qwen0.5b_5shot_constrained | 80.0 | 67.5 | 38.8 | 34.9 | 29.7 | 10.0 | 50 | 7.8 | 3,733.0 | 2,868.68 |  |
| qwen3b_5shot_free | 100.0 | 100.0 | 56.5 | 52.7 | 49.0 | 20.0 | 40 | 0.0 | 6,979.9 | 6,920.06 |  |
| qwen3b_5shot_constrained | 100.0 | 100.0 | 56.5 | 52.7 | 49.0 | 20.0 | 40 | 0.0 | 7,971.4 | 7,797.25 |  |
| qwen7b_5shot_constrained | 100.0 | 100.0 | 61.2 | 58.5 | 52.2 | 26.7 | 70 | 0.0 | 16,497.2 | 16,418.96 |  |
| cascade → qwen3b_5shot_constrained | 100.0 | 100.0 | 84.6 | 70.2 | 57.3 | 56.7 | 40 | 0.0 | 1,405.6 | 0.12 | 19% |
| cascade → qwen7b_5shot_constrained | 100.0 | 100.0 | 85.7 | 73.1 | 60.2 | 60.0 | 70 | 0.0 | 3,135.4 | 0.12 | 19% |
