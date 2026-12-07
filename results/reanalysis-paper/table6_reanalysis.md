# Table 6 re-analysis from the authors' saved responses

gpt-4.1-mini run used: original; grader: paper

Responses cut off at max_tokens=200 (finish_reason=length): {"claude-sonnet-4|A": 312, "claude-sonnet-4|B_auto": 410, "claude-sonnet-4|B_percept": 8, "claude-sonnet-4|D_mismatch": 222, "claude-sonnet-4|D_noise": 221, "claude-sonnet-4|D_shuffled": 331, "gemini-2.5-pro-preview|A": 71, "gemini-2.5-pro-preview|B_auto": 72, "gemini-2.5-pro-preview|B_full": 60, "gemini-2.5-pro-preview|B_percept": 69, "gemini-2.5-pro-preview|C": 54, "gemini-2.5-pro-preview|D_mismatch": 202, "gemini-2.5-pro-preview|D_noise": 204, "gemini-2.5-pro-preview|D_shuffled": 193, "llama-4-maverick|A": 240, "llama-4-maverick|B_auto": 96, "llama-4-maverick|B_full": 13, "llama-4-maverick|B_percept": 30, "llama-4-maverick|C": 34, "llama-4-maverick|D_mismatch": 47, "llama-4-maverick|D_noise": 179, "llama-4-maverick|D_shuffled": 170, "ministral-8b-2512|B_auto": 1, "ministral-8b-2512|D_mismatch": 1, "ministral-8b-2512|D_noise": 2, "ministral-8b-2512|D_shuffled": 9}
Duplicate records (model, source) skipped/overridden: {"gpt-4.1-mini|smalltier": 4000}
Responses that are API errors: {"qwen-2.5-vl-72b-instruct|D_mismatch": 2}
Stored label != paper grader re-grade: {}

| Model | A | B_percept | D_mismatch | D_noise | D_shuffled | B_full | C |
|---|---|---|---|---|---|---|---|
| gpt-4o-2024-11-20 | 76.4 | 90.2 | 87.4 | 88.6 | 89.6 | 99.2 | 91.6 |
| gemini-2.5-pro-preview | 71.8 | 90.4 | 45.0 | 53.8 | 57.6 | 92.6 | 95.4 |
| claude-sonnet-4 | 78.8 | 97.6 | 79.6 | 85.0 | 77.6 | 100.0 | 93.2 |
| qwen-2.5-vl-72b-instruct | 79.2 | 90.0 | 83.0 | 87.6 | 87.2 | 100.0 | 99.4 |
| llama-4-maverick | 87.0 | 85.0 | 84.2 | 82.0 | 86.4 | 99.8 | 100.0 |
| gpt-4.1-mini | 70.2 | 80.2 | 72.6 | 79.6 | 79.0 | 100.0 | 94.8 |
| ministral-8b-2512 | 53.6 | 88.4 | 73.4 | 82.0 | 88.6 | 97.4 | 87.0 |
| **mean (7 models)** | 73.9 | 88.8 | 75.0 | 79.8 | 80.9 | 98.4 | 94.5 |

## Paired McNemar vs A (pooled over models x probes)

| Condition | n pairs | A wrong->right | A right->wrong | chi2 | p |
|---|---|---|---|---|---|
| B_percept | 3500 | 750 | 226 | 281.3 | 3.9e-63 |
| D_mismatch | 3500 | 549 | 508 | 1.6 | 0.21 |
| D_noise | 3500 | 612 | 404 | 42.6 | 6.8e-11 |
| D_shuffled | 3500 | 649 | 404 | 57.0 | 4.3e-14 |
| B_full | 3500 | 893 | 33 | 798.7 | 1e-175 |
| C | 3500 | 785 | 63 | 614.7 | 1.1e-135 |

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

- A: 64.9% yes (n=350)
- B_percept: 97.7% yes (n=350)
- D_mismatch: 55.4% yes (n=350)
- D_noise: 68.6% yes (n=350)
- D_shuffled: 73.7% yes (n=350)
- B_full: 100.0% yes (n=350)
- C: 90.9% yes (n=350)

## Per template (mean over models)

