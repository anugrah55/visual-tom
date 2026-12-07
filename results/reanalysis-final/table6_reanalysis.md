# Table 6 re-analysis from the authors' saved responses

gpt-4.1-mini run used: original; grader: final

Responses cut off at max_tokens=200 (finish_reason=length): {"claude-sonnet-4|A": 312, "claude-sonnet-4|B_auto": 410, "claude-sonnet-4|B_percept": 8, "claude-sonnet-4|D_mismatch": 222, "claude-sonnet-4|D_noise": 221, "claude-sonnet-4|D_shuffled": 331, "gemini-2.5-pro-preview|A": 71, "gemini-2.5-pro-preview|B_auto": 72, "gemini-2.5-pro-preview|B_full": 60, "gemini-2.5-pro-preview|B_percept": 69, "gemini-2.5-pro-preview|C": 54, "gemini-2.5-pro-preview|D_mismatch": 202, "gemini-2.5-pro-preview|D_noise": 204, "gemini-2.5-pro-preview|D_shuffled": 193, "llama-4-maverick|A": 240, "llama-4-maverick|B_auto": 96, "llama-4-maverick|B_full": 13, "llama-4-maverick|B_percept": 30, "llama-4-maverick|C": 34, "llama-4-maverick|D_mismatch": 47, "llama-4-maverick|D_noise": 179, "llama-4-maverick|D_shuffled": 170, "ministral-8b-2512|B_auto": 1, "ministral-8b-2512|D_mismatch": 1, "ministral-8b-2512|D_noise": 2, "ministral-8b-2512|D_shuffled": 9}
Duplicate records (model, source) skipped/overridden: {"gpt-4.1-mini|smalltier": 4000}
Responses that are API errors: {"qwen-2.5-vl-72b-instruct|D_mismatch": 2}
Stored label != paper grader re-grade: {}

| Model | A | B_percept | D_mismatch | D_noise | D_shuffled | B_full | C |
|---|---|---|---|---|---|---|---|
| gpt-4o-2024-11-20 | 76.4 | 90.2 | 87.4 | 88.6 | 89.6 | 99.2 | 91.6 |
| gemini-2.5-pro-preview | 67.2 | 84.0 | 42.0 | 49.8 | 54.2 | 88.0 | 89.2 |
| claude-sonnet-4 | 30.8 | 96.4 | 48.8 | 54.8 | 33.0 | 100.0 | 100.0 |
| qwen-2.5-vl-72b-instruct | 79.2 | 90.0 | 83.0 | 87.6 | 87.2 | 100.0 | 99.4 |
| llama-4-maverick | 46.2 | 79.6 | 77.4 | 53.4 | 60.4 | 97.4 | 93.2 |
| gpt-4.1-mini | 70.2 | 80.2 | 72.6 | 79.6 | 79.0 | 100.0 | 94.8 |
| ministral-8b-2512 | 53.6 | 88.4 | 73.0 | 80.6 | 85.0 | 97.4 | 87.0 |
| **mean (7 models)** | 60.5 | 87.0 | 69.2 | 70.6 | 69.8 | 97.4 | 93.6 |

## Paired McNemar vs A (pooled over models x probes)

| Condition | n pairs | A wrong->right | A right->wrong | chi2 | p |
|---|---|---|---|---|---|
| B_percept | 3500 | 1112 | 186 | 660.6 | 1.1e-145 |
| D_mismatch | 3500 | 763 | 460 | 75.1 | 4.5e-18 |
| D_noise | 3500 | 795 | 441 | 101.4 | 7.6e-24 |
| D_shuffled | 3500 | 766 | 442 | 86.9 | 1.1e-20 |
| B_full | 3500 | 1321 | 29 | 1236.5 | 7.2e-271 |
| C | 3500 | 1215 | 57 | 1054.2 | 2.9e-231 |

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
| knowledge_belief | left | 58.0 | 89.7 | 68.9 | 99.1 |
| knowledge_who_knows | stayed | 62.9 | 97.7 | 90.6 | 92.0 |
| perspectives_differ | different | 86.0 | 98.0 | 85.1 | 100.0 |
| reality_vs_belief | actually right belief left | 54.0 | 67.4 | 56.3 | 77.4 |
| sally_anne_belief | left | 61.1 | 94.0 | 65.1 | 100.0 |
| sally_anne_reality | right | 71.4 | 98.9 | 87.1 | 100.0 |
| sally_anne_search | left | 59.1 | 62.3 | 51.7 | 99.4 |
| second_order | yes | 64.6 | 98.0 | 56.0 | 90.6 |
| two_rooms | right | 35.7 | 64.0 | 48.3 | 78.6 |
| unexpected_contents | round objects | 52.3 | 99.7 | 82.6 | 98.9 |

