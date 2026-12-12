## Full test sets (regex parsers)

| parser | set | intent acc | slot P | slot R | slot F1 | exact | median ms | p95 ms |
|---|---|---|---|---|---|---|---|---|
| strict_regex | clean | 95.3 | 84.7 | 77.1 | 80.7 | 56.9 | 0.116 | 0.317 |
| strict_regex | typos | 88.1 | 78.0 | 61.4 | 68.7 | 37.2 | 0.110 | 0.249 |
| strict_regex | casepunct | 95.3 | 83.8 | 69.1 | 75.8 | 46.6 | 0.117 | 0.299 |
| strict_regex | synonyms | 77.8 | 76.9 | 62.0 | 68.7 | 30.6 | 0.107 | 0.239 |
| strict_regex | shorthand | 80.6 | 72.3 | 51.5 | 60.1 | 23.1 | 0.105 | 0.209 |
| strict_regex | oos | 91.0 | 0.0 | 0.0 | 0.0 | 91.0 | 0.021 | 0.107 |
| fuzzy_regex | clean | 95.6 | 80.5 | 76.7 | 78.6 | 50.9 | 0.525 | 1.821 |
| fuzzy_regex | typos | 92.2 | 77.2 | 67.1 | 71.8 | 39.4 | 0.462 | 1.638 |
| fuzzy_regex | casepunct | 95.6 | 79.6 | 68.8 | 73.8 | 41.6 | 0.690 | 3.127 |
| fuzzy_regex | synonyms | 81.2 | 72.6 | 63.4 | 67.7 | 29.4 | 0.488 | 4.319 |
| fuzzy_regex | shorthand | 83.1 | 76.1 | 59.5 | 66.8 | 35.3 | 0.542 | 3.374 |
| fuzzy_regex | oos | 60.0 | 0.0 | 0.0 | 0.0 | 60.0 | 0.270 | 2.126 |

## llm_qwen0.5b_5shot_constrained (subsample, n per set shown) vs regex on the same utterances

| parser | set | n | intent acc | slot F1 | exact | invalid | median ms | p95 ms | tokens/q | to LLM |
|---|---|---|---|---|---|---|---|---|---|---|
| strict_regex | clean | 45 | 95.6 | 78.9 | 48.9 | 0.0 | 0.13 | 0.36 | 0 |  |
| strict_regex | typos | 45 | 86.7 | 64.3 | 26.7 | 0.0 | 0.11 | 0.27 | 0 |  |
| strict_regex | casepunct | 45 | 95.6 | 70.3 | 31.1 | 0.0 | 0.12 | 0.33 | 0 |  |
| strict_regex | synonyms | 45 | 73.3 | 68.4 | 28.9 | 0.0 | 0.11 | 0.23 | 0 |  |
| strict_regex | shorthand | 45 | 75.6 | 56.0 | 17.8 | 0.0 | 0.10 | 0.26 | 0 |  |
| strict_regex | oos | 15 | 100.0 | 0.0 | 100.0 | 0.0 | 0.02 | 0.04 | 0 |  |
| fuzzy_regex | clean | 45 | 95.6 | 76.1 | 40.0 | 0.0 | 0.58 | 2.59 | 0 |  |
| fuzzy_regex | typos | 45 | 93.3 | 70.4 | 31.1 | 0.0 | 0.52 | 2.26 | 0 |  |
| fuzzy_regex | casepunct | 45 | 95.6 | 67.5 | 24.4 | 0.0 | 0.70 | 3.69 | 0 |  |
| fuzzy_regex | synonyms | 45 | 75.6 | 66.7 | 26.7 | 0.0 | 0.48 | 5.45 | 0 |  |
| fuzzy_regex | shorthand | 45 | 77.8 | 62.3 | 26.7 | 0.0 | 0.55 | 4.37 | 0 |  |
| fuzzy_regex | oos | 15 | 66.7 | 0.0 | 66.7 | 0.0 | 0.25 | 3.90 | 0 |  |
| llm_qwen0.5b_5shot_constrained | clean | 45 | 77.8 | 36.4 | 8.9 | 6.7 | 2816.39 | 9727.55 | 626 |  |
| llm_qwen0.5b_5shot_constrained | typos | 45 | 75.6 | 31.9 | 6.7 | 6.7 | 2864.52 | 10837.15 | 630 |  |
| llm_qwen0.5b_5shot_constrained | casepunct | 45 | 71.1 | 34.9 | 6.7 | 17.8 | 2957.71 | 10623.60 | 641 |  |
| llm_qwen0.5b_5shot_constrained | synonyms | 45 | 57.8 | 29.6 | 8.9 | 2.2 | 2719.44 | 5650.07 | 620 |  |
| llm_qwen0.5b_5shot_constrained | shorthand | 45 | 66.7 | 38.2 | 11.1 | 6.7 | 2662.91 | 9623.99 | 625 |  |
| llm_qwen0.5b_5shot_constrained | oos | 15 | 60.0 | 0.0 | 60.0 | 0.0 | 838.24 | 4872.28 | 598 |  |
| cascade[llm_qwen0.5b_5shot_constrained] | clean | 45 | 97.8 | 78.2 | 48.9 | 0.0 | 0.12 | 2657.04 | 56 | 8.9 |
| cascade[llm_qwen0.5b_5shot_constrained] | typos | 45 | 93.3 | 59.7 | 26.7 | 0.0 | 0.12 | 4551.55 | 127 | 20.0 |
| cascade[llm_qwen0.5b_5shot_constrained] | casepunct | 45 | 95.6 | 68.9 | 31.1 | 0.0 | 0.12 | 3303.39 | 97 | 15.6 |
| cascade[llm_qwen0.5b_5shot_constrained] | synonyms | 45 | 82.2 | 65.1 | 28.9 | 2.2 | 0.13 | 3415.89 | 178 | 28.9 |
| cascade[llm_qwen0.5b_5shot_constrained] | shorthand | 45 | 80.0 | 51.3 | 17.8 | 2.2 | 0.15 | 4494.44 | 208 | 33.3 |
| cascade[llm_qwen0.5b_5shot_constrained] | oos | 15 | 60.0 | 0.0 | 60.0 | 0.0 | 838.27 | 4872.30 | 598 | 100.0 |

## llm_qwen0.5b_5shot_free (subsample, n per set shown) vs regex on the same utterances

