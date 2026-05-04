"""Execution context for a single Archon delegation run."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from archon.core.router import RoutingStrategy


@dataclass
class ExecutionContext:
    """Holds state and metadata for a single delegated task execution."""
    task_id: str
    task: str
    routing_strategy: RoutingStrategy
    agents: list[str] | None = None
    timeout: int = 120
    metadata: dict[str, Any] = field(default_factory=dict)
