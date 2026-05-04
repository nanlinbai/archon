"""Core orchestration engine — the heart of Archon."""

from __future__ import annotations

import asyncio
import logging
import time
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Callable

from archon.agents.base import SpecializedAgent
from archon.agents.registry import AgentRegistry
from archon.core.router import ModelRouter, RoutingStrategy, TaskRoute
from archon.models.provider import ProviderConfig
from archon.models.registry import ModelRegistry
from archon.workflow.dag import DAGDefinition, DAGExecutor
from archon.core.context import ExecutionContext

logger = logging.getLogger("archon")


class ArchonStatus(Enum):
    IDLE = "idle"
    RUNNING = "running"
    PAUSED = "paused"
    ERROR = "error"


@dataclass
class ArchonConfig:
    """Global configuration for an Archon instance."""
    max_concurrent_tasks: int = 8
    default_timeout_seconds: int = 120
    enable_cost_optimizer: bool = True
    enable_quality_gate: bool = True
    retry_on_failure: bool = True
    max_retries: int = 3
    log_level: str = "INFO"
    cache_enabled: bool = True
    cache_ttl_seconds: int = 3600


@dataclass
class DelegationResult:
    """Result of a delegated task execution."""
    task_id: str
    status: str  # "completed", "failed", "partial"
    text: str | None
    agent_chain: list[str]
    execution_time_ms: int
    total_cost: float
    model_usage: dict[str, int] = field(default_factory=dict)
    metadata: dict[str, Any] = field(default_factory=dict)
    error: str | None = None