| parser | set | n | intent acc | slot F1 | exact | invalid | median ms | p95 ms | tokens/q | to LLM |
|---|---|---|---|---|---|---|---|---|---|---|
| strict_regex | clean | 45 | 95.6 | 78.9 | 48.9 | 0.0 | 0.13 | 0.36 | 0 |  |
| strict_regex | typos | 45 | 86.7 | 64.3 | 26.7 | 0.0 | 0.11 | 0.27 | 0 |  |
| strict_regex | casepunct | 45 | 95.6 | 70.3 | 31.1 | 0.0 | 0.12 | 0.33 | 0 |  |
| strict_regex | synonyms | 45 | 73.3 | 68.4 | 28.9 | 0.0 | 0.11 | 0.23 | 0 |  |
| strict_regex | shorthand | 45 | 75.6 | 56.0 | 17.8 | 0.0 | 0.10 | 0.26 | 0 |  |
| strict_regex | oos | 15 | 100.0 | 0.0 | 100.0 | 0.0 | 0.02 | 0.04 | 0 |  |
| fuzzy_regex | clean | 45 | 95.6 | 76.1 | 40.0 | 0.0 | 0.58 | 2.59 | 0 |  |
| fuzzy_regex | typos | 45 | 93.3 | 70.4 | 31.1 | 0.0 | 0.52 | 2.26 | 0 |  |
| fuzzy_regex | casepunct | 45 | 95.6 | 67.5 | 24.4 | 0.0 | 0.70 | 3.69 | 0 |  |
| fuzzy_regex | synonyms | 45 | 75.6 | 66.7 | 26.7 | 0.0 | 0.48 | 5.45 | 0 |  |
| fuzzy_regex | shorthand | 45 | 77.8 | 62.3 | 26.7 | 0.0 | 0.55 | 4.37 | 0 |  |
| fuzzy_regex | oos | 15 | 66.7 | 0.0 | 66.7 | 0.0 | 0.25 | 3.90 | 0 |  |
| llm_qwen0.5b_5shot_free | clean | 45 | 77.8 | 37.1 | 8.9 | 8.9 | 1927.09 | 5670.26 | 626 |  |
| llm_qwen0.5b_5shot_free | typos | 45 | 75.6 | 31.9 | 6.7 | 6.7 | 1765.73 | 6176.26 | 630 |  |
| llm_qwen0.5b_5shot_free | casepunct | 45 | 68.9 | 33.3 | 6.7 | 20.0 | 1831.21 | 6417.97 | 642 |  |
| llm_qwen0.5b_5shot_free | synonyms | 45 | 55.6 | 29.9 | 8.9 | 4.4 | 1783.52 | 3452.35 | 619 |  |
| llm_qwen0.5b_5shot_free | shorthand | 45 | 66.7 | 38.7 | 11.1 | 6.7 | 1688.58 | 3228.03 | 623 |  |
| llm_qwen0.5b_5shot_free | oos | 15 | 60.0 | 0.0 | 60.0 | 0.0 | 543.19 | 2827.92 | 597 |  |
| cascade[llm_qwen0.5b_5shot_free] | clean | 45 | 97.8 | 78.2 | 48.9 | 0.0 | 0.12 | 1855.14 | 56 | 8.9 |
| cascade[llm_qwen0.5b_5shot_free] | typos | 45 | 93.3 | 59.7 | 26.7 | 0.0 | 0.12 | 2781.96 | 127 | 20.0 |
| cascade[llm_qwen0.5b_5shot_free] | casepunct | 45 | 93.3 | 67.9 | 31.1 | 2.2 | 0.12 | 2023.76 | 97 | 15.6 |
| cascade[llm_qwen0.5b_5shot_free] | synonyms | 45 | 82.2 | 65.1 | 28.9 | 2.2 | 0.13 | 2050.07 | 178 | 28.9 |
| cascade[llm_qwen0.5b_5shot_free] | shorthand | 45 | 80.0 | 51.5 | 17.8 | 2.2 | 0.15 | 2785.95 | 208 | 33.3 |
| cascade[llm_qwen0.5b_5shot_free] | oos | 15 | 60.0 | 0.0 | 60.0 | 0.0 | 543.21 | 2827.94 | 597 | 100.0 |

## llm_qwen3b_5shot_constrained (subsample, n per set shown) vs regex on the same utterances

| parser | set | n | intent acc | slot F1 | exact | invalid | median ms | p95 ms | tokens/q | to LLM |
|---|---|---|---|---|---|---|---|---|---|---|
| strict_regex | clean | 45 | 95.6 | 78.9 | 48.9 | 0.0 | 0.13 | 0.36 | 0 |  |
| strict_regex | typos | 45 | 86.7 | 64.3 | 26.7 | 0.0 | 0.11 | 0.27 | 0 |  |
| strict_regex | casepunct | 45 | 95.6 | 70.3 | 31.1 | 0.0 | 0.12 | 0.33 | 0 |  |
| strict_regex | synonyms | 45 | 73.3 | 68.4 | 28.9 | 0.0 | 0.11 | 0.23 | 0 |  |
| strict_regex | shorthand | 45 | 75.6 | 56.0 | 17.8 | 0.0 | 0.10 | 0.26 | 0 |  |
| strict_regex | oos | 15 | 100.0 | 0.0 | 100.0 | 0.0 | 0.02 | 0.04 | 0 |  |
| fuzzy_regex | clean | 45 | 95.6 | 76.1 | 40.0 | 0.0 | 0.58 | 2.59 | 0 |  |
| fuzzy_regex | typos | 45 | 93.3 | 70.4 | 31.1 | 0.0 | 0.52 | 2.26 | 0 |  |
| fuzzy_regex | casepunct | 45 | 95.6 | 67.5 | 24.4 | 0.0 | 0.70 | 3.69 | 0 |  |
| fuzzy_regex | synonyms | 45 | 75.6 | 66.7 | 26.7 | 0.0 | 0.48 | 5.45 | 0 |  |
| fuzzy_regex | shorthand | 45 | 77.8 | 62.3 | 26.7 | 0.0 | 0.55 | 4.37 | 0 |  |
| fuzzy_regex | oos | 15 | 66.7 | 0.0 | 66.7 | 0.0 | 0.25 | 3.90 | 0 |  |
| llm_qwen3b_5shot_constrained | clean | 45 | 100.0 | 53.9 | 13.3 | 0.0 | 7587.08 | 10805.79 | 610 |  |
| llm_qwen3b_5shot_constrained | typos | 45 | 100.0 | 52.7 | 13.3 | 0.0 | 7695.12 | 10812.83 | 614 |  |
| llm_qwen3b_5shot_constrained | casepunct | 45 | 100.0 | 53.4 | 15.6 | 0.0 | 8122.06 | 11558.07 | 615 |  |
| llm_qwen3b_5shot_constrained | synonyms | 45 | 100.0 | 45.7 | 15.6 | 0.0 | 7525.02 | 10473.60 | 611 |  |
| llm_qwen3b_5shot_constrained | shorthand | 45 | 100.0 | 50.7 | 17.8 | 0.0 | 7356.38 | 11657.84 | 613 |  |
| llm_qwen3b_5shot_constrained | oos | 15 | 46.7 | 0.0 | 46.7 | 0.0 | 2590.63 | 7470.16 | 590 |  |
| cascade[llm_qwen3b_5shot_constrained] | clean | 45 | 100.0 | 80.0 | 48.9 | 0.0 | 0.12 | 6864.78 | 54 | 8.9 |
| cascade[llm_qwen3b_5shot_constrained] | typos | 45 | 100.0 | 69.3 | 28.9 | 0.0 | 0.12 | 9869.85 | 124 | 20.0 |
| cascade[llm_qwen3b_5shot_constrained] | casepunct | 45 | 100.0 | 73.6 | 33.3 | 0.0 | 0.12 | 8005.13 | 95 | 15.6 |
| cascade[llm_qwen3b_5shot_constrained] | synonyms | 45 | 100.0 | 66.9 | 31.1 | 0.0 | 0.13 | 8630.32 | 175 | 28.9 |
| cascade[llm_qwen3b_5shot_constrained] | shorthand | 45 | 100.0 | 59.3 | 24.4 | 0.0 | 0.15 | 9465.33 | 204 | 33.3 |
| cascade[llm_qwen3b_5shot_constrained] | oos | 15 | 46.7 | 0.0 | 46.7 | 0.0 | 2590.65 | 7470.19 | 590 | 100.0 |

## llm_qwen3b_5shot_free (subsample, n per set shown) vs regex on the same utterances

