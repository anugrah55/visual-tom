# Table 6 re-analysis from the authors' saved responses

gpt-4.1-mini run used: original; grader: final_excl_trunc

Responses cut off at max_tokens=200 (finish_reason=length): {"claude-sonnet-4|B_auto": 26, "gemini-2.5-pro-preview|B_auto": 8, "gemini-2.5-pro-preview|B_full": 5, "gemini-2.5-pro-preview|C": 1, "llama-4-maverick|B_auto": 10, "llama-4-maverick|B_full": 4, "llama-4-maverick|C": 9, "ministral-8b-2512|B_auto": 1}
Duplicate records (model, source) skipped/overridden: {"gpt-4.1-mini|smalltier": 4000}
Responses that are API errors: {"qwen-2.5-vl-72b-instruct|D_mismatch": 2}
Stored label != paper grader re-grade: {}

| Model | A | B_percept | D_mismatch | D_noise | D_shuffled | B_full | C |
|---|---|---|---|---|---|---|---|
| gpt-4o-2024-11-20 | 76.4 | 90.2 | 87.4 | 88.6 | 89.6 | 99.2 | 91.6 |
| gemini-2.5-pro-preview | 77.0 | 97.1 | 71.9 | 87.1 | 89.9 | 96.4 | 99.3 |
| claude-sonnet-4 | 92.9 | 100.0 | 95.2 | 98.8 | 100.0 | 100.0 | 100.0 |
| qwen-2.5-vl-72b-instruct | 79.2 | 90.0 | 83.0 | 87.6 | 87.2 | 100.0 | 99.4 |
| llama-4-maverick | 89.4 | 87.6 | 92.9 | 86.7 | 95.6 | 96.5 | 92.0 |
| gpt-4.1-mini | 70.2 | 80.2 | 72.6 | 79.6 | 79.0 | 100.0 | 94.8 |
| ministral-8b-2512 | 53.2 | 88.3 | 73.4 | 81.0 | 86.9 | 97.3 | 86.7 |
| **mean (7 models)** | 76.9 | 90.5 | 82.4 | 87.1 | 89.7 | 98.5 | 94.8 |

## Paired McNemar vs A (pooled over models x probes)

| Condition | n pairs | A wrong->right | A right->wrong | chi2 | p |
|---|---|---|---|---|---|
| B_percept | 2325 | 517 | 140 | 216.3 | 5.7e-49 |
| D_mismatch | 2325 | 431 | 247 | 49.9 | 1.6e-12 |
| D_noise | 2325 | 484 | 182 | 136.9 | 1.2e-31 |
| D_shuffled | 2325 | 522 | 176 | 171.5 | 3.5e-39 |
| B_full | 2325 | 645 | 21 | 584.6 | 3.7e-129 |
| C | 2325 | 545 | 41 | 433.5 | 2.8e-96 |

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

- A: 75.2% yes (n=226)
- B_percept: 99.6% yes (n=226)
- D_mismatch: 69.9% yes (n=226)
- D_noise: 92.5% yes (n=226)
- D_shuffled: 94.2% yes (n=226)
- B_full: 100.0% yes (n=226)
- C: 85.8% yes (n=226)

## Per template (mean over models)

| Template | constant expected answer | A | Bp | D_mismatch | C |
|---|---|---|---|---|---|
| knowledge_belief | left | 65.9 | 91.5 | 80.7 | 99.1 |
| knowledge_who_knows | stayed | 72.3 | 100.0 | 100.0 | 88.6 |
| perspectives_differ | different | 100.0 | 98.4 | 98.4 | 100.0 |
| reality_vs_belief | actually right belief left | 77.0 | 77.5 | 71.4 | 96.7 |
| sally_anne_belief | left | 85.5 | 98.1 | 81.2 | 100.0 |
| sally_anne_reality | right | 70.4 | 100.0 | 93.6 | 100.0 |
| sally_anne_search | left | 80.5 | 57.5 | 53.8 | 99.1 |
| second_order | yes | 75.2 | 99.6 | 69.9 | 85.4 |
| two_rooms | right | 34.4 | 54.0 | 51.3 | 66.5 |
| unexpected_contents | round objects | 59.5 | 100.0 | 91.5 | 99.2 |

## Gains with template-clustered 95% CIs (bootstrap over the 10 Stage 3 templates)

| Contrast | gain (pp) | 95% CI | per-template gains |
|---|---|---|---|
| B_percept - A | +15.2 | [+6.6, +23.1] | {"knowledge_belief": 21.7, "knowledge_who_knows": 20.7, "perspectives_differ": -2.0, "reality_vs_belief": -4.2, "sally_anne_belief": 22.7, "sally_anne_reality": 25.8, "sally_anne_search": -4.1, "second_order": 19.0, "two_rooms": 15.5, "unexpected_contents": 36.4} |
| D_mismatch - A | +6.4 | [-1.4, +14.6] | {"knowledge_belief": 11.3, "knowledge_who_knows": 20.7, "perspectives_differ": -2.0, "reality_vs_belief": -2.5, "sally_anne_belief": 6.3, "sally_anne_reality": 20.7, "sally_anne_search": -11.7, "second_order": -12.4, "two_rooms": 7.1, "unexpected_contents": 26.6} |
| D_noise - A | +12.3 | [+4.3, +20.2] | {"knowledge_belief": 20.8, "knowledge_who_knows": 20.1, "perspectives_differ": -7.4, "reality_vs_belief": -0.9, "sally_anne_belief": 17.0, "sally_anne_reality": 23.8, "sally_anne_search": -4.5, "second_order": 13.6, "two_rooms": 6.3, "unexpected_contents": 34.2} |
| D_shuffled - A | +13.4 | [+5.1, +22.0] | {"knowledge_belief": 27.5, "knowledge_who_knows": 20.1, "perspectives_differ": 0.0, "reality_vs_belief": -1.3, "sally_anne_belief": 12.7, "sally_anne_reality": 25.8, "sally_anne_search": -7.5, "second_order": 15.6, "two_rooms": 4.8, "unexpected_contents": 36.4} |
| B_percept - D_mismatch | +8.7 | [+3.6, +14.9] | {"knowledge_belief": 10.3, "knowledge_who_knows": 0.0, "perspectives_differ": 0.0, "reality_vs_belief": -1.6, "sally_anne_belief": 16.5, "sally_anne_reality": 5.1, "sally_anne_search": 7.6, "second_order": 31.4, "two_rooms": 8.4, "unexpected_contents": 9.8} |
| B_percept - D_noise | +2.8 | [+0.8, +4.9] | {"knowledge_belief": 0.9, "knowledge_who_knows": 0.6, "perspectives_differ": 5.4, "reality_vs_belief": -3.3, "sally_anne_belief": 5.7, "sally_anne_reality": 2.0, "sally_anne_search": 0.4, "second_order": 5.3, "two_rooms": 9.1, "unexpected_contents": 2.2} |
| B_percept - D_shuffled | +1.7 | [-1.3, +5.0] | {"knowledge_belief": -5.8, "knowledge_who_knows": 0.6, "perspectives_differ": -2.0, "reality_vs_belief": -2.9, "sally_anne_belief": 10.0, "sally_anne_reality": 0.0, "sally_anne_search": 3.4, "second_order": 3.4, "two_rooms": 10.6, "unexpected_contents": 0.0} |
