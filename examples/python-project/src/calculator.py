"""Minimal arithmetic helpers used to demonstrate IMPRINT signing and verification."""

from __future__ import annotations


def add(a: float, b: float) -> float:
    """Return the sum of two numbers."""
    return a + b


def multiply(a: float, b: float) -> float:
    """Return the product of two numbers."""
    return a * b


def weighted_average(values: list[float], weights: list[float]) -> float:
    """Compute the weighted average for non-empty equal-length sequences."""
    if not values or len(values) != len(weights):
        raise ValueError("values and weights must be non-empty and of equal length")
    total_weight = sum(weights)
    if total_weight == 0:
        raise ValueError("sum of weights must be non-zero")
    return sum(v * w for v, w in zip(values, weights)) / total_weight