| parser | set | n | intent acc | slot F1 | exact | invalid | median ms | p95 ms | tokens/q | to LLM |
|---|---|---|---|---|---|---|---|---|---|---|
| strict_regex | clean | 45 | 95.6 | 78.9 | 48.9 | 0.0 | 0.13 | 0.36 | 0 |  |
| strict_regex | typos | 45 | 86.7 | 64.3 | 26.7 | 0.0 | 0.11 | 0.27 | 0 |  |
| strict_regex | casepunct | 45 | 95.6 | 70.3 | 31.1 | 0.0 | 0.12 | 0.33 | 0 |  |
| strict_regex | synonyms | 45 | 73.3 | 68.4 | 28.9 | 0.0 | 0.11 | 0.23 | 0 |  |
| strict_regex | shorthand | 45 | 75.6 | 56.0 | 17.8 | 0.0 | 0.10 | 0.26 | 0 |  |
| strict_regex | oos | 15 | 100.0 | 0.0 | 100.0 | 0.0 | 0.02 | 0.04 | 0 |  |
| fuzzy_regex | clean | 45 | 95.6 | 76.1 | 40.0 | 0.0 | 0.58 | 2.59 | 0 |  |
| fuzzy_regex | typos | 45 | 93.3 | 70.4 | 31.1 | 0.0 | 0.52 | 2.26 | 0 |  |
| fuzzy_regex | casepunct | 45 | 95.6 | 67.5 | 24.4 | 0.0 | 0.70 | 3.69 | 0 |  |
| fuzzy_regex | synonyms | 45 | 75.6 | 66.7 | 26.7 | 0.0 | 0.48 | 5.45 | 0 |  |
| fuzzy_regex | shorthand | 45 | 77.8 | 62.3 | 26.7 | 0.0 | 0.55 | 4.37 | 0 |  |
| fuzzy_regex | oos | 15 | 66.7 | 0.0 | 66.7 | 0.0 | 0.25 | 3.90 | 0 |  |
| llm_qwen3b_5shot_free | clean | 45 | 100.0 | 53.9 | 13.3 | 0.0 | 6732.07 | 9482.85 | 610 |  |
| llm_qwen3b_5shot_free | typos | 45 | 97.8 | 53.3 | 13.3 | 2.2 | 6935.28 | 9502.78 | 614 |  |
| llm_qwen3b_5shot_free | casepunct | 45 | 100.0 | 53.4 | 15.6 | 0.0 | 7034.17 | 10123.38 | 615 |  |
| llm_qwen3b_5shot_free | synonyms | 45 | 97.8 | 46.2 | 15.6 | 2.2 | 6331.17 | 9300.50 | 611 |  |
| llm_qwen3b_5shot_free | shorthand | 45 | 100.0 | 50.7 | 17.8 | 0.0 | 6572.13 | 9906.49 | 613 |  |
| llm_qwen3b_5shot_free | oos | 15 | 46.7 | 0.0 | 46.7 | 0.0 | 2377.68 | 6608.19 | 590 |  |
| cascade[llm_qwen3b_5shot_free] | clean | 45 | 100.0 | 80.0 | 48.9 | 0.0 | 0.12 | 6295.11 | 54 | 8.9 |
| cascade[llm_qwen3b_5shot_free] | typos | 45 | 97.8 | 70.1 | 28.9 | 2.2 | 0.12 | 8905.50 | 124 | 20.0 |
| cascade[llm_qwen3b_5shot_free] | casepunct | 45 | 100.0 | 73.6 | 33.3 | 0.0 | 0.12 | 7073.85 | 95 | 15.6 |
| cascade[llm_qwen3b_5shot_free] | synonyms | 45 | 97.8 | 67.7 | 31.1 | 2.2 | 0.13 | 7759.96 | 176 | 28.9 |
| cascade[llm_qwen3b_5shot_free] | shorthand | 45 | 100.0 | 59.3 | 24.4 | 0.0 | 0.15 | 8157.49 | 204 | 33.3 |
| cascade[llm_qwen3b_5shot_free] | oos | 15 | 46.7 | 0.0 | 46.7 | 0.0 | 2377.70 | 6608.21 | 590 | 100.0 |

## llm_qwen7b_5shot_constrained (subsample, n per set shown) vs regex on the same utterances

| parser | set | n | intent acc | slot F1 | exact | invalid | median ms | p95 ms | tokens/q | to LLM |
|---|---|---|---|---|---|---|---|---|---|---|
| strict_regex | clean | 30 | 100.0 | 83.0 | 56.7 | 0.0 | 0.13 | 0.36 | 0 |  |
| strict_regex | typos | 30 | 96.7 | 71.6 | 30.0 | 0.0 | 0.12 | 0.25 | 0 |  |
| strict_regex | casepunct | 30 | 100.0 | 73.6 | 36.7 | 0.0 | 0.12 | 0.35 | 0 |  |
| strict_regex | synonyms | 30 | 76.7 | 70.8 | 33.3 | 0.0 | 0.11 | 0.23 | 0 |  |
| strict_regex | shorthand | 30 | 76.7 | 56.0 | 20.0 | 0.0 | 0.11 | 0.24 | 0 |  |
| strict_regex | oos | 10 | 100.0 | 0.0 | 100.0 | 0.0 | 0.02 | 0.04 | 0 |  |
| fuzzy_regex | clean | 30 | 100.0 | 79.3 | 46.7 | 0.0 | 0.62 | 2.47 | 0 |  |
| fuzzy_regex | typos | 30 | 96.7 | 73.8 | 36.7 | 0.0 | 0.51 | 1.67 | 0 |  |
| fuzzy_regex | casepunct | 30 | 100.0 | 69.9 | 30.0 | 0.0 | 0.77 | 3.27 | 0 |  |
| fuzzy_regex | synonyms | 30 | 80.0 | 68.7 | 30.0 | 0.0 | 0.63 | 5.71 | 0 |  |
| fuzzy_regex | shorthand | 30 | 80.0 | 63.2 | 33.3 | 0.0 | 0.59 | 4.01 | 0 |  |
| fuzzy_regex | oos | 10 | 60.0 | 0.0 | 60.0 | 0.0 | 0.27 | 5.17 | 0 |  |
| llm_qwen7b_5shot_constrained | clean | 30 | 100.0 | 61.2 | 26.7 | 0.0 | 16813.14 | 21525.91 | 612 |  |
| llm_qwen7b_5shot_constrained | typos | 30 | 100.0 | 58.1 | 16.7 | 0.0 | 17557.18 | 21488.79 | 613 |  |
| llm_qwen7b_5shot_constrained | casepunct | 30 | 100.0 | 60.7 | 30.0 | 0.0 | 16264.03 | 23782.41 | 616 |  |
| llm_qwen7b_5shot_constrained | synonyms | 30 | 100.0 | 63.0 | 26.7 | 0.0 | 16703.69 | 22553.89 | 612 |  |
| llm_qwen7b_5shot_constrained | shorthand | 30 | 100.0 | 52.2 | 16.7 | 0.0 | 15850.85 | 20353.27 | 613 |  |
| llm_qwen7b_5shot_constrained | oos | 10 | 70.0 | 0.0 | 70.0 | 0.0 | 5234.29 | 16447.80 | 589 |  |
| cascade[llm_qwen7b_5shot_constrained] | clean | 30 | 100.0 | 85.7 | 60.0 | 0.0 | 0.11 | 8942.21 | 41 | 6.7 |
| cascade[llm_qwen7b_5shot_constrained] | typos | 30 | 100.0 | 75.3 | 33.3 | 0.0 | 0.12 | 18040.87 | 82 | 13.3 |
| cascade[llm_qwen7b_5shot_constrained] | casepunct | 30 | 100.0 | 78.6 | 43.3 | 0.0 | 0.11 | 17080.06 | 82 | 13.3 |
| cascade[llm_qwen7b_5shot_constrained] | synonyms | 30 | 100.0 | 78.5 | 43.3 | 0.0 | 0.13 | 19550.96 | 163 | 26.7 |
| cascade[llm_qwen7b_5shot_constrained] | shorthand | 30 | 100.0 | 60.2 | 26.7 | 0.0 | 0.16 | 18266.40 | 224 | 36.7 |
| cascade[llm_qwen7b_5shot_constrained] | oos | 10 | 70.0 | 0.0 | 70.0 | 0.0 | 5234.31 | 16447.82 | 589 | 100.0 |

## Robustness and post-hoc value-only F1 (best-LLM subsample)

Value-only F1 counts a predicted slot as correct when its normalised value matches a gold value, whatever slot name it carries (post-hoc analysis, not a proposal metric).

