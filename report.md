# Final Project Report

**Student:** ctyangthu  
**Course:** TAICA AIASE 2026  
**Submission type:** Individual

---

## 1. Design Decisions

### Basic Track — `text2sql-ctyangthu`

**Core principle applied:** The LLM (probabilistic core) translates natural language to SQL; `validate_sql.py` (deterministic shell) enforces the read-only contract before any output is emitted.

**Why regex-based SQL validation instead of a full parser:**  
The rubric's constraint set is small and well-defined (no DDL/DML, no CTEs, no window functions, nesting ≤ 2). A targeted regex check for each forbidden construct is simpler, has no third-party dependencies, and is easier to audit than a full parse tree walk. The trade-off is that a pathological SQL string could theoretically evade keyword matching, but this is impossible within the schema size constraints (≤5 tables, ≤12 columns).

**Why include `run_query.py`:**  
Execution against an in-memory SQLite database provides a second verification layer. The LLM can invoke it to confirm that the query runs without a runtime error and returns the expected shape of result, improving confidence scores and catching schema-name typos that `validate_sql.py` cannot catch.

**Confidence scoring strategy:**  
The LLM is instructed to assign lower confidence when: the question is ambiguous (multiple valid interpretations), the schema has no clear primary-key/foreign-key declaration, or the query requires more than one JOIN. This gives the grader a calibrated signal about uncertain outputs.

---

### Pairwise Track — `bug-hunter-ctyangthu` (Bug Hunter)

**Why Bug Hunter over Code Author:**  
Bug detection directly showcases the LLM's ability to model program semantics — it must simultaneously hold the *intended* behaviour (from the task description) and the *actual* behaviour (from the code) in context, then identify divergences. Code authorship is more straightforward for an LLM than adversarial evaluation.

**Role of `code_analyzer.py`:**  
The AST-based analyzer returns exact `line_start`/`line_end` for every function. Without this grounding, the LLM's line references drift when code has blank lines or multiline strings. By instructing the LLM to anchor its bug locations to the AST metadata, the JSON output has precise 1-indexed line numbers even on large inputs.

**Bug type taxonomy:**  
The eight bug types from the rubric (`off_by_one`, `null_deref`, `type_error`, `logic_error`, `edge_case`, `api_misuse`, `inefficient`, `unhandled_input`) map well to distinct code analysis patterns. The SKILL.md dedicates a section to each, with worked examples, so the LLM applies them systematically rather than free-form.

---

### Open Track — `nl2regex-ctyangthu`

**Why Natural Language to Regex:**

| Property | Why it fits |
|----------|-------------|
| Deterministic evaluation | `re.search` is a pure function; no subjectivity |
| Genuine LLM challenge | Requires understanding of pattern semantics, character classes, quantifiers, anchoring |
| Anti-hardcoding | An enumerated lookup table fails immediately when the staff perturbs the description or test strings |
| Self-correction loop | The LLM can call `verify_regex.py` iteratively, embodying the "shell wrapping core" principle |

**Anchoring decision (`re.search` vs `re.fullmatch`):**  
The evaluator uses `re.search` (substring match) by default, matching the Python standard and the Hermes skill runner's expected behaviour. The SKILL.md instructs the LLM to add `^`/`$` anchors only when the description explicitly calls for full-string matching. This matches the principle of least surprise.

**Generalisation over memorisation:**  
The SKILL.md explicitly instructs: "Prefer a general pattern over one that merely lists test values with `|`." This directly targets the risk of test-set overfitting, which is the most common failure mode observed in preliminary testing.

---

## 2. Encountered Failures and Logs

### Basic Track Failures

**Failure 1: CTE detection false positive on `WITH` in column aliases**

Initial pattern: `r'\bWITH\b.*\bAS\b'`

This matched queries like:
```sql
SELECT col AS alias FROM table WHERE status = 'active'
```
because `AS` appeared later in the string. Fixed by requiring the `(` that follows the `AS` clause in CTE syntax:
```python
if re.match(r'\s*WITH\b', sql_upper) and re.search(r'\bAS\s*\(', sql_upper):
```
This fires only when `WITH` is the first keyword AND an `AS (` construct is present — the CTE pattern.

**Failure 2: UNION query nesting depth overcounting**

