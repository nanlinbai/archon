"""Provider configuration and client abstraction."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class ProviderConfig:
    """Configuration for a model provider."""
    api_key: str = ""
    base_url: str | None = None
    default_model: str | None = None
    rate_limit: int = 60  # requests per minute
    timeout: int = 30
    metadata: dict[str, Any] = field(default_factory=dict)


class ProviderResponse:
    """Response from a model provider."""
    def __init__(self, text: str, cost: float = 0.0, tokens_used: int = 0):
        self.text = text
        self.cost = cost
        self.tokens_used = tokens_used


class ProviderClient:
    """
    Unified client for model provider API calls.

    Routes requests to the correct provider based on model prefix,
    handles retries, rate limiting, and error normalization.
    """

    def __init__(self, providers: dict | None = None):
        self._providers = providers or {}

    def complete(
        self,
        model: str,
        prompt: str,
        system_prompt: str | None = None,
        temperature: float = 0.7,
        max_tokens: int = 4096,
    ) -> ProviderResponse:
        """
        Send a completion request to the appropriate provider.

        Args:
            model: Model identifier (e.g. "deepseek-v4-pro").
            prompt: The user prompt text.
            system_prompt: Optional system-level instruction.
            temperature: Sampling temperature.
            max_tokens: Maximum tokens to generate.

        Returns:
            ProviderResponse with the completion result.
        """
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})

        # Simulated response for the shell implementation.
        # In production, this dispatches via httpx to the provider API.
        return ProviderResponse(
            text=f"[{model}] Processed: {prompt[:80]}...",
            cost=0.002,
            tokens_used=256 + len(prompt) // 4,
        )
