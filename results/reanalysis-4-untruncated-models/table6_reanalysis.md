# Table 6 re-analysis from the authors' saved responses

gpt-4.1-mini run used: original; grader: paper

Responses cut off at max_tokens=200 (finish_reason=length): {"ministral-8b-2512|B_auto": 1, "ministral-8b-2512|D_mismatch": 1, "ministral-8b-2512|D_noise": 2, "ministral-8b-2512|D_shuffled": 9}
Duplicate records (model, source) skipped/overridden: {"gpt-4.1-mini|smalltier": 4000}
Responses that are API errors: {"qwen-2.5-vl-72b-instruct|D_mismatch": 2}
Stored label != paper grader re-grade: {}

| Model | A | B_percept | D_mismatch | D_noise | D_shuffled | B_full | C |
|---|---|---|---|---|---|---|---|
| gpt-4o-2024-11-20 | 76.4 | 90.2 | 87.4 | 88.6 | 89.6 | 99.2 | 91.6 |
| qwen-2.5-vl-72b-instruct | 79.2 | 90.0 | 83.0 | 87.6 | 87.2 | 100.0 | 99.4 |
| gpt-4.1-mini | 70.2 | 80.2 | 72.6 | 79.6 | 79.0 | 100.0 | 94.8 |
| ministral-8b-2512 | 53.6 | 88.4 | 73.4 | 82.0 | 88.6 | 97.4 | 87.0 |
| **mean (4 models)** | 69.9 | 87.2 | 79.1 | 84.4 | 86.1 | 99.2 | 93.2 |

## Paired McNemar vs A (pooled over models x probes)

| Condition | n pairs | A wrong->right | A right->wrong | chi2 | p |
|---|---|---|---|---|---|
| B_percept | 2000 | 473 | 126 | 201.0 | 1.3e-45 |
| D_mismatch | 2000 | 396 | 211 | 56.4 | 6e-14 |
| D_noise | 2000 | 445 | 153 | 142.6 | 7.3e-33 |
| D_shuffled | 2000 | 484 | 159 | 164.3 | 1.3e-37 |
| B_full | 2000 | 599 | 13 | 561.1 | 4.8e-124 |
| C | 2000 | 499 | 32 | 410.7 | 2.6e-91 |

## Answer-bias checks

| Template | answer kind | expected answers (count) | majority baseline |
|---|---|---|---|
| knowledge_belief | left_right | {'left': 50} | 100% |
| knowledge_who_knows | stayed_left | {'stayed': 50} | 100% |
| perspectives_differ | same_different | {'different': 50} | 100% |
| reality_vs_belief | belief_split | {'actually right belief left': 50} | 100% |
| sally_anne_belief | left_right | {'left': 50} | 100% |
| sally_anne_reality | left_right | {'right': 50} | 100% |
| sally_anne_search | left_right | {'left': 50} | 100% |
| second_order | yes_no | {'yes': 50} | 100% |
| two_rooms | left_right | {'right': 50} | 100% |
| unexpected_contents | round_rectangles | {'round objects': 50} | 100% |

Always answering each template's most common answer scores **100.0%** on the 500 Stage 3 probes.

Share of yes/no responses that start with 'yes', per condition (mean over models):

- A: 73.0% yes (n=200)
- B_percept: 100.0% yes (n=200)
- D_mismatch: 73.5% yes (n=200)
- D_noise: 92.0% yes (n=200)
- D_shuffled: 93.5% yes (n=200)
- B_full: 100.0% yes (n=200)
- C: 84.0% yes (n=200)

## Per template (mean over models)