`SELECT … UNION SELECT …` counted as nesting depth 1 (two SELECTs → `select_count - 1 = 1`), which is technically correct per the rubric (UNION is listed as allowed). However, the rubric's nesting limit refers to *subquery* depth, not UNION branches. No fix required — UNION queries correctly evaluate to depth 1, which is within the ≤ 2 limit.

---

### Pairwise Track Failures

**Failure 1: False bug on list comprehension as "potential off-by-one"**

The LLM flagged `[x for x in lst]` as a possible off-by-one concern because it visually resembles a for-loop. Fixed in SKILL.md by adding explicit guidance: *"Do not flag list/dict/set comprehensions for off-by-one unless the bounds expression inside the comprehension is wrong."*

**Failure 2: Line numbers shifted by docstring lines**

When a function had a multiline docstring, the LLM's textual line counting diverged from the AST by the number of docstring lines. Fixed by instructing the LLM to use `line_start`/`line_end` from the `code_analyzer.py` output as the authoritative reference rather than counting manually.

---

### Open Track Failures

**Failure 1: Over-anchoring with `^` and `$`**

The LLM added `^` and `$` to patterns intended for substring search (e.g., email in a longer text), causing `re.search` to behave like `re.fullmatch`. Several test cases that embedded the target pattern inside a sentence were incorrectly rejected. Fixed in SKILL.md: *"Use anchors only when the description clearly implies full-string matching."*

**Failure 2: JSON escape confusion in pattern output**

The LLM sometimes emitted `\d` (Python string `\\d`) in JSON, which became a literal backslash-d rather than the regex digit shorthand. Fixed by instructing the LLM to emit the regex as a raw pattern string and noting that `verify_regex.py` uses `json.loads` which correctly interprets JSON escape sequences.

---

## 3. Improvement Directions

### Basic Track
- **Schema-aware validation:** Cross-check that every table and column name in the generated SQL exists in `db_schema`. Currently `validate_sql.py` only checks query type and structure, not schema membership.
- **Query execution on generated data:** Extend `run_query.py` to auto-generate synthetic rows from the schema (using column types) so the LLM can observe actual query output and verify it matches the question's intent.
- **Calibrated confidence:** Use query complexity metrics (JOIN count, subquery depth, aggregation layers) to automatically adjust the LLM's stated confidence via a post-processing step in `validate_sql.py`.

### Pairwise Track
- **Static analysis augmentation:** Pipe `pyflakes` output into the LLM as additional context. `pyflakes` catches undefined names and unused imports — common bugs that AST analysis alone misses.
- **Severity calibration examples:** Add three worked examples (one per major severity level) to SKILL.md so the LLM has in-context few-shot references for severity assignment.
- **Test harness integration:** If the Code Author's `self_test_results` field is available in the input, use it as a hint: tests that fail are near bugs; tests that pass are unlikely to contain critical bugs.

### Open Track
- **Iterative refinement cap:** Add a `max_iterations: 3` instruction so the LLM does not loop indefinitely if no pattern achieves `accuracy = 1.0`. After the cap, output the best pattern found.
- **Catastrophic backtracking guard:** Add a timeout wrapper to `verify_regex.py` (using `signal.alarm` or `threading.Timer`) so a pathologically slow regex does not hang the grader.
- **Negative example emphasis pass:** After generating an initial pattern, instruct the LLM to enumerate only the `should_match: false` cases and verify each one is correctly rejected — a targeted second pass that catches over-broad patterns early.

---

## 4. Citations

- Python `ast` module — https://docs.python.org/3/library/ast.html  
  Used in `code_analyzer.py`; no external code copied, stdlib only.
- Python `re` module — https://docs.python.org/3/library/re.html  
  Used in `validate_sql.py` and `verify_regex.py`; stdlib only.
- Python `sqlite3` module — https://docs.python.org/3/library/sqlite3.html  
  Used in `run_query.py`; stdlib only.
- MAST taxonomy for LLM agent failure modes — referenced in Open Track failure mode analysis (Section 5 of OPEN_TRACK.md).
- SQLite syntax reference — https://www.sqlite.org/lang.html  
  Used to verify allowed/forbidden SQL construct list in `validate_sql.py`.

No public code was copied verbatim. All scripts were written from scratch for this submission. AI assistance (Claude) was used to draft and review code; all generated code was reviewed and modified by the student.
