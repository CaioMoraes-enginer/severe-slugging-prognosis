---
name: aprender-com-erros
description: Process to LEARN FROM MISTAKES throughout Caio Moraes's Severe Slugging thesis — from code to methodology. Use ALWAYS when a mistake happens (bug, exception, strange result, a decision that went wrong, a committee remark) or when you are about to repeat something that already failed. Activate when mentioning: "got an error", "didn't work", "broke", "traceback", "why did it fail", "we already tried this", "don't repeat", "lesson learned", or before running new experiments/code. Works together with the error-memory file and complements [tcc-slugging](../tcc-slugging/SKILL.md) (technical pitfalls) and [armadilhas_comuns](../tcc-slugging/references/armadilhas_comuns.md).
---

# Learning from mistakes — protocol

Goal: turn every mistake into an **asset** (a rule that prevents repeating it), instead of just fixing and moving on. Applies to code, data, methodology, and writing mistakes.

## When a mistake happens — the 5 steps

1. **Stop and name the mistake.** Describe in one sentence what went wrong (the exact message, the unexpected behavior, or the remark received). Do not start fixing blindly.
2. **Find the root cause (not the symptom).** Ask "why?" until you reach the origin. E.g.: "the plot broke" → "invalid `labels` argument" → "the matplotlib API changed in version 3.11". The root cause is the API change, not the plot.
3. **Fix and verify.** Apply the fix and **confirm** it worked (run again, check the output). Never declare it solved without verifying.
4. **Record it in the error-memory file.** Note in `feedback-erros-a-evitar.md` (memory): the mistake, the root cause, the fix, and the **prevention rule**. This is what prevents repetition in a fresh session.
5. **Generalize the rule.** Turn the specific case into a future-applicable rule. E.g.: "always inspect the real data schema before writing code that depends on column names".

## Error categories to watch

- **Code/environment:** APIs that change across versions, dependencies, paths, encoding. → *pin versions, verify before using.*
- **Data:** assuming a schema/structure that is not the real one, ignoring NaN/frozen values, wrong units. → *inspect the data before coding.*
- **Methodology:** data leakage, wrong split, comparing results without controlling variables (dataset/library version). → *see [armadilhas_comuns](../tcc-slugging/references/armadilhas_comuns.md) and [tcc-bibliografia](../tcc-bibliografia/SKILL.md).*
- **Interpretation:** presenting a number without checking sign/unit/order of magnitude (e.g., a negative lag). → *sanity-check before reporting.*
- **Process:** redoing already-done work, not logging progress, losing context between sessions. → *use the memory and the progress log.*

## Principles

- **A mistake is data; repeating it is waste.** The first mistake teaches; the second costs.
- **Root cause > patch.** Fixing the symptom without understanding the origin invites the mistake back.
- **Always verify.** An unconfirmed fix is not a fix.
- **Writing the mistake down is half the solution.** If it is not recorded, it will be repeated.
- **A committee remark is gold.** Every remark becomes a rule and a revised passage.

## How to apply in practice
When you detect a mistake, follow the 5 steps and **update `feedback-erros-a-evitar.md`** with a new entry. Before running new code/experiments, **re-read the list of mistakes to avoid** — a 30-second check that saves hours.
