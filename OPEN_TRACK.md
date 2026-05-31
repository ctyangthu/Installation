# Open Track Specification

## Skill Summary

`nl2regex-ctyangthu` generates a Python-compatible regular expression from a natural language pattern description and verifies it deterministically against supplied positive and negative test cases.

## Skill Name & Directory

- **Skill Name:** `nl2regex-ctyangthu`
- **Directory:** `skills/nl2regex-ctyangthu/`

## Invocation Method

```bash
hermes chat --toolsets skills -q '/nl2regex-ctyangthu {"task_id": "t1", "description": "Match valid US phone numbers in the format (XXX) XXX-XXXX where X is a digit", "test_cases": [{"text": "(555) 123-4567", "should_match": true}, {"text": "5551234567", "should_match": false}, {"text": "(800) 000-0000", "should_match": true}]}'
```

**Input JSON Schema:**
```json
{
  "task_id": "string",
  "description": "string — natural language description of the pattern to match",
  "test_cases": [
    {"text": "string", "should_match": "boolean"}
  ]
}
```

**Output JSON Schema:**
```json
{
  "task_id": "string",
  "pattern": "string — the generated Python re-compatible regex",
  "accuracy": "number — fraction of test cases correctly classified [0.0, 1.0]",
  "passed": "integer — number of correct classifications",
  "total": "integer — total number of test cases",
  "rationale": "string — explanation of pattern design and generalisation",
  "confidence": "number [0.0, 1.0]"
}
```

## Verifiable Scenarios

**Metric:** `accuracy = passed / total` on the provided `test_cases`. Ground truth is the deterministic `re.search(pattern, text)` result for each `(text, should_match)` pair.

**Evaluator:** `scripts/verify_regex.py` — receives `{"pattern": "...", "test_cases": [...]}` via stdin and deterministically runs Python's `re` module against each case. The grader invokes this script independently on the `pattern` field of the skill output; a lookup table or hardcoded answer cannot anticipate arbitrary staff input perturbations (different texts, modified descriptions).

### Scenario 1: Email Address Validation

```json
{
  "task_id": "open-dev-1",
  "description": "Match simple email addresses with format user@domain.tld where tld is 2 to 4 lowercase letters",
  "test_cases": [
    {"text": "alice@example.com", "should_match": true},
    {"text": "bob.jones@university.edu", "should_match": true},
    {"text": "x@y.io", "should_match": true},
    {"text": "invalid-email", "should_match": false},
    {"text": "@nodomain.com", "should_match": false},
    {"text": "user@domain.toolongtld", "should_match": false}
  ]
}
```

Expected: `accuracy = 1.0`
Verification command:
```bash
echo '{"pattern": "<generated>", "test_cases": [...]}' | python skills/nl2regex-ctyangthu/scripts/verify_regex.py
```

### Scenario 2: ISO 8601 Date

```json
{
  "task_id": "open-dev-2",
  "description": "Match dates in ISO 8601 format YYYY-MM-DD where year is exactly 4 digits, month is 01 through 12, and day is 01 through 31",
  "test_cases": [
    {"text": "2026-05-31", "should_match": true},
    {"text": "2000-01-01", "should_match": true},
    {"text": "1999-12-31", "should_match": true},
    {"text": "26-5-31", "should_match": false},
    {"text": "2026-13-01", "should_match": false},
    {"text": "not-a-date", "should_match": false}
  ]
}
```

Expected: `accuracy = 1.0`

### Scenario 3: CSS Hex Colour Code

```json
{
  "task_id": "open-dev-3",
  "description": "Match CSS hexadecimal colour codes: a hash sign followed by exactly 3 or 6 hexadecimal digits (0-9 and A-F, case-insensitive)",
  "test_cases": [
    {"text": "#FF5733", "should_match": true},
    {"text": "#abc", "should_match": true},
    {"text": "#1A2B3C", "should_match": true},
    {"text": "#GGGGGG", "should_match": false},
    {"text": "FF5733", "should_match": false},
    {"text": "#12345", "should_match": false}
  ]
}
```

Expected: `accuracy = 1.0`

## Failure Modes

1. **Over-broad pattern (false positives):** The LLM may generate `.*` or a similarly permissive pattern that matches everything, passing all positive cases but failing all negative cases. This arises from the LLM prioritising recall over precision. MAST category: *Output constraint violation — constraint omission*.

2. **Test-set overfitting (false negatives on unseen inputs):** The LLM may enumerate the exact test strings using alternation (e.g., `alice@example\.com|bob\.jones@university\.edu`) rather than producing a general pattern. Such a pattern passes the provided cases but fails staff-injected perturbations. MAST category: *Hallucination — memorisation / hardcoded response*.

3. **Invalid regex syntax:** Unbalanced parentheses, unsupported escape sequences, or catastrophic backtracking constructs cause `verify_regex.py` to return `{"valid": false}`, producing `accuracy = 0.0`. MAST category: *Tool / action failure — syntactic error in tool input*.

## Interaction Partners

- **`scripts/verify_regex.py` (own subagent tool call):** The Hermes agent calls this script deterministically to evaluate each candidate pattern before committing. This implements the "deterministic shell wrapping probabilistic core" principle: the LLM generates candidates (probabilistic), the script evaluates them (deterministic).
- **`skills/text2sql-ctyangthu` (peer skill — Basic Track):** Both skills share the design pattern of a deterministic validator script (`validate_sql.py` / `verify_regex.py`) that the LLM calls within its reasoning loop to self-correct before emitting the final JSON.

## Token Budget Estimate

**Estimated tokens per scenario:** ~800–1,200 input tokens + ~300–600 output tokens ≈ **1,100–1,800 tokens per scenario total**.

The description and test cases are short (~100–400 tokens). The LLM generates a pattern and rationale (~150–300 tokens). The `verify_regex.py` result is compact (~100–200 tokens). If one re-verification round is needed, double these figures — still well under 50k tokens. No special justification required.
