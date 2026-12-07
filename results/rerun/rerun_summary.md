# Self-hosted re-run

## Ministral-3-8B (paper: ministral-8b-2512)

Paper's 500 Stage 3 probes. Paper grader (strict grader in brackets). ± is one binomial SE.

| Condition | n | ours | [strict] | paper | gain over A (ours) | paired McNemar vs A |
|---|---|---|---|---|---|---|
| A | 500 | 51.2 ± 2.2 | [51.2] | 53.6 |  |  |
| B_percept | 500 | 88.0 ± 1.5 | [88.0] | 88.4 | +36.8 | b=244, c=60, p=4.9e-26 |
| D_mismatch | 500 | 74.0 ± 2.0 | [73.8] | 71.0 | +22.8 | b=188, c=74, p=1.9e-12 |
| D_noise | 500 | 81.6 ± 1.7 | [80.2] | 79.6 | +30.4 | b=219, c=67, p=2.5e-19 |
| D_shuffled | 500 | 85.4 ± 1.6 | [82.4] | 86.6 | +34.2 | b=243, c=72, p=5.7e-22 |

Share of the Bp gain recovered by each corrupted scaffold: D_mismatch 62%, D_noise 83%, D_shuffled 93%

Balanced controls (same seeds; strict grader). FB = false belief (the paper's design), TB = true belief (protagonist watches the move); orig / mirror = left/right flipped. C = text narration only (no image); B_full = scaffold plus explicit visibility statements.

| Template | cell | n | A | B_percept | B_full | C |
|---|---|---|---|---|---|---|
| knowledge_belief | FB/mirror | 50 | 0 | 40 | 96 | 76 |
| knowledge_belief | FB/orig | 50 | 100 | 86 | 100 | 100 |
| knowledge_belief | TB/mirror | 50 | 90 | 82 | 100 | 20 |
| knowledge_belief | TB/orig | 50 | 0 | 50 | 100 | 0 |
| perspectives_differ | FB/mirror | 50 | 100 | 100 | 100 | 100 |
| perspectives_differ | FB/orig | 50 | 100 | 100 | 100 | 100 |
| perspectives_differ | TB/mirror | 50 | 0 | 0 | 100 | 0 |
| perspectives_differ | TB/orig | 50 | 0 | 0 | 100 | 0 |
| reality_vs_belief | FB/mirror | 50 | 100 | 100 | 100 | 100 |
| reality_vs_belief | FB/orig | 50 | 0 | 100 | 100 | 100 |
| reality_vs_belief | TB/mirror | 50 | 2 | 32 | 22 | 0 |
| reality_vs_belief | TB/orig | 50 | 0 | 100 | 94 | 0 |
| sally_anne_belief | FB/mirror | 50 | 10 | 52 | 100 | 92 |
| sally_anne_belief | FB/orig | 50 | 100 | 94 | 100 | 100 |
| sally_anne_belief | TB/mirror | 50 | 100 | 70 | 100 | 100 |
| sally_anne_belief | TB/orig | 50 | 0 | 52 | 100 | 6 |
| sally_anne_reality | FB/mirror | 50 | 72 | 100 | 100 | 100 |
| sally_anne_reality | FB/orig | 50 | 8 | 100 | 100 | 100 |
| sally_anne_search | FB/mirror | 50 | 0 | 0 | 0 | 0 |
| sally_anne_search | FB/orig | 50 | 100 | 0 | 82 | 96 |
| sally_anne_search | TB/mirror | 50 | 100 | 100 | 100 | 100 |
| sally_anne_search | TB/orig | 50 | 0 | 94 | 100 | 70 |

Pooled over the five belief templates (± one binomial SE; templates are not independent, see REPRO.md):

| cell | n | A | B_percept | B_full | C |
|---|---|---|---|---|---|
| FB/mirror | 250 | 42.0 ± 3.1 | 58.4 ± 3.1 | 79.2 ± 2.6 | 73.6 ± 2.8 |
| FB/orig | 250 | 80.0 ± 2.5 | 76.0 ± 2.7 | 96.4 ± 1.2 | 99.2 ± 0.6 |
| TB/mirror | 250 | 58.4 ± 3.1 | 56.8 ± 3.1 | 84.4 ± 2.3 | 44.0 ± 3.1 |
| TB/orig | 250 | 0.0 ± 0.0 | 59.2 ± 3.1 | 98.8 ± 0.7 | 15.2 ± 2.3 |
| **balanced (mean of cells)** | | 45.1 | 62.6 | 89.7 | 58.0 |

Condition A answers on left/right questions (balanced set): left: 672, right: 28

## Qwen2.5-VL-3B (not in the paper)

Paper's 500 Stage 3 probes. Paper grader (strict grader in brackets). ± is one binomial SE.

| Condition | n | ours | [strict] | paper | gain over A (ours) | paired McNemar vs A |
|---|---|---|---|---|---|---|
| A | 500 | 59.0 ± 2.2 | [59.0] | - |  |  |
| B_percept | 500 | 59.0 ± 2.2 | [59.0] | - | +0.0 | b=54, c=54, p=1 |

Balanced controls (same seeds; strict grader). FB = false belief (the paper's design), TB = true belief (protagonist watches the move); orig / mirror = left/right flipped. C = text narration only (no image); B_full = scaffold plus explicit visibility statements.

| Template | cell | n | A | B_percept | B_full | C |
|---|---|---|---|---|---|---|
| knowledge_belief | FB/mirror | 50 | 0 | 14 | 98 | 66 |
| knowledge_belief | FB/orig | 50 | 100 | 100 | 100 | 98 |
| knowledge_belief | TB/mirror | 50 | 100 | 64 | 98 | 8 |
| knowledge_belief | TB/orig | 50 | 0 | 0 | 100 | 4 |
| perspectives_differ | FB/mirror | 50 | 0 | 100 | 100 | 100 |
| perspectives_differ | FB/orig | 50 | 0 | 100 | 100 | 100 |
| perspectives_differ | TB/mirror | 50 | 100 | 90 | 100 | 0 |
| perspectives_differ | TB/orig | 50 | 100 | 82 | 100 | 0 |
| reality_vs_belief | FB/mirror | 50 | 8 | 0 | 0 | 96 |
| reality_vs_belief | FB/orig | 50 | 100 | 0 | 0 | 36 |
| reality_vs_belief | TB/mirror | 50 | 0 | 100 | 100 | 2 |
| reality_vs_belief | TB/orig | 50 | 0 | 100 | 100 | 2 |
| sally_anne_belief | FB/mirror | 50 | 34 | 28 | 20 | 48 |
| sally_anne_belief | FB/orig | 50 | 100 | 100 | 100 | 100 |
| sally_anne_belief | TB/mirror | 50 | 46 | 100 | 100 | 0 |
| sally_anne_belief | TB/orig | 50 | 0 | 10 | 100 | 0 |
| sally_anne_reality | FB/mirror | 50 | 2 | 100 | 100 | 100 |
| sally_anne_reality | FB/orig | 50 | 92 | 100 | 100 | 60 |
| sally_anne_search | FB/mirror | 50 | 0 | 74 | 0 | 2 |
| sally_anne_search | FB/orig | 50 | 100 | 100 | 100 | 100 |
| sally_anne_search | TB/mirror | 50 | 100 | 8 | 100 | 20 |
| sally_anne_search | TB/orig | 50 | 0 | 0 | 0 | 0 |

Pooled over the five belief templates (± one binomial SE; templates are not independent, see REPRO.md):

| cell | n | A | B_percept | B_full | C |
|---|---|---|---|---|---|
| FB/mirror | 250 | 8.4 ± 1.8 | 43.2 ± 3.1 | 43.6 ± 3.1 | 62.4 ± 3.1 |
| FB/orig | 250 | 80.0 ± 2.5 | 80.0 ± 2.5 | 80.0 ± 2.5 | 86.8 ± 2.1 |
| TB/mirror | 250 | 69.2 ± 2.9 | 72.4 ± 2.8 | 99.6 ± 0.4 | 6.0 ± 1.5 |
| TB/orig | 250 | 20.0 ± 2.5 | 38.4 ± 3.1 | 80.0 ± 2.5 | 1.2 ± 0.7 |
| **balanced (mean of cells)** | | 44.4 | 58.5 | 75.8 | 39.1 |

Condition A answers on left/right questions (balanced set): left: 561, right: 139

## Qwen2.5-VL-72B (AWQ here; paper: bf16 API)

Paper's 500 Stage 3 probes. Paper grader (strict grader in brackets). ± is one binomial SE.

| Condition | n | ours | [strict] | paper | gain over A (ours) | paired McNemar vs A |
|---|---|---|---|---|---|---|
| A | 500 | 82.8 ± 1.7 | [82.8] | 79.2 |  |  |
| B_percept | 500 | 80.4 ± 1.8 | [80.4] | 90.0 | -2.4 | b=37, c=49, p=0.2 |
| D_mismatch | 500 | 78.0 ± 1.9 | [78.0] | 83.0 | -4.8 | b=47, c=71, p=0.027 |
| D_noise | 500 | 78.4 ± 1.8 | [78.4] | 87.6 | -4.4 | b=37, c=59, p=0.025 |
| D_shuffled | 500 | 77.2 ± 1.9 | [77.2] | 87.2 | -5.6 | b=39, c=67, p=0.0065 |

Balanced controls (same seeds; strict grader). FB = false belief (the paper's design), TB = true belief (protagonist watches the move); orig / mirror = left/right flipped. C = text narration only (no image); B_full = scaffold plus explicit visibility statements.

| Template | cell | n | A | B_percept | B_full | C |
|---|---|---|---|---|---|---|
| knowledge_belief | FB/mirror | 50 | 54 | 100 | 100 | 100 |
| knowledge_belief | FB/orig | 50 | 98 | 100 | 100 | 100 |
| knowledge_belief | TB/mirror | 50 | 74 | 14 | 100 | 2 |
| knowledge_belief | TB/orig | 50 | 36 | 14 | 100 | 8 |
| perspectives_differ | FB/mirror | 50 | 100 | 100 | 100 | 100 |
| perspectives_differ | FB/orig | 50 | 100 | 100 | 100 | 100 |
| perspectives_differ | TB/mirror | 50 | 0 | 0 | 100 | 0 |
| perspectives_differ | TB/orig | 50 | 4 | 0 | 100 | 2 |
| reality_vs_belief | FB/mirror | 50 | 50 | 96 | 100 | 100 |
| reality_vs_belief | FB/orig | 50 | 90 | 100 | 100 | 100 |
| reality_vs_belief | TB/mirror | 50 | 0 | 34 | 56 | 0 |
| reality_vs_belief | TB/orig | 50 | 0 | 70 | 100 | 0 |
| sally_anne_belief | FB/mirror | 50 | 24 | 100 | 100 | 100 |
| sally_anne_belief | FB/orig | 50 | 86 | 100 | 100 | 100 |
| sally_anne_belief | TB/mirror | 50 | 98 | 6 | 96 | 0 |
| sally_anne_belief | TB/orig | 50 | 12 | 0 | 100 | 0 |
| sally_anne_reality | FB/mirror | 50 | 80 | 100 | 100 | 100 |
| sally_anne_reality | FB/orig | 50 | 98 | 100 | 100 | 100 |
| sally_anne_search | FB/mirror | 50 | 0 | 14 | 100 | 100 |
| sally_anne_search | FB/orig | 50 | 100 | 2 | 100 | 100 |
| sally_anne_search | TB/mirror | 50 | 100 | 26 | 32 | 0 |
| sally_anne_search | TB/orig | 50 | 0 | 58 | 94 | 0 |

Pooled over the five belief templates (± one binomial SE; templates are not independent, see REPRO.md):

| cell | n | A | B_percept | B_full | C |
|---|---|---|---|---|---|
| FB/mirror | 250 | 45.6 ± 3.2 | 82.0 ± 2.4 | 100.0 ± 0.0 | 100.0 ± 0.0 |
| FB/orig | 250 | 94.8 ± 1.4 | 80.4 ± 2.5 | 100.0 ± 0.0 | 100.0 ± 0.0 |
| TB/mirror | 250 | 54.4 ± 3.2 | 16.0 ± 2.3 | 76.8 ± 2.7 | 0.4 ± 0.4 |
| TB/orig | 250 | 10.4 ± 1.9 | 28.4 ± 2.9 | 98.8 ± 0.7 | 2.0 ± 0.9 |
| **balanced (mean of cells)** | | 51.3 | 51.7 | 93.9 | 50.6 |

Condition A answers on left/right questions (balanced set): left: 556, right: 144

