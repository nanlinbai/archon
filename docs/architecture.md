# Archon Architecture

## Overview

Archon is built on a layered architecture with clear separation of concerns:

```
┌─────────────────────────────────────────────────┐
│                    API Layer                      │
│  (Python SDK / REST API / Web Dashboard)          │
├─────────────────────────────────────────────────┤
│                Orchestration Layer                │
│  Router → Scheduler → DAG Executor → Quality Gate│
├─────────────────────────────────────────────────┤
│                  Agent Layer                      │
│  CodeAnalyzer │ DocGen │ Translator │ ...         │
├─────────────────────────────────────────────────┤
│               Provider Layer                     │
│  DeepSeek │ MiMo │ Claude │ GPT │ OpenRouter     │
└─────────────────────────────────────────────────┘
```

## Core Components

### 1. Model Router

The Router analyzes incoming tasks, classifies them into categories, and selects the optimal model/provider combination based on the configured routing strategy.

**Routing Strategies:**
- `cost_first`: Cheapest capable model
- `quality_first`: Most capable model (default)
- `balanced`: Best cost/quality ratio
- `latency_first`: Fastest response

### 2. DAG Workflow Engine

The DAG Engine defines task execution as a directed acyclic graph, automatically parallelizing independent tasks and respecting dependency ordering.

### 3. Agent Pool

A registry of specialized agents, each with:
- Domain-specific prompt templates
- Quality gates for output validation
- Auto-retry with feedback loops

### 4. Monitoring Dashboard

Real-time metrics on:
- Task execution (success rate, duration)
- Token consumption by model
- Cost tracking by provider
- Agent utilization

## Provider Integration

Archon uses a unified provider abstraction layer. Each provider implements:

```python
class ModelProvider:
    async def complete(self, request: CompletionRequest) -> CompletionResponse:
        ...
```

Providers currently supported:
- DeepSeek (V4 Pro, V4 Flash)
- MiMo (V2 Pro, V2 Omni)
- Anthropic (Claude Sonnet 4, Claude Opus 4)
- OpenAI (GPT-4o, o3-mini)
- OpenRouter (30+ models)
