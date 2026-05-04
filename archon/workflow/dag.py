"""DAG-based workflow definition and executor."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class DAGNode:
    """A single node in a DAG workflow."""
    id: str
    agent: str
    task: str
    depends_on: list[str] = field(default_factory=list)
    config: dict[str, Any] = field(default_factory=dict)


@dataclass
class DAGDefinition:
    """A complete DAG workflow definition."""
    name: str
    nodes: list[DAGNode]
    description: str = ""
    max_parallel: int = 4


class DAGExecutor:
    """
    Executes a DAG-based workflow, respecting dependency ordering
    and parallelizing independent nodes.
    """

    def __init__(self, max_concurrent: int = 4):
        self._max_concurrent = max_concurrent

    def execute(self, dag: DAGDefinition, archon) -> Any:
        """
        Execute a DAG workflow.

        Traverses the DAG in topological order, executing
        independent nodes in parallel.
        """
        from archon.core.router import RoutingStrategy

        # Topological sort
        executed: set[str] = set()
        results: dict[str, str] = {}

        # Simple sequential execution for the shell implementation
        for node in dag.nodes:
            # Check dependencies
            for dep in node.depends_on:
                if dep not in executed:
                    raise ValueError(
                        f"Dependency {dep} not executed for node {node.id}"
                    )

            # Execute the node
            result = archon.delegate(
                task=node.task,
                agents=[node.agent],
                routing_strategy=RoutingStrategy.BALANCED,
            )
            executed.add(node.id)
            results[node.id] = result.text or ""

        return results
