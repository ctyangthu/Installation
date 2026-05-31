# Pairwise Role Declaration

**Role:** Skill B — Bug Hunter

**GitHub ID:** ctyangthu

**Skill Name:** `bug-hunter-ctyangthu`

**Skill Directory:** `skills/bug-hunter-ctyangthu/`

## Description

This submission implements the **Bug Hunter** role. The skill receives Python code and its original task description, analyses the code for bugs using AST-based structural metadata (`scripts/code_analyzer.py`), and returns a structured JSON report identifying each bug by exact line number, severity, type, description, and suggested fix. The `verdict` field is `"buggy"` when at least one bug is found, otherwise `"clean"`.
