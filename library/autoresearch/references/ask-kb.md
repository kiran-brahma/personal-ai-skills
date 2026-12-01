# Ask-kb routing benchmark

Run from the library checkout with Python 3 and a signed-in Codex CLI that supports structured output. Each case uses a fresh, read-only Codex session in a temporary directory. It sends the candidate router, the catalogue, and a synthetic request to the configured model. Use the same model and CLI for comparable runs.

```bash
python3 library/autoresearch/scripts/ask_kb_benchmark.py --split tune
python3 library/autoresearch/scripts/ask_kb_benchmark.py --split tune --skill /tmp/candidate/SKILL.md
python3 library/autoresearch/scripts/ask_kb_benchmark.py --split holdout --skill /tmp/candidate/SKILL.md
```

Pass `--model MODEL` for repeatable comparisons and `--case CASE_ID` for a single smoke check. Pass the original snapshot with `--skill` to compare it with the selected candidate on the holdout split. Run holdout only after selecting the candidate. Keep the checked-in holdout prompts out of the tuning context. If they have already informed an edit, use fresh cases before claiming independent confirmation.

The runner compares the action, themes, full set of menu options, and recommendation or selected skill where the case specifies one. It emits `METRIC pass_rate=<fraction>`. Any premature load or failed case marked as a gate exits 1. An operational error exits 2 without scoring the partial run. An exit of 0 means the run finished with all gates passing. Use the pass rate to compare ordinary failures.

This measures the first routing decision in a simulation. The model reports what it would do with the supplied instruction and catalogue. Actual tool reads, choices in later turns, and workflow execution require separate checks. See the [routing evaluation cases](../../../evals/skill-routing.md) for those checks.
