"""
Archon — Multi-Model Agent Orchestration Engine

A framework for dynamically routing complex AI tasks across
multiple model providers via a DAG-based agent orchestration system.
"""

from archon.core.engine import Archon
from archon.core.router import RoutingStrategy, TaskRoute
from archon.models.registry import ModelRegistry
from archon.agents.base import SpecializedAgent

__version__ = "0.3.1"
__all__ = ["Archon", "RoutingStrategy", "TaskRoute", "ModelRegistry", "SpecializedAgent"]
