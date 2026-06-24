# 🤖 AI 销售助理 (AI Sales Agent)

> **B2B 销售团队的 AI 协驾系统** — 从对话到决策，让 AI 理解你的每一笔商机

[![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://python.org)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Built with Claude Code](https://img.shields.io/badge/Built%20with-Claude%20Code-orange)](https://claude.ai/code)

---

## 🎯 这是什么？

AI 销售助理是一个**面向 B2B 销售场景的多 Agent 智能系统**。它从销售与客户的对话记录中自动提取意向信号、判断客户所处阶段、生成个性化的跟进策略，并主动监测商机风险。

**解决的问题：** B2B 销售周期长、信息散落在无数对话记录中、销售主管无法实时掌握每笔商机的真实状态。

**核心思路：** 模仿一位顶级销售教练的思维——读对话 → 判意图 → 定阶段 → 出策略 → 报风险，但由 AI Agent 7×24 小时自动运行。

---

## 🧠 系统架构

```
┌──────────────────────────────────────────────────┐
│                 📋 销售对话记录输入                  │
└──────────────────┬───────────────────────────────┘
                   │
                   ▼
┌──────────────────────────────────────────────────┐
│  🧠 Agent 1: 意图分析 (Intent Analyzer)           │
│  提取: 痛点信号 / 预算信号 / 时间线 / 竞品提及       │
└──────────────────┬───────────────────────────────┘
                   │
                   ▼
┌──────────────────────────────────────────────────┐
│  📊 Agent 2: 阶段判断 (Stage Detector)            │
│  输出: 当前漏斗阶段 + 置信度 + 判断依据             │
└──────────────────┬───────────────────────────────┘
                   │
                   ▼
┌──────────────────────────────────────────────────┐
│  📝 Agent 3: 跟进生成 (FollowUp Generator)        │
│  输出: 3-5 项行动建议 + 话术模板 + 优先级排序       │
└──────────────────┬───────────────────────────────┘
                   │
                   ▼
┌──────────────────────────────────────────────────┐
│  🚨 Agent 4: 异常预警 (Alert Detector)            │
│  检测: 商机停滞 / 意向骤降 / 竞品入侵 / 预算缩减    │
└──────────────────┬───────────────────────────────┘
                   │
                   ▼
┌──────────────────────────────────────────────────┐
│          📋 综合分析报告 + Pipeline 看板            │
└──────────────────────────────────────────────────┘
```

### 设计原则

1. **Agent 独立、编排器调度** — 每个 Agent 有单一职责、标准化的 I/O 接口，通过 Orchestrator 组装为 Pipeline
2. **Mock 模式先行** — 不依赖 LLM API Key 也能完整演示，降低体验门槛
3. **模块可复用** — 每个 Agent 可独立调用，也可替换为其他实现
4. **从项目中沉淀基建** — 意图分析 → 阶段判断 → 跟进生成的 Pipeline 模式可复用到其他 2B 场景

---

## 🚀 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
# 或最小化运行（仅 CLI demo）
pip install pydantic rich
```

### 2. 运行演示（无需 API Key）

```bash
# CLI 演示模式 - 使用内置示例数据和规则引擎
python -m src.cli demo
```

### 3. 启动 Web 界面

```bash
pip install streamlit plotly pandas
streamlit run src/app.py
```

### 4. 启用真实 LLM（可选）

```bash
export OPENAI_API_KEY="your-api-key"
export OPENAI_BASE_URL="https://api.openai.com/v1"
export LLM_MODEL="gpt-4o-mini"
```

---

## 📂 项目结构

```
ai-sales-agent/
├── README.md                    # 项目文档
├── requirements.txt             # Python 依赖
├── LICENSE                      # MIT
├── src/
│   ├── cli.py                   # CLI 入口
│   ├── app.py                   # Streamlit Web UI
│   ├── agents/
│   │   ├── orchestrator.py      # 🎯 编排器（Pipeline 调度）
│   │   ├── intent_analyzer.py   # 🧠 意图分析 Agent
│   │   ├── stage_detector.py    # 📊 阶段判断 Agent
│   │   ├── followup_generator.py # 📝 跟进生成 Agent
│   │   └── alert_detector.py    # 🚨 异常预警 Agent
│   ├── models/
│   │   └── schemas.py           # 数据模型（Pydantic）
│   └── utils/
│       └── llm_client.py        # LLM 客户端（含 Mock 模式）
├── data/
│   └── sample_customers.json    # 示例数据
└── tests/
```

---

## 📊 演示效果

```
======================================================================
  🤖 AI 销售助理 — 演示模式
======================================================================

──────────────────────────────────────────────────────────────
  📋 张总 (远航科技)
     行业: 智能制造 | 阶段: proposal | 预估: 120.0万
──────────────────────────────────────────────────────────────

  🧠 意图: 情感=positive, 痛点=价格敏感/预算限制
     预算: 客户对价格较为关注，可能存在预算限制
     竞品: 华为

  📊 阶段: proposal (置信度: high)
     └ 客户处于方案评估阶段
     └ 正在对比竞品但表达了偏好

  📝 策略: 本周准备精简方案和竞品对比材料
     1. [HIGH] 准备80-100万精简版方案
     2. [HIGH] 准备与华为的差异化对比文档
     3. [MEDIUM] 安排下周方案汇报会议

  🚨 预警 (1条):
     [WARNING] 客户提及竞品: 华为

======================================================================
  📈 销售管道概览
======================================================================
  总商机: 3 | 总金额: 400.0万 | 平均: 133.3万
  阶段分布: {'proposal': 1, 'discovery': 1, 'qualified': 1}
  预警数: 5 | 停滞: 2
```

---

## 🔧 核心模块说明

### 1. 意图分析 Agent (`intent_analyzer.py`)

从对话文本中提取 8 类意向信号：

| 信号类型 | 说明 | 示例 |
|---------|------|------|
| `pain_point` | 客户痛点 | "数据散在七八个系统里" |
| `budget` | 预算信号 | "控制在80-100万" |
| `timeline` | 时间线 | "年底前上线" |
| `decision_maker` | 决策权 | 客户是否为决策者 |
| `competitor` | 竞品提及 | "华为的人也来聊过" |
| `positive` | 积极信号 | "方案思路不错" |
| `negative` | 消极信号 | "得缓一缓" |
| `objection` | 异议 | 对价格/周期/方案的质疑 |

### 2. 阶段判断 Agent (`stage_detector.py`)

七阶段漏斗模型（BANT 框架）：`lead → qualified → discovery → proposal → negotiation → closed_won/closed_lost`

### 3. 跟进生成 Agent (`followup_generator.py`)

根据客户阶段 + 意图分析，生成 3-5 项具体行动，每项包含：优先级、行动类型、执行逻辑、**建议话术模板**、截止时间。

### 4. 异常预警 Agent (`alert_detector.py`)

规则引擎检测 4 类风险：商机停滞、高价值商机无跟进、意向骤降、竞品入侵。

---

## 💡 产品设计哲学

**1. Mock 模式优先** — 不依赖 API Key 也能完整体验

**2. 编排器 > 单体 Agent** — 拆成 4 个职责单一的 Agent，每个有清晰的 I/O 契约

**3. Schema 先行** — 先定义 AI 应该输出什么，再倒推需要什么输入（`schemas.py`）

**4. Pipeline 可迁移** — 意图→阶段→跟进→预警的模式可复用到客服、HR、采购等 2B 场景

| 销售场景（本项目） | 客服场景 | HR 场景 |
|-------------------|---------|---------|
| 意图分析 → | 情绪识别 | 离职风险识别 |
| 阶段判断 → | 问题升级判断 | 员工阶段判断 |
| 跟进生成 → | 回复建议生成 | 面谈建议生成 |
| 异常预警 → | 客诉预警 | 人才流失预警 |

---

## 🛠 技术栈

| 层级 | 选型 | 理由 |
|------|------|------|
| LLM | OpenAI 兼容 API | 统一接口，可切换模型 |
| Agent 框架 | 自研编排器 | 轻量、透明、便于展示设计思路 |
| 数据模型 | Pydantic v2 | 结构化输出验证 |
| Web UI | Streamlit | 快速搭建产品原型 |
| 可视化 | Plotly | Pipeline 看板 |

---

## 👤 作者

**赵康鑫 (Kayson Zhao)** | 数学专业 2026 届 | AI 产品方向

- 🔗 GitHub: [github.com/zzzkayson](https://github.com/zzzkayson)
- 📧 Email: zkxzsql666@outlook.com

这个项目是「AI 产品经理实习」求职作品。全程使用 Vibe Coding（Claude Code）从产品需求出发完成架构设计到代码落地，实践了：需求拆解 → Agent 编排 → 模块化沉淀 → 产品原型 的完整闭环。

---

## 📄 License

MIT © 2026 Kayson Zhao
