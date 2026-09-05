"""IMPRINT-1 Python language adapter.

Uses ``ast`` and ``tokenize`` for safe static analysis.
"""

from __future__ import annotations

import ast
import re
import tokenize
import io
from typing import Any

from .base import (
    BaseLanguageAdapter,
    Capability,
    FingerprintFeatureRaw,
    ParseResult,
    ParseStatus,
)


class PythonAdapter(BaseLanguageAdapter):

    @property
    def language_id(self) -> str:
        return "python"

    @property
    def file_extensions(self) -> tuple[str, ...]:
        return (".py", ".pyw", ".pyi")

    @property
    def capabilities(self) -> frozenset[Capability]:
        return frozenset({
            Capability.LEXICAL_ANALYSIS,
            Capability.COMMENT_EXTRACTION,
            Capability.IMPORT_ANALYSIS,
            Capability.FUNCTION_DETECTION,
            Capability.CLASS_DETECTION,
            Capability.AST_ANALYSIS,
            Capability.MARKER_EXTRACTION,
            Capability.MARKER_INSERTION,
            Capability.STYLE_ANALYSIS,
            Capability.STRUCTURE_ANALYSIS,
            Capability.FINGERPRINT_EXTRACTION,
        })

    def comment_prefix(self) -> str:
        return "#"

    def extract_comments(self, content: str) -> list[str]:
        comments: list[str] = []
        try:
            tokens = tokenize.generate_tokens(io.StringIO(content).readline)
            for tok in tokens:
                if tok.type == tokenize.COMMENT:
                    comments.append(tok.string)
        except tokenize.TokenError:
            pass
        return comments

    def extract_imports(self, content: str) -> list[str]:
        imports: list[str] = []
        try:
            tree = ast.parse(content)
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        imports.append(alias.name)
                elif isinstance(node, ast.ImportFrom):
                    module = node.module or ""
                    imports.append(module)
        except SyntaxError:
            pass
        return imports

    def extract_functions(self, content: str) -> list[str]:
        functions: list[str] = []
        try:
            tree = ast.parse(content)
            for node in ast.walk(tree):
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    functions.append(node.name)
        except SyntaxError:
            pass
        return functions

    def extract_classes(self, content: str) -> list[str]:
        classes: list[str] = []
        try:
            tree = ast.parse(content)
            for node in ast.walk(tree):
                if isinstance(node, ast.ClassDef):
                    classes.append(node.name)
        except SyntaxError:
            pass
        return classes

    def parse(self, content: str, file_path: str) -> ParseResult:
        limit = self._check_limits(content, file_path)
        if limit:
            return limit
        try:
            tree = ast.parse(content)
            return ParseResult(
                status=ParseStatus.VALID,
                language_id=self.language_id,
                file_path=file_path,
                comments=self.extract_comments(content),
                functions=self.extract_functions(content),
                classes=self.extract_classes(content),
                imports=self.extract_imports(content),
            )
        except SyntaxError as e:
            return ParseResult(
                status=ParseStatus.PARTIAL,
                language_id=self.language_id,
                file_path=file_path,
                comments=self.extract_comments(content),
                errors=[str(e)],
            )

    def extract_fingerprint_features(self, content: str) -> list[FingerprintFeatureRaw]:
        features = super().extract_fingerprint_features(content)
        lines = content.splitlines()

        # Python-specific: docstring vs comment ratio.
        try:
            tree = ast.parse(content)
            docstrings = 0
            for node in ast.walk(tree):
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Module)):
                    if (node.body and isinstance(node.body[0], ast.Expr)
                            and isinstance(node.body[0].value, ast.Constant)
                            and isinstance(node.body[0].value.value, str)):
                        docstrings += 1
            features.append(FingerprintFeatureRaw(
                feature_id="docstring_count",
                family="stylistic",
                value=docstrings,
                sample_size=1,
            ))
        except SyntaxError:
            pass

        # Function count and average length.
        try:
            tree = ast.parse(content)
            func_lengths: list[int] = []
            for node in ast.walk(tree):
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    end = getattr(node, "end_lineno", node.lineno)
                    func_lengths.append(end - node.lineno + 1)
            features.append(FingerprintFeatureRaw(
                feature_id="function_count",
                family="structural",
                value=len(func_lengths),
                sample_size=1,
            ))
            if func_lengths:
                features.append(FingerprintFeatureRaw(
                    feature_id="avg_function_length",
                    family="structural",
                    value=round(sum(func_lengths) / len(func_lengths), 2),
                    sample_size=len(func_lengths),
                ))
        except SyntaxError:
            pass

        # Quote preference.
        single = content.count("'") - content.count("\\'")
        double = content.count('"') - content.count('\\"')
        features.append(FingerprintFeatureRaw(
            feature_id="quote_preference",
            family="stylistic",
            value={"single": single, "double": double},
            sample_size=1,
        ))

        return features