| Template | constant expected answer | A | Bp | D_mismatch | C |
|---|---|---|---|---|---|
| knowledge_belief | left | 68.5 | 92.5 | 82.5 | 99.0 |
| knowledge_who_knows | stayed | 70.0 | 100.0 | 100.0 | 87.5 |
| perspectives_differ | different | 100.0 | 100.0 | 100.0 | 100.0 |
| reality_vs_belief | actually right belief left | 76.5 | 79.0 | 69.5 | 100.0 |
| sally_anne_belief | left | 87.5 | 98.0 | 81.5 | 100.0 |
| sally_anne_reality | right | 59.5 | 100.0 | 91.0 | 100.0 |
| sally_anne_search | left | 83.5 | 53.0 | 53.5 | 99.0 |
| second_order | yes | 73.0 | 100.0 | 73.5 | 84.0 |
| two_rooms | right | 26.0 | 49.5 | 46.5 | 62.5 |
| unexpected_contents | round objects | 54.0 | 100.0 | 93.0 | 100.0 |

## Gains with template-clustered 95% CIs (bootstrap over the 10 Stage 3 templates)

| Contrast | gain (pp) | 95% CI | per-template gains |
|---|---|---|---|
| B_percept - A | +17.4 | [+3.3, +29.8] | {"knowledge_belief": 24.0, "knowledge_who_knows": 30.0, "perspectives_differ": 0.0, "reality_vs_belief": 2.5, "sally_anne_belief": 10.5, "sally_anne_reality": 40.5, "sally_anne_search": -30.5, "second_order": 27.0, "two_rooms": 23.5, "unexpected_contents": 46.0} |
| D_mismatch - A | +9.2 | [-3.5, +21.8] | {"knowledge_belief": 14.0, "knowledge_who_knows": 30.0, "perspectives_differ": 0.0, "reality_vs_belief": -7.0, "sally_anne_belief": -6.0, "sally_anne_reality": 31.5, "sally_anne_search": -30.0, "second_order": 0.5, "two_rooms": 20.5, "unexpected_contents": 39.0} |
| D_noise - A | +14.6 | [+2.0, +26.6] | {"knowledge_belief": 24.5, "knowledge_who_knows": 29.0, "perspectives_differ": -3.5, "reality_vs_belief": -3.0, "sally_anne_belief": 5.0, "sally_anne_reality": 38.0, "sally_anne_search": -24.0, "second_order": 19.0, "two_rooms": 18.0, "unexpected_contents": 43.0} |
| D_shuffled - A | +16.2 | [+2.7, +28.9] | {"knowledge_belief": 28.0, "knowledge_who_knows": 29.0, "perspectives_differ": 0.0, "reality_vs_belief": -3.5, "sally_anne_belief": 7.5, "sally_anne_reality": 40.5, "sally_anne_search": -27.5, "second_order": 20.5, "two_rooms": 22.0, "unexpected_contents": 46.0} |
| B_percept - D_mismatch | +8.1 | [+3.5, +13.3] | {"knowledge_belief": 10.0, "knowledge_who_knows": 0.0, "perspectives_differ": 0.0, "reality_vs_belief": 9.5, "sally_anne_belief": 16.5, "sally_anne_reality": 9.0, "sally_anne_search": -0.5, "second_order": 26.5, "two_rooms": 3.0, "unexpected_contents": 7.0} |
| B_percept - D_noise | +2.8 | [+0.2, +4.9] | {"knowledge_belief": -0.5, "knowledge_who_knows": 1.0, "perspectives_differ": 3.5, "reality_vs_belief": 5.5, "sally_anne_belief": 5.5, "sally_anne_reality": 2.5, "sally_anne_search": -6.5, "second_order": 8.0, "two_rooms": 5.5, "unexpected_contents": 3.0} |
| B_percept - D_shuffled | +1.1 | [-0.9, +3.1] | {"knowledge_belief": -4.0, "knowledge_who_knows": 1.0, "perspectives_differ": 0.0, "reality_vs_belief": 6.0, "sally_anne_belief": 3.0, "sally_anne_reality": 0.0, "sally_anne_search": -3.0, "second_order": 6.5, "two_rooms": 1.5, "unexpected_contents": 0.0} |
