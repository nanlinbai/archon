"""Base agent class and result types."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from pydantic import BaseModel, Field


class AgentResponse(BaseModel):
    """Response from a specialized agent."""
    text: str
    cost: float = 0.0
    model: str = "unknown"
    tokens_used: int = 0
    metadata: dict[str, Any] = Field(default_factory=dict)


class QualityReport(BaseModel):
    """Quality gate evaluation report."""
    passed: bool
    score: float = 0.0
    suggestions: list[str] = Field(default_factory=list)
    issues: list[str] = Field(default_factory=list)


class SpecializedAgent:
    """
    A specialized agent with a specific domain focus.

    Each agent has a defined role, prompt template, and
    optionally a quality gate that validates outputs.
    """

    def __init__(
        self,
        name: str,
        description: str,
        prompt_template: str | None = None,
        has_quality_gate: bool = True,
    ):
        self.name = name
        self.description = description
        self.has_quality_gate = has_quality_gate
        self._prompt_template = prompt_template or self._default_prompt()

    def process(
        self,
        task: str,
        model: str,
        context: dict[str, Any] | None = None,
        feedback: list[str] | None = None,
    ) -> AgentResponse:
        """
        Process a task using this agent's specialized capability.

        In practice, this dispatches to the routed model via
        the provider layer. The implementation is provider-agnostic.
        """
        from archon.models.provider import ProviderClient

        client = ProviderClient()
        prompt = self._build_prompt(task, feedback)

        response = client.complete(
            model=model,
            prompt=prompt,
            system_prompt=self._system_prompt(),
        )

        return AgentResponse(
            text=response.text,
            cost=response.cost,
            model=model,
            tokens_used=response.tokens_used,
        )

    def review(self, output: str) -> QualityReport:
        """Run the quality gate on an output."""
        if not self.has_quality_gate:
            return QualityReport(passed=True, score=1.0)

        # Simplified quality check — real implementation
        # runs a separate LLM call to evaluate quality
        if len(output) < 10:
            return QualityReport(
                passed=False,
                score=0.2,
                suggestions=["Output is too short. Provide more detail."],
            )

        return QualityReport(passed=True, score=0.9)

    def _build_prompt(self, task: str, feedback: list[str] | None) -> str:
        prompt = self._prompt_template.format(task=task)
        if feedback:
            prompt += "\n\nFeedback from previous iteration:\n"
            prompt += "\n".join(f"- {f}" for f in feedback)
        return prompt

    def _system_prompt(self) -> str:
        return f"You are {self.name}, an AI specialized in {self.description}."

    def _default_prompt(self) -> str:
        return """Task: {task}

Please complete this task using your specialized expertise.
Provide thorough, well-structured output.
"""

    def __repr__(self) -> str:
        return f"Agent({self.name}: {self.description})"