| parser | F1 clean | F1 typos | F1 casepunct | F1 synonyms | F1 shorthand | max drop | value-F1 clean | value-F1 typos | value-F1 casepunct | value-F1 synonyms | value-F1 shorthand |
|---|---|---|---|---|---|---|---|---|---|---|---|
| strict_regex (n=30) | 83.0 | 71.6 | 73.6 | 70.8 | 56.0 | 27.0 | 85.4 | 74.1 | 76.1 | 72.0 | 58.7 |
| fuzzy_regex (n=30) | 79.3 | 73.8 | 69.9 | 68.7 | 63.2 | 16.1 | 81.6 | 76.2 | 72.3 | 69.9 | 65.8 |
| llm_qwen0.5b_5shot_constrained (n=45) | 36.4 | 31.9 | 34.9 | 29.6 | 38.2 | 6.9 | 59.8 | 50.8 | 52.0 | 52.9 | 55.8 |
| llm_qwen0.5b_5shot_free (n=45) | 37.1 | 31.9 | 33.3 | 29.9 | 38.7 | 7.2 | 60.1 | 50.8 | 50.7 | 52.8 | 57.0 |
| llm_qwen3b_5shot_constrained (n=45) | 53.9 | 52.7 | 53.4 | 45.7 | 50.7 | 8.2 | 78.7 | 73.6 | 69.8 | 71.2 | 68.1 |
| llm_qwen3b_5shot_free (n=45) | 53.9 | 53.3 | 53.4 | 46.2 | 50.7 | 7.7 | 78.7 | 74.5 | 69.8 | 72.0 | 68.1 |
| llm_qwen7b_5shot_constrained (n=30) | 61.2 | 58.1 | 60.7 | 63.0 | 52.2 | 9.0 | 73.2 | 68.2 | 70.2 | 72.9 | 66.7 |
| cascade[llm_qwen7b_5shot_constrained] (n=30) | 85.7 | 75.3 | 78.6 | 78.5 | 60.2 | 25.5 | 88.0 | 78.8 | 80.9 | 80.7 | 68.2 |

## LLM factor screen (every LLM run; sets it was run on)

| run | set | n | intent acc | slot F1 | exact | invalid | median ms | completion tokens |
|---|---|---|---|---|---|---|---|---|
| llm_qwen0.5b_0shot_constrained | clean | 45 | 68.9 | 16.8 | 0.0 | 17.8 | 4353 | 89 |
| llm_qwen0.5b_0shot_constrained | typos | 45 | 60.0 | 14.1 | 0.0 | 24.4 | 8006 | 96 |
| llm_qwen0.5b_0shot_constrained | oos | 15 | 20.0 | 0.0 | 20.0 | 13.3 | 5997 | 91 |
| llm_qwen0.5b_0shot_free | clean | 45 | 42.2 | 7.2 | 0.0 | 48.9 | 2343 | 89 |
| llm_qwen0.5b_0shot_free | typos | 45 | 42.2 | 5.5 | 0.0 | 46.7 | 3711 | 96 |
| llm_qwen0.5b_0shot_free | oos | 15 | 33.3 | 0.0 | 33.3 | 26.7 | 3289 | 90 |
| llm_qwen0.5b_5shot_constrained | clean | 45 | 77.8 | 36.4 | 8.9 | 6.7 | 2816 | 51 |
| llm_qwen0.5b_5shot_constrained | typos | 45 | 75.6 | 31.9 | 6.7 | 6.7 | 2865 | 55 |
| llm_qwen0.5b_5shot_constrained | casepunct | 45 | 71.1 | 34.9 | 6.7 | 17.8 | 2958 | 65 |
| llm_qwen0.5b_5shot_constrained | synonyms | 45 | 57.8 | 29.6 | 8.9 | 2.2 | 2719 | 45 |
| llm_qwen0.5b_5shot_constrained | shorthand | 45 | 66.7 | 38.2 | 11.1 | 6.7 | 2663 | 51 |
| llm_qwen0.5b_5shot_constrained | oos | 15 | 60.0 | 0.0 | 60.0 | 0.0 | 838 | 28 |
| llm_qwen0.5b_5shot_free | clean | 45 | 77.8 | 37.1 | 8.9 | 8.9 | 1927 | 52 |
| llm_qwen0.5b_5shot_free | typos | 45 | 75.6 | 31.9 | 6.7 | 6.7 | 1766 | 55 |
| llm_qwen0.5b_5shot_free | casepunct | 45 | 68.9 | 33.3 | 6.7 | 20.0 | 1831 | 65 |
| llm_qwen0.5b_5shot_free | synonyms | 45 | 55.6 | 29.9 | 8.9 | 4.4 | 1784 | 45 |
| llm_qwen0.5b_5shot_free | shorthand | 45 | 66.7 | 38.7 | 11.1 | 6.7 | 1689 | 48 |
| llm_qwen0.5b_5shot_free | oos | 15 | 60.0 | 0.0 | 60.0 | 0.0 | 543 | 27 |
| llm_qwen3b_5shot_constrained | clean | 45 | 100.0 | 53.9 | 13.3 | 0.0 | 7587 | 36 |
| llm_qwen3b_5shot_constrained | typos | 45 | 100.0 | 52.7 | 13.3 | 0.0 | 7695 | 38 |
| llm_qwen3b_5shot_constrained | casepunct | 45 | 100.0 | 53.4 | 15.6 | 0.0 | 8122 | 39 |
| llm_qwen3b_5shot_constrained | synonyms | 45 | 100.0 | 45.7 | 15.6 | 0.0 | 7525 | 37 |
| llm_qwen3b_5shot_constrained | shorthand | 45 | 100.0 | 50.7 | 17.8 | 0.0 | 7356 | 38 |
| llm_qwen3b_5shot_constrained | oos | 15 | 46.7 | 0.0 | 46.7 | 0.0 | 2591 | 20 |
| llm_qwen3b_5shot_free | clean | 45 | 100.0 | 53.9 | 13.3 | 0.0 | 6732 | 36 |
| llm_qwen3b_5shot_free | typos | 45 | 97.8 | 53.3 | 13.3 | 2.2 | 6935 | 39 |
| llm_qwen3b_5shot_free | casepunct | 45 | 100.0 | 53.4 | 15.6 | 0.0 | 7034 | 39 |
| llm_qwen3b_5shot_free | synonyms | 45 | 97.8 | 46.2 | 15.6 | 2.2 | 6331 | 37 |
| llm_qwen3b_5shot_free | shorthand | 45 | 100.0 | 50.7 | 17.8 | 0.0 | 6572 | 38 |
| llm_qwen3b_5shot_free | oos | 15 | 46.7 | 0.0 | 46.7 | 0.0 | 2378 | 20 |
| llm_qwen7b_5shot_constrained | clean | 30 | 100.0 | 61.2 | 26.7 | 0.0 | 16813 | 38 |
| llm_qwen7b_5shot_constrained | typos | 30 | 100.0 | 58.1 | 16.7 | 0.0 | 17557 | 37 |
| llm_qwen7b_5shot_constrained | casepunct | 30 | 100.0 | 60.7 | 30.0 | 0.0 | 16264 | 40 |
| llm_qwen7b_5shot_constrained | synonyms | 30 | 100.0 | 63.0 | 26.7 | 0.0 | 16704 | 38 |
| llm_qwen7b_5shot_constrained | shorthand | 30 | 100.0 | 52.2 | 16.7 | 0.0 | 15851 | 37 |
| llm_qwen7b_5shot_constrained | oos | 10 | 70.0 | 0.0 | 70.0 | 0.0 | 5234 | 19 |

## Paired statistics (subsample of each LLM run)

McNemar: n01 = A wrong & B right, n10 = A right & B wrong. CI: paired bootstrap 95% CI of slot-F1(B) - slot-F1(A).

