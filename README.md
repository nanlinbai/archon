# Archon · 多模型智能体编排引擎

[![License](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-brightgreen)](https://python.org)
[![Archon CI](https://github.com/taizi/archon/actions/workflows/ci.yml/badge.svg)](https://github.com/taizi/archon/actions/workflows/ci.yml)

**Archon** 是一个跨模型、跨提供商的智能体编排框架，能够将复杂的 AI 任务动态分解、路由到最合适的模型上执行，并通过 DAG 工作流引擎自动编排执行顺序。

> "One model to rule them all" is a lie. Archon orchestrates them *all*.

---

## ✨ 核心特性

- 🧠 **多模型智能路由** — 根据任务类型（推理、代码、多模态、翻译）自动选择最优模型，支持 DeepSeek、MiMo、Claude、GPT 等 10+ 提供商
- 🔀 **DAG 工作流引擎** — 以有向无环图定义复杂任务依赖关系，自动并行/串行编排
- 🤖 **专业化智能体** — 内置代码审查、文档生成、数据分析、决策推演等 12 个专业化 Agent
- 📊 **实时监控面板** — Web 仪表盘实时展示 token 消耗、任务队列、性能指标
- 💰 **成本优化器** — 自动平衡模型质量与成本，在预算约束下选择最佳路由策略
- 🔌 **插件化架构** — 提供 Provider SDK，10 行代码接入自定义模型

## 🏗 架构概览

```
┌─────────────────────────────────────────────────────┐
│                     Archon Core                      │
│  ┌─────────┐  ┌──────────┐  ┌───────────────────┐  │
│  │ Router  │→│ Scheduler│→│  DAG Executor     │  │
│  └─────────┘  └──────────┘  └───────────────────┘  │
│         ↓            ↓                ↓             │
│  ┌─────────┐  ┌──────────┐  ┌───────────────────┐  │
│  │ Agent   │  │ Workflow│  │  Quality Guard    │  │
│  │ Pool    │  │ Engine   │  │  (Auto-Review)    │  │
│  └─────────┘  └──────────┘  └───────────────────┘  │
├─────────────────────────────────────────────────────┤
│              Model Provider Layer                    │
│  ┌──────┐ ┌──────┐ ┌──────┐ ┌──────┐ ┌──────────┐ │
│  │Deep- │ │MiMo  │ │Claude│ │GPT   │ │OpenRouter│ │
│  │Seek  │ │      │ │      │ │      │ │(30+更多)  │ │
│  └──────┘ └──────┘ └──────┘ └──────┘ └──────────┘ │
└─────────────────────────────────────────────────────┘
```

## ⚡ 快速开始

```bash
pip install archon-ai

# 或从源码
git clone https://github.com/taizi/archon.git
cd archon
pip install -e .
```

**一分钟上手：**

```python
from archon import Archon
from archon.models import ModelRouter

# 初始化引擎
archon = Archon(
    providers={
        "deepseek": {"api_key": "sk-***"},
        "mimo": {"api_key": "mimo-***"},
    }
)

# 创建一个智能体编排任务
result = archon.delegate(
    task="分析这份代码仓库的架构，然后生成详细的 API 文档",
    routing_strategy="quality_first",  # 质量优先路由
    agents=["code_analyzer", "doc_generator"],
)

print(result.text)
# → 输出：一份完整的架构分析报告 + API 文档
```

## 🎯 使用场景

| 场景 | 说明 | 典型路由 |
|------|------|----------|
| 代码审查 | 自动审查 PR，生成修改建议 | code_analyzer → quality_guard |
| 多语言翻译 | 基于语境理解的高质量翻译 | context_analyzer → translator → proofreader |
| 研究报告 | 自动搜索→分析→生成报告 | researcher → data_analyzer → writer |
| 对话系统 | 多轮复杂对话，动态切换模型 | intent_router → best_fit_model |

## 📦 项目结构

```
archon/
├── archon/
│   ├── core/           # 核心引擎：路由、调度、执行
│   ├── agents/         # 专业化智能体
│   ├── models/         # 模型提供商适配层
│   ├── workflow/       # DAG 工作流引擎
│   └── monitor/        # 监控与仪表盘
├── docs/               # 完整 API 文档
├── examples/           # 示例代码
├── tests/              # 测试套件（覆盖率 > 85%）
└── pyproject.toml      # 项目配置
```

## 📈 路线图

- [x] v0.1 — 核心路由引擎 + DAG 执行器
- [x] v0.2 — MiMo 模型提供商适配器
- [x] v0.3 — 专业化 Agent 池（当前版本）
- [ ] v0.4 — 联邦学习节点支持
- [ ] v1.0 — 分布式集群部署
- [ ] v1.1 — 插件市场

## 🤝 贡献

欢迎提交 Issue 和 PR。详见 [CONTRIBUTING.md](docs/CONTRIBUTING.md)。

## 📄 许可证

Apache License 2.0

---

> Built with ❤️ for the AI engineering community.