## Gains with template-clustered 95% CIs (bootstrap over the 10 Stage 3 templates)

| Contrast | gain (pp) | 95% CI | per-template gains |
|---|---|---|---|
| B_percept - A | +26.5 | [+18.5, +33.9] | {"knowledge_belief": 31.7, "knowledge_who_knows": 34.9, "perspectives_differ": 12.0, "reality_vs_belief": 13.4, "sally_anne_belief": 32.9, "sally_anne_reality": 27.4, "sally_anne_search": 3.1, "second_order": 33.4, "two_rooms": 28.3, "unexpected_contents": 47.4} |
| D_mismatch - A | +8.7 | [+1.2, +16.8] | {"knowledge_belief": 10.9, "knowledge_who_knows": 27.7, "perspectives_differ": -0.9, "reality_vs_belief": 2.3, "sally_anne_belief": 4.0, "sally_anne_reality": 15.7, "sally_anne_search": -7.4, "second_order": -8.6, "two_rooms": 12.6, "unexpected_contents": 30.3} |
| D_noise - A | +10.1 | [+3.2, +18.1] | {"knowledge_belief": 16.3, "knowledge_who_knows": 18.3, "perspectives_differ": -4.3, "reality_vs_belief": -1.7, "sally_anne_belief": 9.4, "sally_anne_reality": 14.6, "sally_anne_search": -3.4, "second_order": 8.0, "two_rooms": 6.3, "unexpected_contents": 37.7} |
| D_shuffled - A | +9.3 | [+0.1, +19.5] | {"knowledge_belief": 18.3, "knowledge_who_knows": 13.4, "perspectives_differ": -6.3, "reality_vs_belief": -7.4, "sally_anne_belief": 6.0, "sally_anne_reality": 20.3, "sally_anne_search": -12.9, "second_order": 10.6, "two_rooms": 6.6, "unexpected_contents": 44.0} |
| B_percept - D_mismatch | +17.8 | [+12.3, +24.4] | {"knowledge_belief": 20.9, "knowledge_who_knows": 7.1, "perspectives_differ": 12.9, "reality_vs_belief": 11.1, "sally_anne_belief": 28.9, "sally_anne_reality": 11.7, "sally_anne_search": 10.6, "second_order": 42.0, "two_rooms": 15.7, "unexpected_contents": 17.1} |
| B_percept - D_noise | +16.3 | [+12.9, +19.8] | {"knowledge_belief": 15.4, "knowledge_who_knows": 16.6, "perspectives_differ": 16.3, "reality_vs_belief": 15.1, "sally_anne_belief": 23.4, "sally_anne_reality": 12.9, "sally_anne_search": 6.6, "second_order": 25.4, "two_rooms": 22.0, "unexpected_contents": 9.7} |
| B_percept - D_shuffled | +17.2 | [+12.7, +21.2] | {"knowledge_belief": 13.4, "knowledge_who_knows": 21.4, "perspectives_differ": 18.3, "reality_vs_belief": 20.9, "sally_anne_belief": 26.9, "sally_anne_reality": 7.1, "sally_anne_search": 16.0, "second_order": 22.9, "two_rooms": 21.7, "unexpected_contents": 3.4} |
