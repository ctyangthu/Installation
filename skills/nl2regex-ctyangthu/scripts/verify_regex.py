#!/usr/bin/env python3
"""
Verifies a regex pattern against a list of test cases and reports accuracy.
Input (stdin): JSON with keys "pattern" (str) and "test_cases" (list of
  {"text": str, "should_match": bool}).
Output (stdout): JSON with validity flag, accuracy, pass/fail counts, and
  per-case results.
"""
import sys
import json
import re


def verify(pattern: str, test_cases: list) -> dict:
    try:
        compiled = re.compile(pattern)
    except re.error as exc:
        return {
            "valid": False,
            "error": str(exc),
            "pattern": pattern,
            "accuracy": 0.0,
            "passed": 0,
            "total": len(test_cases),
            "results": [],
        }

    results = []
    correct = 0
    for case in test_cases:
        text = case.get("text", "")
        expected = bool(case.get("should_match", True))
        matched = bool(compiled.search(text))
        ok = matched == expected
        if ok:
            correct += 1
        results.append({
            "text": text,
            "expected": expected,
            "matched": matched,
            "correct": ok,
        })

    total = len(test_cases)
    accuracy = round(correct / total, 4) if total > 0 else 0.0

    return {
        "valid": True,
        "pattern": pattern,
        "accuracy": accuracy,
        "passed": correct,
        "total": total,
        "results": results,
    }


if __name__ == "__main__":
    if len(sys.argv) > 1:
        with open(sys.argv[1]) as fh:
            data = json.load(fh)
    else:
        data = json.loads(sys.stdin.read())

    out = verify(data.get("pattern", ""), data.get("test_cases", []))
    print(json.dumps(out, indent=2))
