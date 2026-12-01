---
name: autoresearch
description: "Run bounded experiments to improve a named skill against a fixed benchmark. Use when asked to autoresearch or benchmark and tune a skill."
disable-model-invocation: true
---

# Autoresearch

Run this workflow when the user asks to experiment on a specific skill. Deliver the best supported candidate, the measured comparison with the original, and a record of every attempt.

## Set up the experiment

1. Name the target `SKILL.md`, the behavior to improve, the benchmark command, and any correctness gates. Establish a finite trial and time budget. If the user names a target and leaves the budget open, start with three candidate trials and a 30-minute limit.
2. Snapshot the original skill. Work on copies in a separate directory, retaining the same relative layout when references matter. Fix the benchmark prompts, scorer, catalogue or supporting files, model, and run settings for every candidate. Keep evaluation inputs outside the edit scope.
3. Score the original at least twice on the tuning cases. Record the scores and failure details before editing. Set a minimum gain above the observed variation. If operational errors or noise make that gain hard to measure, fix the benchmark before experimenting.

For Ask-kb, use the bundled [routing benchmark](references/ask-kb.md). For another skill, use or build a benchmark that scores observable behavior and covers its authorization and scope boundaries.

When the original already meets the target, verify it on the holdout and report the result without trying edits.

## Run and record each trial

1. Explain one observed failure and make one targeted instruction change to a copy of the best candidate. Keep the name, description, and invocation metadata fixed unless the experiment explicitly targets discovery.
2. Run the same tuning benchmark. Keep the candidate only if it clears the minimum gain over the current best and every correctness gate passes. Repeat a close or noisy comparison before keeping it. For an operational failure, record the error and distinguish it from a behavior failure.
3. Log the hypothesis, diff, score, gate results, and keep or discard decision. Start the next trial from the best supported candidate. Stop at the budget, a verified target, or a blocker that prevents a valid comparison.

## Confirm and deliver

Compare the original and the selected candidate on held-out cases once selection is over. If the candidate fails a gate or regresses there, report the result and retain the original. Use fresh holdout cases for another round influenced by that result. If no independent cases are available, label the result as tuning evidence.

Show the score comparison, trial log, and winning diff or explain why no edit won. Apply a winning edit only when the user authorized changes to the target and its current contents still match the snapshot. Follow its repository's validation and adoption rules.
