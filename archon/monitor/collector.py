"""Real-time monitoring dashboard (FastAPI)."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any


@dataclass
class TaskMetric:
    """Metrics for a single task execution."""
    task_id: str
    agent: str
    model: str
    status: str
    duration_ms: int
    cost: float
    tokens_used: int
    timestamp: str = ""


class MonitorCollector:
    """
    In-process metrics collector.

    Buffers task execution metrics for display on the
    monitoring dashboard. Supports real-time streaming.
    """

    def __init__(self, max_history: int = 1000):
        self._metrics: list[TaskMetric] = []
        self._max_history = max_history

    def record(self, metric: TaskMetric) -> None:
        """Record a task execution metric."""
        metric.timestamp = datetime.utcnow().isoformat()
        self._metrics.append(metric)
        if len(self._metrics) > self._max_history:
            self._metrics.pop(0)

    def summary(self) -> dict[str, Any]:
        """Get a summary of all recorded metrics."""
        if not self._metrics:
            return {
                "total_tasks": 0,
                "total_cost": 0.0,
                "total_tokens": 0,
                "avg_duration_ms": 0,
                "models_used": {},
                "agents_used": {},
            }

        models = {}
        agents = {}
        for m in self._metrics:
            models[m.model] = models.get(m.model, 0) + 1
            agents[m.agent] = agents.get(m.agent, 0) + 1

        return {
            "total_tasks": len(self._metrics),
            "total_cost": sum(m.cost for m in self._metrics),
            "total_tokens": sum(m.tokens_used for m in self._metrics),
            "avg_duration_ms": sum(m.duration_ms for m in self._metrics) // len(self._metrics),
            "models_used": models,
            "agents_used": agents,
        }

    def recent(self, n: int = 20) -> list[TaskMetric]:
        """Get the most recent N metrics."""
        return self._metrics[-n:]
