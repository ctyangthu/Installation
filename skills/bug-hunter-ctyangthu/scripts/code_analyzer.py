#!/usr/bin/env python3
"""
Parses Python source code and returns structural metadata (functions, classes,
imports, line counts) to help the LLM reference exact line numbers.
Input: source code via stdin or file path as argv[1].
Output (stdout): JSON metadata.
"""
import sys
import json
import ast


def analyze(source: str) -> dict:
    lines = source.splitlines()
    result = {
        "total_lines": len(lines),
        "non_empty_lines": sum(1 for ln in lines if ln.strip()),
        "syntax_valid": True,
        "syntax_error": None,
        "functions": [],
        "classes": [],
        "imports": [],
    }

    try:
        tree = ast.parse(source)
    except SyntaxError as exc:
        result["syntax_valid"] = False
        result["syntax_error"] = f"line {exc.lineno}: {exc.msg}"
        return result

    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef):
            result["functions"].append({
                "name": node.name,
                "line_start": node.lineno,
                "line_end": node.end_lineno,
                "args": [a.arg for a in node.args.args],
                "has_return": any(
                    isinstance(n, ast.Return) and n.value is not None
                    for n in ast.walk(node)
                ),
            })
        elif isinstance(node, ast.ClassDef):
            result["classes"].append({
                "name": node.name,
                "line_start": node.lineno,
                "line_end": node.end_lineno,
            })
        elif isinstance(node, ast.Import):
            for alias in node.names:
                result["imports"].append(alias.name)
        elif isinstance(node, ast.ImportFrom):
            result["imports"].append(node.module or "")

    return result


if __name__ == "__main__":
    if len(sys.argv) > 1:
        with open(sys.argv[1]) as fh:
            source = fh.read()
    else:
        source = sys.stdin.read()

    print(json.dumps(analyze(source), indent=2))
