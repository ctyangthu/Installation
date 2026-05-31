#!/usr/bin/env python3
"""
Local development-set evaluation helper.

Usage:
    python run_dev.py --track basic        # validate SQL outputs for Basic track dev set
    python run_dev.py --track open         # verify regex outputs for Open track dev set
    python run_dev.py --track all          # run both (default)
    python run_dev.py --scripts-only       # just smoke-test the helper scripts
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
SKILLS = BASE / "skills"
DEV = BASE / "dev_set"


# ---------------------------------------------------------------------------
# Script smoke tests
# ---------------------------------------------------------------------------

def smoke_test_validate_sql() -> bool:
    script = SKILLS / "text2sql-ctyangthu" / "scripts" / "validate_sql.py"
    cases = [
        ('{"sql": "SELECT * FROM t"}', True),
        ('{"sql": "DELETE FROM t"}', False),
        ('{"sql": "SELECT * FROM (SELECT * FROM (SELECT * FROM (SELECT 1)))"}', False),
    ]
    ok = True
    for inp, expect_valid in cases:
        result = subprocess.run(
            [sys.executable, str(script)],
            input=inp, capture_output=True, text=True
        )
        out = json.loads(result.stdout)
        passed = out["valid"] == expect_valid
        status = "PASS" if passed else "FAIL"
        if not passed:
            ok = False
        print(f"  [{status}] validate_sql: {inp[:50]} → valid={out['valid']}")
    return ok


def smoke_test_run_query() -> bool:
    script = SKILLS / "text2sql-ctyangthu" / "scripts" / "run_query.py"
    inp = json.dumps({
        "schema": "CREATE TABLE t (id INTEGER, val TEXT);",
        "sql": "SELECT id, val FROM t"
    })
    result = subprocess.run(
        [sys.executable, str(script)],
        input=inp, capture_output=True, text=True
    )
    out = json.loads(result.stdout)
    passed = out["success"] and out["columns"] == ["id", "val"]
    print(f"  [{'PASS' if passed else 'FAIL'}] run_query: columns={out.get('columns')}")
    return passed


def smoke_test_code_analyzer() -> bool:
    script = SKILLS / "bug-hunter-ctyangthu" / "scripts" / "code_analyzer.py"
    source = "def add(a, b):\n    return a + b\n"
    result = subprocess.run(
        [sys.executable, str(script)],
        input=source, capture_output=True, text=True
    )
    out = json.loads(result.stdout)
    passed = out["syntax_valid"] and len(out["functions"]) == 1
    print(f"  [{'PASS' if passed else 'FAIL'}] code_analyzer: functions={out.get('functions')}")
    return passed


def smoke_test_verify_regex() -> bool:
    script = SKILLS / "nl2regex-ctyangthu" / "scripts" / "verify_regex.py"
    inp = json.dumps({
        "pattern": r"\d{4}-\d{2}-\d{2}",
        "test_cases": [
            {"text": "2026-05-31", "should_match": True},
            {"text": "not-a-date", "should_match": False},
        ]
    })
    result = subprocess.run(
        [sys.executable, str(script)],
        input=inp, capture_output=True, text=True
    )
    out = json.loads(result.stdout)
    passed = out["valid"] and out["accuracy"] == 1.0
    print(f"  [{'PASS' if passed else 'FAIL'}] verify_regex: accuracy={out.get('accuracy')}")
    return passed


# ---------------------------------------------------------------------------
# Dev set validation helpers
# ---------------------------------------------------------------------------

def validate_basic_dev_set() -> None:
    dev_file = DEV / "basic_dev.json"
    if not dev_file.exists():
        print("[SKIP] dev_set/basic_dev.json not found")
        return

    script = SKILLS / "text2sql-ctyangthu" / "scripts" / "validate_sql.py"
    examples = json.loads(dev_file.read_text())
    print(f"\nBasic Track dev set — {len(examples)} examples")
    passed = failed = 0
    for ex in examples:
        sql = ex.get("expected_sql", "")
        inp = json.dumps({"sql": sql})
        result = subprocess.run(
            [sys.executable, str(script)],
            input=inp, capture_output=True, text=True
        )
        out = json.loads(result.stdout)
        if out["valid"]:
            passed += 1
            print(f"  [PASS] {ex['task_id']}: {sql[:60]}")
        else:
            failed += 1
            print(f"  [FAIL] {ex['task_id']}: {out['error']} — {sql[:60]}")
    print(f"  Result: {passed}/{len(examples)} expected SQL strings pass validation")


def validate_open_dev_set() -> None:
    dev_file = DEV / "open_dev.json"
    if not dev_file.exists():
        print("[SKIP] dev_set/open_dev.json not found")
        return

    script = SKILLS / "nl2regex-ctyangthu" / "scripts" / "verify_regex.py"
    examples = json.loads(dev_file.read_text())
    print(f"\nOpen Track dev set — {len(examples)} scenarios")
    for ex in examples:
        hint = ex.get("expected_pattern_hint", "")
        if not hint:
            print(f"  [SKIP] {ex['task_id']}: no expected_pattern_hint")
            continue
        inp = json.dumps({"pattern": hint, "test_cases": ex["test_cases"]})
        result = subprocess.run(
            [sys.executable, str(script)],
            input=inp, capture_output=True, text=True
        )
        out = json.loads(result.stdout)
        status = "PASS" if out.get("accuracy", 0) == 1.0 else "FAIL"
        print(f"  [{status}] {ex['task_id']}: accuracy={out.get('accuracy')} pattern={hint[:50]}")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> None:
    parser = argparse.ArgumentParser(description="Dev set evaluation runner")
    parser.add_argument("--track", choices=["basic", "open", "all"], default="all")
    parser.add_argument("--scripts-only", action="store_true",
                        help="Only smoke-test helper scripts")
    args = parser.parse_args()

    print("=== Script smoke tests ===")
    results = [
        smoke_test_validate_sql(),
        smoke_test_run_query(),
        smoke_test_code_analyzer(),
        smoke_test_verify_regex(),
    ]
    all_ok = all(results)
    print(f"Scripts: {'ALL PASS' if all_ok else 'SOME FAILED'}\n")

    if args.scripts_only:
        sys.exit(0 if all_ok else 1)

    if args.track in ("basic", "all"):
        validate_basic_dev_set()
    if args.track in ("open", "all"):
        validate_open_dev_set()

    print("\nTo invoke skills via Hermes:")
    print("  hermes chat --toolsets skills -q '/text2sql-ctyangthu {\"task_id\":\"t1\",\"question\":\"...\",\"db_schema\":\"...\",\"dialect\":\"sqlite\"}'")
    print("  hermes chat --toolsets skills -q '/bug-hunter-ctyangthu {\"task_id\":\"t1\",\"code\":\"...\",\"task_description\":\"...\"}'")
    print("  hermes chat --toolsets skills -q '/nl2regex-ctyangthu {\"task_id\":\"t1\",\"description\":\"...\",\"test_cases\":[]}'")


if __name__ == "__main__":
    main()