| LLM run | set | comparison A -> B | intent n01/n10 (p) | exact n01/n10 (p) | ΔF1 [95% CI] |
|---|---|---|---|---|---|
| llm_qwen0.5b_5shot_constrained | clean | strict_regex -> llm_qwen0.5b_5shot_constrained | 1/9 (0.0215) | 1/19 (4.01e-05) | -42.5 [-54.1, -29.5] |
| llm_qwen0.5b_5shot_constrained | clean | fuzzy_regex -> llm_qwen0.5b_5shot_constrained | 1/9 (0.0215) | 1/15 (0.000519) | -39.7 [-51.0, -27.8] |
| llm_qwen0.5b_5shot_constrained | clean | strict_regex -> fuzzy_regex | 0/0 (1) | 0/4 (0.125) | -2.8 [-7.0, +1.0] |
| llm_qwen0.5b_5shot_constrained | clean | cascade[llm_qwen0.5b_5shot_constrained] -> llm_qwen0.5b_5shot_constrained | 0/9 (0.00391) | 1/19 (4.01e-05) | -41.8 [-52.7, -29.8] |
| llm_qwen0.5b_5shot_constrained | clean | fuzzy_regex -> cascade[llm_qwen0.5b_5shot_constrained] | 1/0 (1) | 4/0 (0.125) | +2.1 [-3.5, +8.1] |
| llm_qwen0.5b_5shot_constrained | typos | strict_regex -> llm_qwen0.5b_5shot_constrained | 3/8 (0.227) | 0/9 (0.00391) | -32.4 [-43.6, -19.9] |
| llm_qwen0.5b_5shot_constrained | typos | fuzzy_regex -> llm_qwen0.5b_5shot_constrained | 2/10 (0.0386) | 0/11 (0.000977) | -38.5 [-49.6, -26.2] |
| llm_qwen0.5b_5shot_constrained | typos | strict_regex -> fuzzy_regex | 3/0 (0.25) | 4/2 (0.688) | +6.1 [-1.2, +13.5] |
| llm_qwen0.5b_5shot_constrained | typos | cascade[llm_qwen0.5b_5shot_constrained] -> llm_qwen0.5b_5shot_constrained | 0/8 (0.00781) | 0/9 (0.00391) | -27.8 [-38.5, -17.3] |
| llm_qwen0.5b_5shot_constrained | typos | fuzzy_regex -> cascade[llm_qwen0.5b_5shot_constrained] | 2/2 (1) | 2/4 (0.688) | -10.7 [-21.1, -0.3] |
| llm_qwen0.5b_5shot_constrained | casepunct | strict_regex -> llm_qwen0.5b_5shot_constrained | 1/12 (0.00342) | 2/13 (0.00739) | -35.4 [-46.8, -22.5] |
| llm_qwen0.5b_5shot_constrained | casepunct | fuzzy_regex -> llm_qwen0.5b_5shot_constrained | 1/12 (0.00342) | 2/10 (0.0386) | -32.6 [-43.7, -20.0] |
| llm_qwen0.5b_5shot_constrained | casepunct | strict_regex -> fuzzy_regex | 0/0 (1) | 0/3 (0.25) | -2.8 [-7.0, +1.2] |
| llm_qwen0.5b_5shot_constrained | casepunct | cascade[llm_qwen0.5b_5shot_constrained] -> llm_qwen0.5b_5shot_constrained | 0/11 (0.000977) | 2/13 (0.00739) | -34.0 [-45.0, -22.9] |
| llm_qwen0.5b_5shot_constrained | casepunct | fuzzy_regex -> cascade[llm_qwen0.5b_5shot_constrained] | 1/1 (1) | 3/0 (0.25) | +1.4 [-4.8, +7.8] |
| llm_qwen0.5b_5shot_constrained | synonyms | strict_regex -> llm_qwen0.5b_5shot_constrained | 5/12 (0.143) | 0/9 (0.00391) | -38.8 [-49.5, -26.1] |
| llm_qwen0.5b_5shot_constrained | synonyms | fuzzy_regex -> llm_qwen0.5b_5shot_constrained | 5/13 (0.0963) | 0/8 (0.00781) | -37.1 [-48.0, -24.5] |
| llm_qwen0.5b_5shot_constrained | synonyms | strict_regex -> fuzzy_regex | 1/0 (1) | 0/1 (1) | -1.7 [-5.5, +1.7] |
| llm_qwen0.5b_5shot_constrained | synonyms | cascade[llm_qwen0.5b_5shot_constrained] -> llm_qwen0.5b_5shot_constrained | 0/11 (0.000977) | 0/9 (0.00391) | -35.6 [-46.6, -23.1] |
| llm_qwen0.5b_5shot_constrained | synonyms | fuzzy_regex -> cascade[llm_qwen0.5b_5shot_constrained] | 5/2 (0.453) | 1/0 (1) | -1.5 [-6.3, +3.9] |
| llm_qwen0.5b_5shot_constrained | shorthand | strict_regex -> llm_qwen0.5b_5shot_constrained | 4/8 (0.388) | 2/5 (0.453) | -17.8 [-28.7, -5.9] |
| llm_qwen0.5b_5shot_constrained | shorthand | fuzzy_regex -> llm_qwen0.5b_5shot_constrained | 4/9 (0.267) | 2/9 (0.0654) | -24.2 [-33.9, -13.9] |
| llm_qwen0.5b_5shot_constrained | shorthand | strict_regex -> fuzzy_regex | 1/0 (1) | 4/0 (0.125) | +6.3 [+2.1, +11.1] |
| llm_qwen0.5b_5shot_constrained | shorthand | cascade[llm_qwen0.5b_5shot_constrained] -> llm_qwen0.5b_5shot_constrained | 0/6 (0.0312) | 2/5 (0.453) | -13.1 [-23.7, -2.6] |
| llm_qwen0.5b_5shot_constrained | shorthand | fuzzy_regex -> cascade[llm_qwen0.5b_5shot_constrained] | 4/3 (1) | 0/4 (0.125) | -11.0 [-17.4, -4.8] |
| llm_qwen0.5b_5shot_constrained | oos | strict_regex -> llm_qwen0.5b_5shot_constrained | 0/6 (0.0312) | 0/6 (0.0312) | – |
| llm_qwen0.5b_5shot_constrained | oos | fuzzy_regex -> llm_qwen0.5b_5shot_constrained | 4/5 (1) | 4/5 (1) | – |
| llm_qwen0.5b_5shot_constrained | oos | strict_regex -> fuzzy_regex | 0/5 (0.0625) | 0/5 (0.0625) | – |
| llm_qwen0.5b_5shot_constrained | oos | cascade[llm_qwen0.5b_5shot_constrained] -> llm_qwen0.5b_5shot_constrained | 0/0 (1) | 0/0 (1) | – |
| llm_qwen0.5b_5shot_constrained | oos | fuzzy_regex -> cascade[llm_qwen0.5b_5shot_constrained] | 4/5 (1) | 4/5 (1) | – |
| llm_qwen0.5b_5shot_free | clean | strict_regex -> llm_qwen0.5b_5shot_free | 1/9 (0.0215) | 1/19 (4.01e-05) | -41.8 [-53.4, -28.6] |
| llm_qwen0.5b_5shot_free | clean | fuzzy_regex -> llm_qwen0.5b_5shot_free | 1/9 (0.0215) | 1/15 (0.000519) | -39.0 [-50.4, -27.0] |
| llm_qwen0.5b_5shot_free | clean | strict_regex -> fuzzy_regex | 0/0 (1) | 0/4 (0.125) | -2.8 [-7.0, +1.0] |
| llm_qwen0.5b_5shot_free | clean | cascade[llm_qwen0.5b_5shot_free] -> llm_qwen0.5b_5shot_free | 0/9 (0.00391) | 1/19 (4.01e-05) | -41.1 [-52.3, -29.3] |
| llm_qwen0.5b_5shot_free | clean | fuzzy_regex -> cascade[llm_qwen0.5b_5shot_free] | 1/0 (1) | 4/0 (0.125) | +2.1 [-3.5, +8.1] |
| llm_qwen0.5b_5shot_free | typos | strict_regex -> llm_qwen0.5b_5shot_free | 3/8 (0.227) | 0/9 (0.00391) | -32.4 [-43.6, -19.9] |
| llm_qwen0.5b_5shot_free | typos | fuzzy_regex -> llm_qwen0.5b_5shot_free | 2/10 (0.0386) | 0/11 (0.000977) | -38.5 [-49.6, -26.2] |
| llm_qwen0.5b_5shot_free | typos | strict_regex -> fuzzy_regex | 3/0 (0.25) | 4/2 (0.688) | +6.1 [-1.2, +13.5] |
| llm_qwen0.5b_5shot_free | typos | cascade[llm_qwen0.5b_5shot_free] -> llm_qwen0.5b_5shot_free | 0/8 (0.00781) | 0/9 (0.00391) | -27.8 [-38.5, -17.3] |
| llm_qwen0.5b_5shot_free | typos | fuzzy_regex -> cascade[llm_qwen0.5b_5shot_free] | 2/2 (1) | 2/4 (0.688) | -10.7 [-21.1, -0.3] |
| llm_qwen0.5b_5shot_free | casepunct | strict_regex -> llm_qwen0.5b_5shot_free | 1/13 (0.00183) | 2/13 (0.00739) | -37.0 [-47.6, -24.8] |
| llm_qwen0.5b_5shot_free | casepunct | fuzzy_regex -> llm_qwen0.5b_5shot_free | 1/13 (0.00183) | 2/10 (0.0386) | -34.2 [-44.6, -22.7] |
| llm_qwen0.5b_5shot_free | casepunct | strict_regex -> fuzzy_regex | 0/0 (1) | 0/3 (0.25) | -2.8 [-7.0, +1.2] |
| llm_qwen0.5b_5shot_free | casepunct | cascade[llm_qwen0.5b_5shot_free] -> llm_qwen0.5b_5shot_free | 0/11 (0.000977) | 2/13 (0.00739) | -34.6 [-45.5, -23.4] |
| llm_qwen0.5b_5shot_free | casepunct | fuzzy_regex -> cascade[llm_qwen0.5b_5shot_free] | 1/2 (1) | 3/0 (0.25) | +0.4 [-5.2, +6.4] |
| llm_qwen0.5b_5shot_free | synonyms | strict_regex -> llm_qwen0.5b_5shot_free | 5/13 (0.0963) | 0/9 (0.00391) | -38.5 [-49.1, -26.0] |
| llm_qwen0.5b_5shot_free | synonyms | fuzzy_regex -> llm_qwen0.5b_5shot_free | 5/14 (0.0636) | 0/8 (0.00781) | -36.8 [-47.6, -24.4] |
| llm_qwen0.5b_5shot_free | synonyms | strict_regex -> fuzzy_regex | 1/0 (1) | 0/1 (1) | -1.7 [-5.5, +1.7] |
| llm_qwen0.5b_5shot_free | synonyms | cascade[llm_qwen0.5b_5shot_free] -> llm_qwen0.5b_5shot_free | 0/12 (0.000488) | 0/9 (0.00391) | -35.3 [-46.3, -23.0] |
| llm_qwen0.5b_5shot_free | synonyms | fuzzy_regex -> cascade[llm_qwen0.5b_5shot_free] | 5/2 (0.453) | 1/0 (1) | -1.5 [-6.3, +3.9] |
| llm_qwen0.5b_5shot_free | shorthand | strict_regex -> llm_qwen0.5b_5shot_free | 4/8 (0.388) | 2/5 (0.453) | -17.3 [-28.0, -5.5] |
| llm_qwen0.5b_5shot_free | shorthand | fuzzy_regex -> llm_qwen0.5b_5shot_free | 4/9 (0.267) | 2/9 (0.0654) | -23.6 [-33.3, -13.3] |
| llm_qwen0.5b_5shot_free | shorthand | strict_regex -> fuzzy_regex | 1/0 (1) | 4/0 (0.125) | +6.3 [+2.1, +11.1] |
| llm_qwen0.5b_5shot_free | shorthand | cascade[llm_qwen0.5b_5shot_free] -> llm_qwen0.5b_5shot_free | 0/6 (0.0312) | 2/5 (0.453) | -12.8 [-23.0, -2.5] |
| llm_qwen0.5b_5shot_free | shorthand | fuzzy_regex -> cascade[llm_qwen0.5b_5shot_free] | 4/3 (1) | 0/4 (0.125) | -10.8 [-17.2, -4.4] |
| llm_qwen0.5b_5shot_free | oos | strict_regex -> llm_qwen0.5b_5shot_free | 0/6 (0.0312) | 0/6 (0.0312) | – |
| llm_qwen0.5b_5shot_free | oos | fuzzy_regex -> llm_qwen0.5b_5shot_free | 4/5 (1) | 4/5 (1) | – |
| llm_qwen0.5b_5shot_free | oos | strict_regex -> fuzzy_regex | 0/5 (0.0625) | 0/5 (0.0625) | – |
| llm_qwen0.5b_5shot_free | oos | cascade[llm_qwen0.5b_5shot_free] -> llm_qwen0.5b_5shot_free | 0/0 (1) | 0/0 (1) | – |
| llm_qwen0.5b_5shot_free | oos | fuzzy_regex -> cascade[llm_qwen0.5b_5shot_free] | 4/5 (1) | 4/5 (1) | – |
| llm_qwen3b_5shot_constrained | clean | strict_regex -> llm_qwen3b_5shot_constrained | 2/0 (0.5) | 2/18 (0.000402) | -25.0 [-35.1, -14.5] |
| llm_qwen3b_5shot_constrained | clean | fuzzy_regex -> llm_qwen3b_5shot_constrained | 2/0 (0.5) | 2/14 (0.00418) | -22.1 [-32.4, -12.1] |
| llm_qwen3b_5shot_constrained | clean | strict_regex -> fuzzy_regex | 0/0 (1) | 0/4 (0.125) | -2.8 [-7.0, +1.0] |
| llm_qwen3b_5shot_constrained | clean | cascade[llm_qwen3b_5shot_constrained] -> llm_qwen3b_5shot_constrained | 0/0 (1) | 2/18 (0.000402) | -26.1 [-35.8, -16.6] |
| llm_qwen3b_5shot_constrained | clean | fuzzy_regex -> cascade[llm_qwen3b_5shot_constrained] | 2/0 (0.5) | 4/0 (0.125) | +3.9 [-0.3, +8.7] |
| llm_qwen3b_5shot_constrained | typos | strict_regex -> llm_qwen3b_5shot_constrained | 6/0 (0.0312) | 2/8 (0.109) | -11.6 [-22.5, -0.7] |
| llm_qwen3b_5shot_constrained | typos | fuzzy_regex -> llm_qwen3b_5shot_constrained | 3/0 (0.25) | 2/10 (0.0386) | -17.7 [-27.4, -7.5] |
| llm_qwen3b_5shot_constrained | typos | strict_regex -> fuzzy_regex | 3/0 (0.25) | 4/2 (0.688) | +6.1 [-1.2, +13.5] |
| llm_qwen3b_5shot_constrained | typos | cascade[llm_qwen3b_5shot_constrained] -> llm_qwen3b_5shot_constrained | 0/0 (1) | 1/8 (0.0391) | -16.6 [-25.3, -7.6] |
| llm_qwen3b_5shot_constrained | typos | fuzzy_regex -> cascade[llm_qwen3b_5shot_constrained] | 3/0 (0.25) | 3/4 (1) | -1.2 [-7.7, +5.7] |
| llm_qwen3b_5shot_constrained | casepunct | strict_regex -> llm_qwen3b_5shot_constrained | 2/0 (0.5) | 3/10 (0.0923) | -16.9 [-26.7, -5.8] |
| llm_qwen3b_5shot_constrained | casepunct | fuzzy_regex -> llm_qwen3b_5shot_constrained | 2/0 (0.5) | 3/7 (0.344) | -14.1 [-23.5, -3.3] |
| llm_qwen3b_5shot_constrained | casepunct | strict_regex -> fuzzy_regex | 0/0 (1) | 0/3 (0.25) | -2.8 [-7.0, +1.2] |
| llm_qwen3b_5shot_constrained | casepunct | cascade[llm_qwen3b_5shot_constrained] -> llm_qwen3b_5shot_constrained | 0/0 (1) | 2/10 (0.0386) | -20.3 [-28.5, -11.8] |
| llm_qwen3b_5shot_constrained | casepunct | fuzzy_regex -> cascade[llm_qwen3b_5shot_constrained] | 2/0 (0.5) | 4/0 (0.125) | +6.2 [+0.8, +12.2] |
| llm_qwen3b_5shot_constrained | synonyms | strict_regex -> llm_qwen3b_5shot_constrained | 12/0 (0.000488) | 2/8 (0.109) | -22.7 [-34.3, -11.1] |
| llm_qwen3b_5shot_constrained | synonyms | fuzzy_regex -> llm_qwen3b_5shot_constrained | 11/0 (0.000977) | 2/7 (0.18) | -21.0 [-32.3, -9.8] |
| llm_qwen3b_5shot_constrained | synonyms | strict_regex -> fuzzy_regex | 1/0 (1) | 0/1 (1) | -1.7 [-5.5, +1.7] |
| llm_qwen3b_5shot_constrained | synonyms | cascade[llm_qwen3b_5shot_constrained] -> llm_qwen3b_5shot_constrained | 0/0 (1) | 1/8 (0.0391) | -21.2 [-32.0, -10.8] |
| llm_qwen3b_5shot_constrained | synonyms | fuzzy_regex -> cascade[llm_qwen3b_5shot_constrained] | 11/0 (0.000977) | 2/0 (0.5) | +0.3 [-4.9, +5.7] |
| llm_qwen3b_5shot_constrained | shorthand | strict_regex -> llm_qwen3b_5shot_constrained | 11/0 (0.000977) | 4/4 (1) | -5.3 [-14.9, +5.3] |
| llm_qwen3b_5shot_constrained | shorthand | fuzzy_regex -> llm_qwen3b_5shot_constrained | 10/0 (0.00195) | 4/8 (0.388) | -11.6 [-20.9, -1.4] |
| llm_qwen3b_5shot_constrained | shorthand | strict_regex -> fuzzy_regex | 1/0 (1) | 4/0 (0.125) | +6.3 [+2.1, +11.1] |
| llm_qwen3b_5shot_constrained | shorthand | cascade[llm_qwen3b_5shot_constrained] -> llm_qwen3b_5shot_constrained | 0/0 (1) | 1/4 (0.375) | -8.6 [-16.1, -0.8] |
| llm_qwen3b_5shot_constrained | shorthand | fuzzy_regex -> cascade[llm_qwen3b_5shot_constrained] | 10/0 (0.00195) | 3/4 (1) | -3.0 [-9.3, +3.6] |
| llm_qwen3b_5shot_constrained | oos | strict_regex -> llm_qwen3b_5shot_constrained | 0/8 (0.00781) | 0/8 (0.00781) | – |
| llm_qwen3b_5shot_constrained | oos | fuzzy_regex -> llm_qwen3b_5shot_constrained | 2/5 (0.453) | 2/5 (0.453) | – |
| llm_qwen3b_5shot_constrained | oos | strict_regex -> fuzzy_regex | 0/5 (0.0625) | 0/5 (0.0625) | – |
| llm_qwen3b_5shot_constrained | oos | cascade[llm_qwen3b_5shot_constrained] -> llm_qwen3b_5shot_constrained | 0/0 (1) | 0/0 (1) | – |
| llm_qwen3b_5shot_constrained | oos | fuzzy_regex -> cascade[llm_qwen3b_5shot_constrained] | 2/5 (0.453) | 2/5 (0.453) | – |
| llm_qwen3b_5shot_free | clean | strict_regex -> llm_qwen3b_5shot_free | 2/0 (0.5) | 2/18 (0.000402) | -25.0 [-35.1, -14.5] |
| llm_qwen3b_5shot_free | clean | fuzzy_regex -> llm_qwen3b_5shot_free | 2/0 (0.5) | 2/14 (0.00418) | -22.1 [-32.4, -12.1] |
| llm_qwen3b_5shot_free | clean | strict_regex -> fuzzy_regex | 0/0 (1) | 0/4 (0.125) | -2.8 [-7.0, +1.0] |
| llm_qwen3b_5shot_free | clean | cascade[llm_qwen3b_5shot_free] -> llm_qwen3b_5shot_free | 0/0 (1) | 2/18 (0.000402) | -26.1 [-35.8, -16.6] |
| llm_qwen3b_5shot_free | clean | fuzzy_regex -> cascade[llm_qwen3b_5shot_free] | 2/0 (0.5) | 4/0 (0.125) | +3.9 [-0.3, +8.7] |
| llm_qwen3b_5shot_free | typos | strict_regex -> llm_qwen3b_5shot_free | 5/0 (0.0625) | 2/8 (0.109) | -11.1 [-21.8, +0.1] |
| llm_qwen3b_5shot_free | typos | fuzzy_regex -> llm_qwen3b_5shot_free | 2/0 (0.5) | 2/10 (0.0386) | -17.2 [-27.0, -6.9] |
| llm_qwen3b_5shot_free | typos | strict_regex -> fuzzy_regex | 3/0 (0.25) | 4/2 (0.688) | +6.1 [-1.2, +13.5] |
| llm_qwen3b_5shot_free | typos | cascade[llm_qwen3b_5shot_free] -> llm_qwen3b_5shot_free | 0/0 (1) | 1/8 (0.0391) | -16.8 [-25.7, -7.7] |
| llm_qwen3b_5shot_free | typos | fuzzy_regex -> cascade[llm_qwen3b_5shot_free] | 2/0 (0.5) | 3/4 (1) | -0.4 [-6.6, +6.5] |
| llm_qwen3b_5shot_free | casepunct | strict_regex -> llm_qwen3b_5shot_free | 2/0 (0.5) | 3/10 (0.0923) | -16.9 [-26.7, -5.8] |
| llm_qwen3b_5shot_free | casepunct | fuzzy_regex -> llm_qwen3b_5shot_free | 2/0 (0.5) | 3/7 (0.344) | -14.1 [-23.5, -3.3] |
| llm_qwen3b_5shot_free | casepunct | strict_regex -> fuzzy_regex | 0/0 (1) | 0/3 (0.25) | -2.8 [-7.0, +1.2] |
| llm_qwen3b_5shot_free | casepunct | cascade[llm_qwen3b_5shot_free] -> llm_qwen3b_5shot_free | 0/0 (1) | 2/10 (0.0386) | -20.3 [-28.5, -11.8] |
| llm_qwen3b_5shot_free | casepunct | fuzzy_regex -> cascade[llm_qwen3b_5shot_free] | 2/0 (0.5) | 4/0 (0.125) | +6.2 [+0.8, +12.2] |
| llm_qwen3b_5shot_free | synonyms | strict_regex -> llm_qwen3b_5shot_free | 11/0 (0.000977) | 2/8 (0.109) | -22.2 [-33.6, -10.5] |
| llm_qwen3b_5shot_free | synonyms | fuzzy_regex -> llm_qwen3b_5shot_free | 10/0 (0.00195) | 2/7 (0.18) | -20.5 [-31.8, -9.1] |
| llm_qwen3b_5shot_free | synonyms | strict_regex -> fuzzy_regex | 1/0 (1) | 0/1 (1) | -1.7 [-5.5, +1.7] |
| llm_qwen3b_5shot_free | synonyms | cascade[llm_qwen3b_5shot_free] -> llm_qwen3b_5shot_free | 0/0 (1) | 1/8 (0.0391) | -21.5 [-32.3, -11.0] |
| llm_qwen3b_5shot_free | synonyms | fuzzy_regex -> cascade[llm_qwen3b_5shot_free] | 10/0 (0.00195) | 2/0 (0.5) | +1.0 [-3.9, +6.2] |
| llm_qwen3b_5shot_free | shorthand | strict_regex -> llm_qwen3b_5shot_free | 11/0 (0.000977) | 4/4 (1) | -5.3 [-14.9, +5.3] |
| llm_qwen3b_5shot_free | shorthand | fuzzy_regex -> llm_qwen3b_5shot_free | 10/0 (0.00195) | 4/8 (0.388) | -11.6 [-20.9, -1.4] |
| llm_qwen3b_5shot_free | shorthand | strict_regex -> fuzzy_regex | 1/0 (1) | 4/0 (0.125) | +6.3 [+2.1, +11.1] |
| llm_qwen3b_5shot_free | shorthand | cascade[llm_qwen3b_5shot_free] -> llm_qwen3b_5shot_free | 0/0 (1) | 1/4 (0.375) | -8.6 [-16.1, -0.8] |
| llm_qwen3b_5shot_free | shorthand | fuzzy_regex -> cascade[llm_qwen3b_5shot_free] | 10/0 (0.00195) | 3/4 (1) | -3.0 [-9.3, +3.6] |
| llm_qwen3b_5shot_free | oos | strict_regex -> llm_qwen3b_5shot_free | 0/8 (0.00781) | 0/8 (0.00781) | – |
| llm_qwen3b_5shot_free | oos | fuzzy_regex -> llm_qwen3b_5shot_free | 2/5 (0.453) | 2/5 (0.453) | – |
| llm_qwen3b_5shot_free | oos | strict_regex -> fuzzy_regex | 0/5 (0.0625) | 0/5 (0.0625) | – |
| llm_qwen3b_5shot_free | oos | cascade[llm_qwen3b_5shot_free] -> llm_qwen3b_5shot_free | 0/0 (1) | 0/0 (1) | – |
| llm_qwen3b_5shot_free | oos | fuzzy_regex -> cascade[llm_qwen3b_5shot_free] | 2/5 (0.453) | 2/5 (0.453) | – |
| llm_qwen7b_5shot_constrained | clean | strict_regex -> llm_qwen7b_5shot_constrained | 0/0 (1) | 3/12 (0.0352) | -21.8 [-33.9, -9.6] |
| llm_qwen7b_5shot_constrained | clean | fuzzy_regex -> llm_qwen7b_5shot_constrained | 0/0 (1) | 5/11 (0.21) | -18.1 [-30.7, -5.0] |
| llm_qwen7b_5shot_constrained | clean | strict_regex -> fuzzy_regex | 0/0 (1) | 0/3 (0.25) | -3.7 [-9.1, +0.0] |
| llm_qwen7b_5shot_constrained | clean | cascade[llm_qwen7b_5shot_constrained] -> llm_qwen7b_5shot_constrained | 0/0 (1) | 2/12 (0.0129) | -24.5 [-35.2, -13.6] |
| llm_qwen7b_5shot_constrained | clean | fuzzy_regex -> cascade[llm_qwen7b_5shot_constrained] | 0/0 (1) | 4/0 (0.125) | +6.4 [+1.6, +13.2] |
| llm_qwen7b_5shot_constrained | typos | strict_regex -> llm_qwen7b_5shot_constrained | 1/0 (1) | 4/8 (0.388) | -13.5 [-25.7, -0.1] |
| llm_qwen7b_5shot_constrained | typos | fuzzy_regex -> llm_qwen7b_5shot_constrained | 1/0 (1) | 4/10 (0.18) | -15.7 [-28.5, -1.9] |
| llm_qwen7b_5shot_constrained | typos | strict_regex -> fuzzy_regex | 0/0 (1) | 3/1 (0.625) | +2.2 [-4.7, +8.3] |
| llm_qwen7b_5shot_constrained | typos | cascade[llm_qwen7b_5shot_constrained] -> llm_qwen7b_5shot_constrained | 0/0 (1) | 3/8 (0.227) | -17.2 [-28.2, -6.0] |
| llm_qwen7b_5shot_constrained | typos | fuzzy_regex -> cascade[llm_qwen7b_5shot_constrained] | 1/0 (1) | 2/3 (1) | +1.5 [-5.6, +9.9] |
| llm_qwen7b_5shot_constrained | casepunct | strict_regex -> llm_qwen7b_5shot_constrained | 0/0 (1) | 4/6 (0.754) | -12.9 [-25.6, +0.6] |
| llm_qwen7b_5shot_constrained | casepunct | fuzzy_regex -> llm_qwen7b_5shot_constrained | 0/0 (1) | 6/6 (1) | -9.1 [-22.1, +4.7] |
| llm_qwen7b_5shot_constrained | casepunct | strict_regex -> fuzzy_regex | 0/0 (1) | 0/2 (0.5) | -3.7 [-8.9, +0.0] |
| llm_qwen7b_5shot_constrained | casepunct | cascade[llm_qwen7b_5shot_constrained] -> llm_qwen7b_5shot_constrained | 0/0 (1) | 2/6 (0.289) | -17.9 [-28.6, -7.0] |
| llm_qwen7b_5shot_constrained | casepunct | fuzzy_regex -> cascade[llm_qwen7b_5shot_constrained] | 0/0 (1) | 4/0 (0.125) | +8.7 [+3.1, +16.3] |
| llm_qwen7b_5shot_constrained | synonyms | strict_regex -> llm_qwen7b_5shot_constrained | 7/0 (0.0156) | 4/6 (0.754) | -7.8 [-18.8, +4.8] |
| llm_qwen7b_5shot_constrained | synonyms | fuzzy_regex -> llm_qwen7b_5shot_constrained | 6/0 (0.0312) | 5/6 (1) | -5.7 [-16.9, +6.7] |
| llm_qwen7b_5shot_constrained | synonyms | strict_regex -> fuzzy_regex | 1/0 (1) | 0/1 (1) | -2.1 [-6.0, +0.0] |
| llm_qwen7b_5shot_constrained | synonyms | cascade[llm_qwen7b_5shot_constrained] -> llm_qwen7b_5shot_constrained | 0/0 (1) | 1/6 (0.125) | -15.5 [-23.7, -7.3] |
| llm_qwen7b_5shot_constrained | synonyms | fuzzy_regex -> cascade[llm_qwen7b_5shot_constrained] | 6/0 (0.0312) | 4/0 (0.125) | +9.8 [+4.1, +18.0] |
| llm_qwen7b_5shot_constrained | shorthand | strict_regex -> llm_qwen7b_5shot_constrained | 7/0 (0.0156) | 4/5 (1) | -3.8 [-16.9, +10.5] |
| llm_qwen7b_5shot_constrained | shorthand | fuzzy_regex -> llm_qwen7b_5shot_constrained | 6/0 (0.0312) | 4/9 (0.267) | -11.0 [-27.0, +4.5] |
| llm_qwen7b_5shot_constrained | shorthand | strict_regex -> fuzzy_regex | 1/0 (1) | 4/0 (0.125) | +7.2 [+2.0, +13.2] |
| llm_qwen7b_5shot_constrained | shorthand | cascade[llm_qwen7b_5shot_constrained] -> llm_qwen7b_5shot_constrained | 0/0 (1) | 2/5 (0.453) | -8.0 [-19.1, +3.0] |
| llm_qwen7b_5shot_constrained | shorthand | fuzzy_regex -> cascade[llm_qwen7b_5shot_constrained] | 6/0 (0.0312) | 2/4 (0.688) | -3.0 [-11.1, +6.1] |
| llm_qwen7b_5shot_constrained | oos | strict_regex -> llm_qwen7b_5shot_constrained | 0/3 (0.25) | 0/3 (0.25) | – |
| llm_qwen7b_5shot_constrained | oos | fuzzy_regex -> llm_qwen7b_5shot_constrained | 3/2 (1) | 3/2 (1) | – |
| llm_qwen7b_5shot_constrained | oos | strict_regex -> fuzzy_regex | 0/4 (0.125) | 0/4 (0.125) | – |
| llm_qwen7b_5shot_constrained | oos | cascade[llm_qwen7b_5shot_constrained] -> llm_qwen7b_5shot_constrained | 0/0 (1) | 0/0 (1) | – |
| llm_qwen7b_5shot_constrained | oos | fuzzy_regex -> cascade[llm_qwen7b_5shot_constrained] | 3/2 (1) | 3/2 (1) | – |

## Error categories (all in-scope sets)

| parser | hallucinated value | invalid output | missed slot | spurious slot | wrong boundary | wrong intent | wrong slot label | wrong value |
|---|---|---|---|---|---|---|---|---|
| strict_regex | 0 | 0 | 86 | 18 | 37 | 15 | 9 | 0 |
| fuzzy_regex | 0 | 0 | 88 | 38 | 32 | 13 | 9 | 0 |
| llm_qwen0.5b_5shot_constrained | 80 | 18 | 73 | 101 | 58 | 50 | 75 | 32 |
| llm_qwen0.5b_5shot_free | 79 | 21 | 71 | 100 | 56 | 49 | 75 | 31 |
| llm_qwen3b_5shot_constrained | 40 | 0 | 91 | 79 | 68 | 0 | 138 | 22 |
| llm_qwen3b_5shot_free | 36 | 2 | 91 | 79 | 68 | 0 | 138 | 20 |
| llm_qwen7b_5shot_constrained | 20 | 0 | 66 | 50 | 66 | 0 | 45 | 8 |
