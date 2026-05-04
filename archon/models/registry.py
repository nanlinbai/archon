"""Model registry — tracks available models and their capabilities."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any

from archon.models.provider import ProviderConfig


@dataclass
class ModelCapability:
    """Capabilities of a model."""
    reasoning: bool = False
    code_generation: bool = False
    multimodal: bool = False
    function_calling: bool = False
    streaming: bool = True
    context_window: int = 128000
    max_output_tokens: int = 8192


@dataclass
class ModelInfo:
    """Metadata for a registered model."""
    id: str
    provider: str
    name: str
    capabilities: ModelCapability = field(default_factory=ModelCapability)
    cost_per_1k_input: float = 0.0
    cost_per_1k_output: float = 0.0
    latency_p50_ms: int = 1000
    registered_at: str = ""


class ModelRegistry:
    """
    Central registry for available models across all providers.
    Maintains capability metadata for intelligent routing.
    """

    def __init__(self):
        self._providers: dict[str, ProviderConfig] = {}
        self._models: dict[str, ModelInfo] = {}
        self._initialize_defaults()

    def register_provider(self, name: str, config: ProviderConfig) -> None:
        """Register a model provider."""
        self._providers[name] = config

    def register_model(self, model: ModelInfo) -> None:
        """Register a model with its capabilities."""
        self._models[model.id] = model

    def get_model(self, model_id: str) -> ModelInfo | None:
        """Look up a model by ID."""
        return self._models.get(model_id)

    def get_provider(self, name: str) -> ProviderConfig | None:
        return self._providers.get(name)

    def list_models(self, capability: str | None = None) -> list[ModelInfo]:
        """List all models, optionally filtered by capability."""
        if not capability:
            return list(self._models.values())

        return [
            m for m in self._models.values()
            if getattr(m.capabilities, capability, False)
        ]

    @property
    def providers(self) -> dict[str, ProviderConfig]:
        return dict(self._providers)

    def _initialize_defaults(self) -> None:
        """Seed the registry with known model capabilities."""
        defaults = [
            ModelInfo("deepseek-v4-pro", "deepseek", "DeepSeek V4 Pro",
                      ModelCapability(reasoning=True, code_generation=True, context_window=1_000_000),
                      cost_per_1k_input=0.00174, cost_per_1k_output=0.00348),
            ModelInfo("deepseek-v4-flash", "deepseek", "DeepSeek V4 Flash",
                      ModelCapability(reasoning=True, code_generation=True, context_window=1_000_000),
                      cost_per_1k_input=0.00014, cost_per_1k_output=0.00028),
            ModelInfo("mimo-v2-pro", "mimo", "MiMo V2 Pro",
                      ModelCapability(reasoning=True, code_generation=True, multimodal=True),
                      cost_per_1k_input=0.00150, cost_per_1k_output=0.00300),
            ModelInfo("mimo-v2-omni", "mimo", "MiMo V2 Omni",
                      ModelCapability(reasoning=True, multimodal=True, context_window=128000),
                      cost_per_1k_input=0.00250, cost_per_1k_output=0.00500),
            ModelInfo("claude-sonnet-4", "anthropic", "Claude Sonnet 4",
                      ModelCapability(reasoning=True, code_generation=True, function_calling=True),
                      cost_per_1k_input=0.00300, cost_per_1k_output=0.01500),
            ModelInfo("gpt-4o", "openai", "GPT-4o",
                      ModelCapability(reasoning=True, code_generation=True, multimodal=True, function_calling=True),
                      cost_per_1k_input=0.00250, cost_per_1k_output=0.01000),
        ]
        for model in defaults:
            self._models[model.id] = model
