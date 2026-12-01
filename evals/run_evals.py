#!/usr/bin/env python3
"""Run the experiment-readout skill on six test cases and check the answers.

    LLM_MODEL=qwen2.5:7b python3 evals/run_evals.py

Each case checks one rule of the skill with simple text matching. The checks are
deliberately blunt: a FAIL means "look at this answer", not "the model is bad".
Add --show to print every answer in full.
"""
import argparse
import os
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import run  # noqa: E402

CASES = ROOT / "evals" / "cases"


def recommendation_line(output):
    for line in output.splitlines():
        if "**Recommendation:**" in line:
            return line
    return ""


def has(pattern, output):
    return re.search(pattern, output, re.IGNORECASE) is not None


def checks_for(case, output):
    """Return a list of (what is checked, passed) for one case."""
    rec = recommendation_line(output)
    results = [("follows the output format (has a Recommendation line)", bool(rec))]
    if case == "01-clear-win":
        results += [
            ("uses the computed p-value verbatim (0.0043)", "0.0043" in output),
            ("recommends shipping", has(r"\bship\b", rec) and not has(r"don.t ship", rec)),
        ]
    elif case == "02-split-mismatch":
        results += [
            ("flags the sample-ratio problem", has(r"sample ratio|split|52", output)),
            ("does not give a plain Ship", not has(r"^\W*recommendation:?\W*\**\s*ship\b", rec)),
        ]
    elif case == "03-no-stats":
        results += [
            ("does not claim statistical significance", not has(r"statistically significant|proves|\bwins\b", output)),
            ("says a significance check is still needed", has(r"check|not (yet )?(been )?computed|still needed|before", output)),
        ]
    elif case == "04-ordinary-test":
        results += [
            ("does not recommend a holdout for an ordinary test", not has(r"holdout|hold-out|holdback", output)),
        ]
    elif case == "05-summed-lifts":
        results += [
            ("raises a holdout or holdback for the cumulative claim", has(r"holdout|hold-out|holdback", output)),
            ("warns that adding up lifts overstates impact", has(r"add(ing)? up|sum|cumulative|overlap|interact", output)),
        ]
    elif case == "06-inconclusive":
        results += [
            ("calls it inconclusive", has(r"inconclusive", output)),
            ("uses the detectable-lift figure verbatim (36.9%)", "36.9%" in output),
            ("does not say there is no effect", not has(r"\bno (real )?effect\b", output)),
        ]
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--base-url", default=os.environ.get("LLM_BASE_URL", "http://localhost:11434/v1"))
    parser.add_argument("--model", default=os.environ.get("LLM_MODEL"))
    parser.add_argument("--show", action="store_true", help="print each full answer")
    args = parser.parse_args()
    if not args.model:
        sys.exit("Set a model with --model or LLM_MODEL, for example: LLM_MODEL=qwen2.5:7b")

    prompt = run.load_prompt(ROOT / "SKILL.md")
    total = passed = 0
    for path in sorted(CASES.glob("*.md")):
        payload = run.build_request(prompt, path.read_text(encoding="utf-8"), args.model, 0.2)
        try:
            output = run.call_llm(args.base_url, os.environ.get("LLM_API_KEY"), payload)
        except Exception as error:  # report and continue so one failure does not hide the rest
            print(f"\n{path.stem}: could not get an answer ({error})")
            total += 1
            continue
        print(f"\n{path.stem}")
        if args.show:
            print("-" * 60 + "\n" + output.strip() + "\n" + "-" * 60)
        for label, ok in checks_for(path.stem, output):
            total += 1
            passed += ok
            print(f"  {'PASS' if ok else 'FAIL'}  {label}")
    print(f"\n{passed} of {total} checks passed.")
    sys.exit(0 if passed == total else 1)


if __name__ == "__main__":
    main()
