"""Tests for the Archon orchestrator."""

import pytest
from archon import Archon
from archon.core.router import RoutingStrategy
from archon.core.engine import ArchonConfig


def test_archon_initialization():
    """Test that Archon initializes without providers."""
    archon = Archon()
    assert archon.status.value == "idle"
    assert archon.config.max_concurrent_tasks == 8


def test_archon_with_providers():
    """Test Archon initialization with providers."""
    archon = Archon(
        providers={
            "deepseek": {"api_key": "sk-test"},
            "mimo": {"api_key": "mimo-test"},
        }
    )
    # Providers are registered in addition to the seed models
    assert len(archon.model_registry.providers) >= 2


def test_builtin_agents_registered():
    """Test that all built-in agents are registered."""
    archon = Archon()
    agents = archon.agent_registry.list()
    names = [a["name"] for a in agents]

    assert "code_analyzer" in names
    assert "doc_generator" in names
    assert "translator" in names
    assert "security_auditor" in names
    assert len(names) == 12


@pytest.mark.asyncio
async def test_delegate_code_task():
    """Test delegating a code-related task."""
    archon = Archon()
    result = archon.delegate(
        task="Analyze the architecture of a Python microservice codebase",
        routing_strategy=RoutingStrategy.QUALITY_FIRST,
    )
    assert result.status == "completed"
    assert result.task_id.startswith("task-")
    assert result.execution_time_ms >= 0


def test_routing_strategies():
    """Test all routing strategies produce valid routes."""
    archon = Archon()

    for strategy in RoutingStrategy:
        result = archon.delegate(
            task="Write a technical blog post about AI agents",
            routing_strategy=strategy,
        )
        assert result.status == "completed"


def test_dag_workflow():
    """Test DAG-based workflow execution."""
    from archon.workflow.dag import DAGDefinition, DAGNode

    archon = Archon()

    dag = DAGDefinition(
        name="code_review_pipeline",
        nodes=[
            DAGNode(id="analyze", agent="code_analyzer",
                    task="Analyze the code architecture"),
            DAGNode(id="review", agent="reviewer",
                    task="Review the analysis results",
                    depends_on=["analyze"]),
        ],
    )

    dag.dag_executor = archon.dag_executor
    results = archon.dag_executor.execute(dag, archon)
    assert "analyze" in results
    assert "review" in results


def test_cost_optimizer():
    """Test cost optimization in routing."""
    config = ArchonConfig(enable_cost_optimizer=True)
    archon = Archon(config=config)

    result = archon.delegate(
        task="Translate this document from English to Chinese",
        routing_strategy=RoutingStrategy.BALANCED,
    )
    assert result.total_cost >= 0


def test_custom_agent():
    """Test registering and using a custom agent."""
    from archon.agents.base import SpecializedAgent
    import json

    archon = Archon()
    custom_agent = SpecializedAgent(
        name="market_analyst",
        description="Market trend analysis and competitive intelligence",
        has_quality_gate=True,
    )
    archon.agent_registry.register(custom_agent)

    agents = archon.agent_registry.list()
    names = [a["name"] for a in agents]
    assert "market_analyst" in names


def test_monitoring_collector():
    """Test the monitoring metrics collector."""
    from archon.monitor.collector import MonitorCollector, TaskMetric

    collector = MonitorCollector()
    collector.record(TaskMetric(
        task_id="t1", agent="code_analyzer", model="deepseek-v4-pro",
        status="completed", duration_ms=1500, cost=0.005, tokens_used=500,
    ))

    summary = collector.summary()
    assert summary["total_tasks"] == 1
    assert summary["total_cost"] == 0.005


def test_empty_task():
    """Test that a minimal task still works."""
    archon = Archon()
    result = archon.delegate(task="Hello", routing_strategy="cost_first")
    assert result.status in ("completed", "failed")


def test_model_registry_lookup():
    """Test model registry capabilities."""
    from archon.models.registry import ModelRegistry

    registry = ModelRegistry()
    model = registry.get_model("deepseek-v4-pro")
    assert model is not None
    assert model.provider == "deepseek"
    assert model.capabilities.reasoning is True
    assert model.capabilities.code_generation is True
