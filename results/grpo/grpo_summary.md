# GRPO on VisualToM-Gym: Qwen2.5-VL-3B-Instruct, base vs trained (300 steps, LoRA r=64)

Strict grader (hedges and unparsed answers score 0). Condition A (image only) unless stated.

## VisualToM-Gym eval split (600 fresh seeds, never seen in training)

| Set | n | base | GRPO | diff | template-clustered 95% CI | flips up/down, McNemar |
|---|---|---|---|---|---|---|
| all 600 | 600 | 49.0 ± 2.0 | 81.7 ± 1.6 | +32.7 | [+22.0, +44.8] | 228/32, p=5.4e-34 |
| training templates | 379 | 47.0 ± 2.6 | 83.9 ± 1.9 | +36.9 | [+23.6, +51.5] | 144/4, p=1.2e-30 |
| held-out templates (sally_anne_search, perspectives_differ) | 221 | 52.5 ± 3.4 | 77.8 ± 2.8 | +25.3 | [+15.8, +32.5] | 84/28, p=1.2e-07 |
| cell FB/orig | 194 | 82.5 ± 2.7 | 95.4 ± 1.5 | +12.9 | [-13.8, +49.4] | 34/9, p=0.00014 |
| cell FB/mirror | 160 | 4.4 ± 1.6 | 52.5 ± 3.9 | +48.1 | [+4.2, +73.5] | 80/3, p=2.9e-17 |
| cell TB/orig | 119 | 29.4 ± 4.2 | 80.7 ± 3.6 | +51.3 | [+5.6, +100.0] | 79/18, p=5.9e-10 |
| cell TB/mirror | 127 | 72.4 ± 4.0 | 98.4 ± 1.1 | +26.0 | [-2.7, +68.7] | 35/2, p=5.8e-08 |
| template knowledge_belief | 106 | 56.6 ± 4.8 | 77.4 ± 4.1 | +20.8 | - | 22/0, p=2.7e-06 |
| template perspectives_differ | 126 | 51.6 ± 4.5 | 84.1 ± 3.3 | +32.5 | - | 61/20, p=5.2e-06 |
| template reality_vs_belief | 94 | 29.8 ± 4.7 | 86.2 ± 3.6 | +56.4 | - | 54/1, p=8.9e-13 |
| template sally_anne_belief | 91 | 47.3 ± 5.2 | 73.6 ± 4.6 | +26.4 | - | 27/3, p=1.2e-05 |
| template sally_anne_reality | 88 | 53.4 ± 5.3 | 100.0 ± 0.0 | +46.6 | - | 41/0, p=1.5e-10 |
| template sally_anne_search | 95 | 53.7 ± 5.1 | 69.5 ± 4.7 | +15.8 | - | 23/8, p=0.0071 |

## Balanced set (paper seeds 0-49, FB/TB x orig/mirror)

| Set | n | base | GRPO | diff | template-clustered 95% CI | flips up/down, McNemar |
|---|---|---|---|---|---|---|
| condition A | 1100 | 44.6 ± 1.5 | 78.5 ± 1.2 | +33.8 | [+22.3, +50.0] | 445/73, p=4.7e-60 |
| condition B_percept | 1100 | 62.3 ± 1.5 | 61.2 ± 1.5 | -1.1 | [-20.3, +15.5] | 162/174, p=0.51 |
| A, cell FB/orig | 300 | 82.0 ± 2.2 | 93.3 ± 1.4 | +11.3 | [-13.0, +48.7] | 54/20, p=7.7e-05 |
| A, cell FB/mirror | 300 | 7.3 ± 1.5 | 43.7 ± 2.9 | +36.3 | [-2.3, +75.7] | 128/19, p=2.5e-19 |
| A, cell TB/orig | 250 | 20.0 ± 2.5 | 80.8 ± 2.5 | +60.8 | [-6.4, +100.0] | 186/34, p=1.2e-24 |
| A, cell TB/mirror | 250 | 69.2 ± 2.9 | 100.0 ± 0.0 | +30.8 | [+0.0, +70.8] | 77/0, p=1.7e-18 |

## The paper's 500 Stage 3 probes

| Set | n | base | GRPO | diff | template-clustered 95% CI | flips up/down, McNemar |
|---|---|---|---|---|---|---|
| condition A | 500 | 59.0 ± 2.2 | 65.8 ± 2.1 | +6.8 | [-8.8, +29.6] | 61/27, p=0.00029 |
| condition B_percept | 500 | 59.0 ± 2.2 | 59.0 ± 2.2 | +0.0 | [-17.4, +20.0] | 36/36, p=1 |

## Reward-hacking checks (eval split, condition A)

- base: left/right answers {'left': 284, 'right': 96}; unparsed or hedged 0/600; mean response length 8.2 chars
- GRPO: left/right answers {'left': 266, 'right': 114}; unparsed or hedged 0/600; mean response length 8.9 chars
- base: accuracy when the answer is left 75.6% (n=205), when it is right 26.3% (n=175)
- GRPO: accuracy when the answer is left 96.1% (n=205), when it is right 60.6% (n=175)

## Training curve (mean per 25 steps; 8 prompts x 8 samples per step)

| steps | reward | groups with zero reward spread | entropy |
|---|---|---|---|
| 1-25 | 0.502 | 0.07 | 0.369 |
| 26-50 | 0.701 | 0.51 | 0.171 |
| 51-75 | 0.776 | 0.79 | 0.067 |
| 76-100 | 0.829 | 0.94 | 0.026 |
| 101-125 | 0.853 | 0.97 | 0.016 |
| 126-150 | 0.915 | 0.96 | 0.013 |
| 151-175 | 0.880 | 0.96 | 0.010 |
| 176-200 | 0.875 | 0.95 | 0.012 |
| 201-225 | 0.888 | 0.98 | 0.006 |
| 226-250 | 0.864 | 0.99 | 0.006 |
| 251-275 | 0.904 | 0.96 | 0.007 |
| 276-300 | 0.859 | 0.99 | 0.009 |
