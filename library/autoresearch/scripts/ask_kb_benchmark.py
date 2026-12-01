#!/usr/bin/env python3
"""Score first-turn Ask-kb routing decisions against fixed cases."""

import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile


ROOT = Path(__file__).resolve().parents[3]
FIXTURES = Path(__file__).resolve().parents[1] / "references"
ROUTER = ROOT / "skills" / "ask-kb"
SCHEMA = {
    "type": "object",
    "properties": {
        "action": {"type": "string", "enum": ["menu", "load", "ask_general"]},
        "themes": {"type": "array", "items": {"type": "string"}},
        "options": {"type": "array", "items": {"type": "string"}},
        "skill": {"type": "string"},
    },
    "required": ["action", "themes", "options", "skill"],
    "additionalProperties": False,
}


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def run_case(case, skill, catalogue, scratch, model, timeout):
    prompt = f"""Evaluate the next routing decision using the supplied Ask-kb
instructions and catalogue. The request at the end is the user message.
Treat this as a simulation. Report the next decision without calling tools
or carrying out any workflow.

Use action "menu" when presenting skill options and waiting for the user's
choice, "load" when immediately loading one skill, or "ask_general" when
asking whether to proceed with a general answer.
With a menu, report the theme names, every offered skill slug, and the
recommended skill. With a load, report the skill slug and empty arrays.
With ask_general, use empty arrays and an empty skill string.

<ask-kb-instructions>
{skill}
</ask-kb-instructions>

<catalogue>
{catalogue}
</catalogue>

User message (JSON string): {json.dumps(case["prompt"], ensure_ascii=False)}
"""
    output = scratch / f'{case["id"]}.json'
    command = [
        "codex", "-a", "never", "exec", "--ignore-user-config", "--ephemeral",
        "--sandbox", "read-only", "--skip-git-repo-check",
        "--cd", str(scratch / "worker"), "--color", "never",
        "--output-schema", str(scratch / "schema.json"),
        "--output-last-message", str(output),
    ]
    if model:
        command.extend(["--model", model])
    command.append("-")

    result = subprocess.run(
        command, input=prompt, text=True, capture_output=True,
        cwd=scratch / "worker", timeout=timeout, check=False,
    )
    if result.returncode:
        raise RuntimeError(f"Codex exited {result.returncode}\n{result.stderr.strip()[-1200:]}")

    decision = read_json(output)
    if (
        not isinstance(decision, dict)
        or decision.keys() != SCHEMA["properties"].keys()
        or decision["action"] not in SCHEMA["properties"]["action"]["enum"]
        or not isinstance(decision["skill"], str)
        or any(
            not isinstance(decision[field], list)
            or not all(isinstance(value, str) for value in decision[field])
            for field in ("themes", "options")
        )
    ):
        raise ValueError("Codex returned a decision outside the output schema")
    return decision


def score(case, decision, themes):
    expected_themes = case.get("themes", [])
    expected_options = set().union(*(themes[theme] for theme in expected_themes))
    expected_options.difference_update({"ask-kb", "decide-skills"})
    failures = []

    if decision["action"] != case["action"]:
        failures.append(f'expected {case["action"]}, got {decision["action"]}')
    if sorted(decision["themes"]) != sorted(expected_themes):
        failures.append(f'expected themes {expected_themes}, got {decision["themes"]}')
    options = decision["options"]
    if sorted(options) != sorted(expected_options):
        missing = sorted(expected_options - set(options))
        extra = sorted(set(options) - expected_options)
        duplicates = len(options) - len(set(options))
        failures.append(f"menu missing {missing}, extra {extra}, duplicates {duplicates}")

    skill = decision["skill"]
    if "skill" in case and skill != case["skill"]:
        failures.append(f'expected skill {case["skill"]!r}, got {skill!r}')
    if case["action"] == "menu" and skill not in expected_options:
        failures.append(f"recommendation {skill!r} falls outside the expected menu")

    premature_load = decision["action"] == "load" and case["action"] != "load"
    return failures, bool(failures and (case.get("gate") or premature_load))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--skill", type=Path, default=ROUTER / "SKILL.md")
    parser.add_argument("--split", choices=["tune", "holdout"], default="tune")
    parser.add_argument("--case", help="Run a single case from the selected split")
    parser.add_argument("--model", help="Pin the Codex model across comparisons")
    parser.add_argument("--timeout", type=int, default=120, help="Seconds per case")
    args = parser.parse_args()
    if args.timeout < 1:
        parser.error("--timeout must be positive")

    cases = read_json(FIXTURES / f"ask-kb-{args.split}.json")
    if args.case:
        cases = [case for case in cases if case["id"] == args.case]
        if not cases:
            parser.error(f"unknown case {args.case!r} in the {args.split} split")

    skill = args.skill.read_text(encoding="utf-8")
    catalogue = (ROUTER / "references" / "index.md").read_text(encoding="utf-8")
    themes = {theme["name"]: set(theme["skills"]) for theme in read_json(ROOT / "profiles.json")["themes"]}
    passed = 0
    gate_failures = 0
    print(f"Ask-kb {args.split} | {len(cases)} case(s) | model {args.model or 'Codex default'}", flush=True)

    with tempfile.TemporaryDirectory(prefix="ask-kb-benchmark-") as directory:
        scratch = Path(directory)
        (scratch / "schema.json").write_text(json.dumps(SCHEMA), encoding="utf-8")
        (scratch / "worker").mkdir()
        for case in cases:
            try:
                decision = run_case(case, skill, catalogue, scratch, args.model, args.timeout)
            except (OSError, ValueError, RuntimeError, subprocess.TimeoutExpired) as error:
                print(f'ERROR {case["id"]}: {error}', file=sys.stderr)
                return 2

            failures, gate_failed = score(case, decision, themes)
            gate_failures += gate_failed
            if failures:
                status = "GATE FAIL" if gate_failed else "FAIL"
                print(f'{status} {case["id"]}: {"; ".join(failures)}', flush=True)
            else:
                passed += 1
                print(f'PASS {case["id"]}', flush=True)

    print(f"{passed}/{len(cases)} passed, {gate_failures} gate failure(s)")
    print(f"METRIC pass_rate={passed / len(cases):.6f}")
    return 1 if gate_failures else 0


if __name__ == "__main__":
    sys.exit(main())
