"""Central agent registry."""

from __future__ import annotations

from typing import Any

from archon.agents.base import SpecializedAgent


class AgentRegistry:
    """
    Registry of all available specialized agents.
    Agents are looked up by name and can be dynamically registered.
    """

    def __init__(self):
        self._agents: dict[str, SpecializedAgent] = {}

    def register(self, agent: SpecializedAgent) -> None:
        """Register a specialized agent."""
        self._agents[agent.name] = agent

    def get(self, name: str) -> SpecializedAgent | None:
        """Get an agent by name."""
        return self._agents.get(name)

    def list(self) -> list[dict[str, Any]]:
        """List all registered agents."""
        return [
            {"name": a.name, "description": a.description}
            for a in self._agents.values()
        ]

    def suggest_for_task(self, task: str) -> list[str]:
        """Suggest agent names based on task content."""
        from archon.core.router import ModelRouter
        router = ModelRouter(registry=None)
        category = router._classify_task(task)
        return router._suggest_agents(category)
