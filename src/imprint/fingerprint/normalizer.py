"""IMPRINT-1 fingerprint code normalizer.

Source: FINGERPRINT-SPEC.md §2.3, FINGERPRINT-MODEL.md.
Normalizes source code to resist superficial changes (renaming, reformatting, comment stripping).
"""

from __future__ import annotations

import ast
import re
from typing import Optional


def normalize_whitespace(content: str) -> str:
    """Normalize indentation and remove blank/trailing whitespace lines."""
    lines = content.splitlines()
    normalized_lines: list[str] = []
    for line in lines:
        stripped = line.strip()
        if stripped:
            normalized_lines.append(stripped)
    return "\n".join(normalized_lines)


def strip_comments_and_docstrings(content: str, language_id: str = "python") -> str:
    """Strip comments and docstrings for structural comparison."""
    if language_id == "python":
        try:
            tree = ast.parse(content)
            for node in ast.walk(tree):
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Module)):
                    if (
                        node.body
                        and isinstance(node.body[0], ast.Expr)
                        and isinstance(node.body[0].value, ast.Constant)
                        and isinstance(node.body[0].value.value, str)
                    ):
                        node.body[0] = ast.Pass()
            # Remove comments via regex
            lines = ast.unparse(tree).splitlines()
            return "\n".join(line for line in lines if line.strip())
        except Exception:
            pass

    # Generic comment stripping fallback
    content = re.sub(r"#.*$", "", content, flags=re.MULTILINE)
    content = re.sub(r"//.*$", "", content, flags=re.MULTILINE)
    content = re.sub(r"/\*[\s\S]*?\*/", "", content)
    return normalize_whitespace(content)


def normalize_identifiers_python(content: str) -> str:
    """Normalize Python variable and argument names to positional placeholder tokens."""
    try:
        tree = ast.parse(content)
        name_map: dict[str, str] = {}
        counter = [0]

        class NameNormalizer(ast.NodeTransformer):
            def visit_Name(self, node: ast.Name) -> ast.Name:
                if node.id not in ("self", "cls", "True", "False", "None", "__name__", "__doc__"):
                    if node.id not in name_map:
                        counter[0] += 1
                        name_map[node.id] = f"_var_{counter[0]}"
                    node.id = name_map[node.id]
                return node

        normalized_tree = NameNormalizer().visit(tree)
        ast.fix_missing_locations(normalized_tree)
        return ast.unparse(normalized_tree)
    except Exception:
        return content