class Archon:
    """
    Primary entry point for the Archon orchestration engine.

    Usage:
        archon = Archon(providers={...})
        result = archon.delegate(
            task="Review this PR",
            routing_strategy="quality_first",
        )
    """

    def __init__(
        self,
        providers: dict[str, ProviderConfig | dict] | None = None,
        config: ArchonConfig | None = None,
    ):
        self.config = config or ArchonConfig()
        self._logger = logging.getLogger(f"archon.{id(self)}")
        self._logger.setLevel(self.config.log_level)

        # Core subsystems
        self.model_registry = ModelRegistry()
        self.agent_registry = AgentRegistry()
        self.router = ModelRouter(self.model_registry)
        self.dag_executor = DAGExecutor(
            max_concurrent=self.config.max_concurrent_tasks
        )

        self._status = ArchonStatus.IDLE
        self._task_counter = 0
        self._contexts: dict[str, ExecutionContext] = {}

        # Register built-in agents
        self._register_builtin_agents()

        # Register providers
        if providers:
            for name, cfg in providers.items():
                if isinstance(cfg, dict):
                    cfg = ProviderConfig(**cfg)
                self.model_registry.register_provider(name, cfg)

        self._logger.info(
            "Archon initialized with %d providers, %d agents",
            len(providers or {}),
            len(self.agent_registry.list()),
        )

    def delegate(
        self,
        task: str,
        routing_strategy: RoutingStrategy | str = RoutingStrategy.QUALITY_FIRST,
        agents: list[str] | None = None,
        context: dict[str, Any] | None = None,
        dag_definition: DAGDefinition | None = None,
        timeout_seconds: int | None = None,
    ) -> DelegationResult:
        """
        Delegate a complex task to the orchestration engine.

        Args:
            task: The task description or instruction.
            routing_strategy: How to route sub-tasks to models.
            agents: Specific agent names to involve (None = auto-select).
            context: Additional runtime context.
            dag_definition: Custom DAG workflow (None = auto-generated).
            timeout_seconds: Per-task timeout.

        Returns:
            DelegationResult with execution details.
        """

        if isinstance(routing_strategy, str):
            routing_strategy = RoutingStrategy(routing_strategy)

        self._task_counter += 1
        task_id = f"task-{self._task_counter:06d}"

        # Resolve routing strategy
        if isinstance(routing_strategy, str):
            routing_strategy = RoutingStrategy(routing_strategy)

        # Build execution context
        ctx = ExecutionContext(
            task_id=task_id,
            task=task,
            routing_strategy=routing_strategy,
            agents=agents,
            timeout=timeout_seconds or self.config.default_timeout_seconds,
        )
        self._contexts[task_id] = ctx

        start = time.monotonic()

        try:
            if self.config.enable_cost_optimizer:
                route = self._optimized_route(task, routing_strategy)
            else:
                route = self.router.route(task, routing_strategy)

            result = self._execute_chain(task, route, agents, dag_definition)

            elapsed = int((time.monotonic() - start) * 1000)
            return DelegationResult(
                task_id=task_id,
                status="completed" if result.error is None else "partial",
                text=result.text,
                agent_chain=result.agent_chain,
                execution_time_ms=elapsed,
                total_cost=result.total_cost,
                model_usage=result.model_usage,
                metadata={"routing_strategy": routing_strategy.value},
                error=result.error,
            )

        except Exception as exc:
            elapsed = int((time.monotonic() - start) * 1000)
            logger.exception("Task %s failed", task_id)
            return DelegationResult(
                task_id=task_id,
                status="failed",
                text=None,
                agent_chain=[],
                execution_time_ms=elapsed,
                total_cost=0.0,
                error=str(exc),
            )
        finally:
            self._contexts.pop(task_id, None)

    def _optimized_route(self, task: str, strategy: RoutingStrategy) -> TaskRoute:
        """Apply cost optimization during routing."""
        route = self.router.route(task, strategy)

        # If quality_first and cost exceeds threshold, re-route to
        # a cheaper model profile while preserving quality expectations
        if strategy == RoutingStrategy.QUALITY_FIRST and route.estimated_cost > 0.05:
            fallback = self.router.route(task, RoutingStrategy.BALANCED)
            if fallback.estimated_cost < route.estimated_cost * 0.6:
                self._logger.info(
                    "Cost optimization: rerouted %s (${:.4f} → ${:.4f})",
                    task[:60],
                    route.estimated_cost,
                    fallback.estimated_cost,
                )
                return fallback

        return route

    def _execute_chain(self, task, route, agents, dag_def):
        """Execute the agent chain or DAG workflow."""
        if dag_def:
            return self.dag_executor.execute(dag_def, self)

        # Auto-generate agent chain based on routing
        agent_chain = agents or route.suggested_agents
        if not agent_chain:
            agent_chain = self.agent_registry.suggest_for_task(task)

        result_text = task
        total_cost = 0.0
        model_usage = {}

        for agent_name in agent_chain:
            agent = self.agent_registry.get(agent_name)
            if agent is None:
                raise ValueError(f"Unknown agent: {agent_name}")

            model = route.target_model
            response = agent.process(
                task=result_text,
                model=model,
                context={"route": route},
            )
            result_text = response.text
            total_cost += response.cost
            model_usage[model] = model_usage.get(model, 0) + 1

            # Quality gate
            if self.config.enable_quality_gate and agent.has_quality_gate:
                qa = agent.review(result_text)
                if not qa.passed and self.config.retry_on_failure:
                    self._logger.warning(
                        "Quality gate failed for %s, retrying...", agent_name
                    )
                    for attempt in range(self.config.max_retries):
                        response = agent.process(
                            task=result_text,
                            model=model,
                            feedback=qa.suggestions,
                        )
                        result_text = response.text
                        qa = agent.review(result_text)
                        if qa.passed:
                            break

        from dataclasses import dataclass

        @dataclass
        class _ChainResult:
            text: str
            agent_chain: list[str]
            total_cost: float
            model_usage: dict
            error: str | None

        return _ChainResult(
            text=result_text,
            agent_chain=agent_chain,
            total_cost=total_cost,
            model_usage=model_usage,
            error=None,
        )

    def _register_builtin_agents(self):
        """Register the built-in specialized agents."""
        register = self.agent_registry.register

        # These agents are lazy-loaded on first use
        register(SpecializedAgent("code_analyzer", "Static and dynamic code analysis"))
        register(SpecializedAgent("code_generator", "Code generation and refactoring"))
        register(SpecializedAgent("doc_generator", "API documentation generation"))
        register(SpecializedAgent("data_analyst", "Data analysis and visualization"))
        register(SpecializedAgent("translator", "Multi-language translation"))
        register(SpecializedAgent("proofreader", "Proofreading and quality assurance"))
        register(SpecializedAgent("researcher", "Web research and synthesis"))
        register(SpecializedAgent("writer", "Content and report writing"))
        register(SpecializedAgent("reviewer", "Code and document review"))
        register(SpecializedAgent("architect", "System architecture analysis"))
        register(SpecializedAgent("decision_expert", "Decision reasoning and trade-off analysis"))
        register(SpecializedAgent("security_auditor", "Security audit and vulnerability scanning"))

    @property
    def status(self) -> ArchonStatus:
        return self._status

    def __repr__(self) -> str:
        return (
            f"Archon(providers={len(self.model_registry.providers)}, "
            f"agents={len(self.agent_registry.list())})"
        )