| Template | constant expected answer | A | Bp | D_mismatch | C |
|---|---|---|---|---|---|
| knowledge_belief | left | 72.0 | 90.6 | 78.3 | 99.4 |
| knowledge_who_knows | stayed | 80.6 | 98.0 | 94.9 | 92.3 |
| perspectives_differ | different | 95.7 | 98.6 | 87.1 | 100.0 |
| reality_vs_belief | actually right belief left | 70.0 | 76.6 | 64.3 | 84.3 |
| sally_anne_belief | left | 85.7 | 96.0 | 77.4 | 100.0 |
| sally_anne_reality | right | 74.9 | 98.9 | 88.6 | 100.0 |
| sally_anne_search | left | 83.4 | 66.3 | 62.0 | 99.4 |
| second_order | yes | 64.9 | 97.7 | 55.4 | 90.9 |
| two_rooms | right | 56.0 | 65.7 | 56.6 | 78.6 |
| unexpected_contents | round objects | 55.4 | 100.0 | 85.7 | 100.0 |

## Gains with template-clustered 95% CIs (bootstrap over the 10 Stage 3 templates)

| Contrast | gain (pp) | 95% CI | per-template gains |
|---|---|---|---|
| B_percept - A | +15.0 | [+4.9, +24.9] | {"knowledge_belief": 18.6, "knowledge_who_knows": 17.4, "perspectives_differ": 2.9, "reality_vs_belief": 6.6, "sally_anne_belief": 10.3, "sally_anne_reality": 24.0, "sally_anne_search": -17.1, "second_order": 32.9, "two_rooms": 9.7, "unexpected_contents": 44.6} |
| D_mismatch - A | +1.2 | [-7.3, +10.4] | {"knowledge_belief": 6.3, "knowledge_who_knows": 14.3, "perspectives_differ": -8.6, "reality_vs_belief": -5.7, "sally_anne_belief": -8.3, "sally_anne_reality": 13.7, "sally_anne_search": -21.4, "second_order": -9.4, "two_rooms": 0.6, "unexpected_contents": 30.3} |
| D_noise - A | +5.9 | [-2.4, +15.5] | {"knowledge_belief": 14.6, "knowledge_who_knows": 12.6, "perspectives_differ": -10.3, "reality_vs_belief": -1.7, "sally_anne_belief": 1.4, "sally_anne_reality": 14.9, "sally_anne_search": -14.3, "second_order": 3.7, "two_rooms": -0.0, "unexpected_contents": 38.6} |
| D_shuffled - A | +7.0 | [-2.8, +17.7] | {"knowledge_belief": 17.7, "knowledge_who_knows": 13.4, "perspectives_differ": -14.3, "reality_vs_belief": -6.9, "sally_anne_belief": 1.7, "sally_anne_reality": 18.3, "sally_anne_search": -15.7, "second_order": 8.9, "two_rooms": 4.9, "unexpected_contents": 42.0} |
| B_percept - D_mismatch | +13.8 | [+8.5, +20.9] | {"knowledge_belief": 12.3, "knowledge_who_knows": 3.1, "perspectives_differ": 11.4, "reality_vs_belief": 12.3, "sally_anne_belief": 18.6, "sally_anne_reality": 10.3, "sally_anne_search": 4.3, "second_order": 42.3, "two_rooms": 9.1, "unexpected_contents": 14.3} |
| B_percept - D_noise | +9.0 | [+4.7, +14.3] | {"knowledge_belief": 4.0, "knowledge_who_knows": 4.9, "perspectives_differ": 13.1, "reality_vs_belief": 8.3, "sally_anne_belief": 8.9, "sally_anne_reality": 9.1, "sally_anne_search": -2.9, "second_order": 29.1, "two_rooms": 9.7, "unexpected_contents": 6.0} |
| B_percept - D_shuffled | +8.0 | [+3.7, +12.8] | {"knowledge_belief": 0.9, "knowledge_who_knows": 4.0, "perspectives_differ": 17.1, "reality_vs_belief": 13.4, "sally_anne_belief": 8.6, "sally_anne_reality": 5.7, "sally_anne_search": -1.4, "second_order": 24.0, "two_rooms": 4.9, "unexpected_contents": 2.6} |
