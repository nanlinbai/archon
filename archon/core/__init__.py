"""Context for a single execution run."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from archon.core.router import RoutingStrategy


@dataclass
class ExecutionContext:
    """Execution context for a delegated task."""
    task_id: str
    task: str
    routing_strategy: RoutingStrategy
    agents: list[str] | None = None
    timeout: int = 120
    metadata: dict[str, Any] = field(default_factory=dict)
