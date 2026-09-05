"""Tests for Lineage DAG graph and relations."""

import pytest
from imprint.registry.lineage import (
    LineageEdge,
    LineageGraph,
    LineageRelation,
    LineageError,
)


def test_lineage_edge_creation():
    edge = LineageEdge(
        source_id="IMPRINT-F-SOURCE01",
        target_id="IMPRINT-F-DERIVED01",
        relation=LineageRelation.DERIVED_FROM,
        note="Refactored parser",
    )
    assert edge.source_id == "IMPRINT-F-SOURCE01"
    assert edge.target_id == "IMPRINT-F-DERIVED01"
    assert edge.relation == LineageRelation.DERIVED_FROM


def test_lineage_self_loop_rejection():
    with pytest.raises(LineageError):
        LineageEdge(
            source_id="IMPRINT-F-SAME01",
            target_id="IMPRINT-F-SAME01",
            relation=LineageRelation.COPIED_FROM,
        )


def test_lineage_graph_dag_and_cycle_detection():
    graph = LineageGraph()
    e1 = LineageEdge("A", "B", LineageRelation.COPIED_FROM)
    e2 = LineageEdge("B", "C", LineageRelation.DERIVED_FROM)
    graph.add(e1)
    graph.add(e2)

    assert not graph.detect_cycle()
    assert len(graph.outgoing("A")) == 1
    assert len(graph.incoming("C")) == 1
    assert len(graph.edges()) == 2

    # Add cycle C -> A
    graph.add(LineageEdge("C", "A", LineageRelation.FORKED_FROM))
    assert graph.detect_cycle()
