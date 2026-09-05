"""Integration test for the Known-Ground-Truth Attribution Benchmark."""

from pathlib import Path
from testing.attribution_benchmark.evaluator import run_attribution_benchmark


def test_attribution_benchmark_execution(tmp_path: Path):
    reports_dir = tmp_path / "reports"
    report = run_attribution_benchmark(reports_dir=reports_dir)

    assert report["total_samples"] == 27
    assert report["total_pairs_evaluated"] == 351

    # Verify report files were generated
    assert (reports_dir / "attribution_benchmark_report.json").exists()
    assert (reports_dir / "VALIDATION_ATTRIBUTION_BENCHMARK.md").exists()

    # Verify metric invariants
    trans_avg = report["transformation_averages"]

    # Copied code retains high similarity
    assert trans_avg["copied"]["overall_mean"] >= 0.85
    assert trans_avg["copied"]["structural_mean"] >= 0.95

    # Renamed code preserves structural invariance
    assert trans_avg["renamed"]["structural_mean"] >= 0.95

    # Independent implementations have low similarity
    assert trans_avg["independent_author_b"]["overall_mean"] < 0.50

    # Precision at threshold 0.70 is 100%
    metric_70 = next(m for m in report["threshold_metrics"] if m["threshold"] == 0.70)
    assert metric_70["precision"] == 1.0
