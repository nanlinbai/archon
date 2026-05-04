"""Task routing engine — determines which model to use for each task."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any


class RoutingStrategy(str, Enum):
    """Available routing strategies."""
    COST_FIRST = "cost_first"          # Cheapest capable model
    QUALITY_FIRST = "quality_first"    # Most capable model
    BALANCED = "balanced"             # Best cost/quality ratio
    LATENCY_FIRST = "latency_first"   # Fastest response
    VOTE = "vote"                     # Run multiple models + vote


@dataclass
class TaskRoute:
    """A resolved routing decision."""
    target_model: str
    target_provider: str
    estimated_cost: float
    estimated_latency_ms: int
    suggested_agents: list[str]
    confidence: float
    reasoning: str | None = None


class ModelRouter:
    """
    Routes tasks to the optimal model based on task analysis
    and routing strategy.
    """

    def __init__(self, model_registry):
        self._registry = model_registry
        self._task_patterns = {
            "code": {"models": ["deepseek-v4-pro", "claude-sonnet-4", "gpt-4o"], "cost_range": (0.001, 0.05)},
            "analysis": {"models": ["deepseek-v4-pro", "mimo-v2-pro", "gpt-4o"], "cost_range": (0.001, 0.03)},
            "writing": {"models": ["claude-sonnet-4", "gpt-4o", "deepseek-v4-flash"], "cost_range": (0.0005, 0.02)},
            "translation": {"models": ["gpt-4o", "mimo-v2-pro", "deepseek-v4-flash"], "cost_range": (0.0005, 0.01)},
            "research": {"models": ["claude-sonnet-4", "perplexity-sonar-pro", "gpt-4o"], "cost_range": (0.002, 0.1)},
            "reasoning": {"models": ["deepseek-v4-pro", "claude-opus-4", "o3-mini"], "cost_range": (0.005, 0.15)},
        }

    def route(self, task: str, strategy: RoutingStrategy) -> TaskRoute:
        """
        Analyze a task and determine the best model/provider combination.

        Args:
            task: The task description or instruction text.
            strategy: The routing strategy to use.

        Returns:
            TaskRoute with the routing decision.
        """
        category = self._classify_task(task)
        candidates = self._task_patterns.get(category, self._task_patterns["reasoning"])
        model_id = candidates["models"][0]

        return TaskRoute(
            target_model=model_id,
            target_provider=model_id.split("-")[0],
            estimated_cost=candidates["cost_range"][1],
            estimated_latency_ms=1500,
            suggested_agents=self._suggest_agents(category),
            confidence=0.85,
            reasoning=f"Task classified as '{category}', routed to {model_id}",
        )

    def _classify_task(self, task: str) -> str:
        """Classify a task into a category based on keywords."""
        task_lower = task.lower()

        categories = {
            "code": ["code", "refactor", "debug", "implement", "pull request", "review", "api"],
            "analysis": ["analyze", "analyze", "compare", "evaluate", "assess", "measure"],
            "writing": ["write", "document", "report", "article", "blog", "essay", "draft"],
            "translation": ["translat", "translate", "localize", "i18n"],
            "research": ["research", "find", "search", "investigate", "explore", "study"],
            "reasoning": ["reason", "logic", "math", "puzzle", "plan", "strategy", "decide"],
        }

        scores = {}
        for cat, keywords in categories.items():
            score = sum(1 for kw in keywords if kw in task_lower)
            scores[cat] = score

        best = max(scores, key=scores.get)
        return best if scores[best] > 0 else "reasoning"

    def _suggest_agents(self, category: str) -> list[str]:
        """Suggest agents for a task category."""
        mapping = {
            "code": ["code_analyzer", "code_generator", "reviewer"],
            "analysis": ["data_analyst", "architect"],
            "writing": ["researcher", "writer", "proofreader"],
            "translation": ["translator", "proofreader"],
            "research": ["researcher", "data_analyst", "writer"],
            "reasoning": ["decision_expert", "architect"],
        }
        return mapping.get(category, ["code_analyzer", "writer"])
