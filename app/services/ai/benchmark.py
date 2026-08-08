"""Benchmarking utilities for comparing model variants."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class BenchmarkResult:
    """Evaluation output for a model run."""

    model_name: str
    latency_ms: float
    throughput_fps: float
    accuracy: float


class BenchmarkRecorder:
    """Store evaluation results for A/B comparisons."""

    def compare(self, baseline: BenchmarkResult, candidate: BenchmarkResult) -> dict[str, float]:
        """Return relative deltas between two benchmark runs."""
        return {
            "latency_delta_ms": candidate.latency_ms - baseline.latency_ms,
            "throughput_delta_fps": candidate.throughput_fps - baseline.throughput_fps,
            "accuracy_delta": candidate.accuracy - baseline.accuracy,
        }
