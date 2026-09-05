"""IMPRINT-1 artifact and project lineage graph.

Source: REGISTRY-SPEC.md §8, MANIFEST-SPEC.md §18.
Provides DAG cycle detection, edge traversal, and relation typing.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
from typing import Optional

from imprint.core.exceptions import ValidationError


class LineageError(ValidationError):
    """Raised when lineage integrity is violated."""


class LineageRelation(StrEnum):
    CREATED_FROM = "created_from"
    COPIED_FROM = "copied_from"
    FORKED_FROM = "forked_from"
    RENAMED_FROM = "renamed_from"
    MOVED_FROM = "moved_from"
    REFACTORED_FROM = "refactored_from"
    TRANSLATED_FROM = "translated_from"
    GENERATED_FROM = "generated_from"
    DERIVED_FROM = "derived_from"


@dataclass(frozen=True, slots=True)
class LineageEdge:
    """An immutable directed edge in the lineage provenance DAG."""

    source_id: str
    target_id: str
    relation: LineageRelation
    note: Optional[str] = None

    def __post_init__(self) -> None:
        if not self.source_id or not self.source_id.strip():
            raise LineageError("Lineage source_id cannot be empty.")
        if not self.target_id or not self.target_id.strip():
            raise LineageError("Lineage target_id cannot be empty.")
        if self.source_id == self.target_id:
            raise LineageError(f"Lineage self-loop rejected: {self.source_id} -> {self.target_id}")


class LineageGraph:
    """Directed Acyclic Graph (DAG) for artifact and project provenance."""

    def __init__(self) -> None:
        self._edges: set[LineageEdge] = set()

    def add(self, edge: LineageEdge) -> None:
        """Add an edge to the graph."""
        self._edges.add(edge)

    def outgoing(self, source_id: str) -> tuple[LineageEdge, ...]:
        """Return outgoing edges from source_id."""
        return tuple(sorted(
            (e for e in self._edges if e.source_id == source_id),
            key=lambda e: (e.target_id, e.relation.value),
        ))

    def incoming(self, target_id: str) -> tuple[LineageEdge, ...]:
        """Return incoming edges targeting target_id."""
        return tuple(sorted(
            (e for e in self._edges if e.target_id == target_id),
            key=lambda e: (e.source_id, e.relation.value),
        ))

    def edges(self) -> tuple[LineageEdge, ...]:
        """Return all edges sorted deterministically."""
        return tuple(sorted(
            self._edges,
            key=lambda e: (e.source_id, e.target_id, e.relation.value),
        ))

    def detect_cycle(self) -> bool:
        """Return True if a cycle exists in the directed graph (DFS 3-color)."""
        graph: dict[str, list[str]] = {}
        for edge in self._edges:
            graph.setdefault(edge.source_id, []).append(edge.target_id)

        visiting: set[str] = set()
        visited: set[str] = set()

        def visit(node: str) -> bool:
            if node in visiting:
                return True
            if node in visited:
                return False
            visiting.add(node)
            for child in graph.get(node, []):
                if visit(child):
                    return True
            visiting.remove(node)
            visited.add(node)
            return False

        return any(visit(node) for node in graph)
