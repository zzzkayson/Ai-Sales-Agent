"""
数据模型定义 — AI 销售助理的核心 Schema

设计原则：
- 每个模型对应一个明确的业务概念
- 字段设计体现 B2B 销售场景的专业性
- 使用 Pydantic 保证数据结构化输出
"""
from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


# ── 销售阶段枚举 ──────────────────────────────────────────────

class SalesStage(str, Enum):
    """B2B 销售漏斗七阶段模型"""
    LEAD = "lead"
    QUALIFIED = "qualified"
    DISCOVERY = "discovery"
    PROPOSAL = "proposal"
    NEGOTIATION = "negotiation"
    CLOSED_WON = "closed_won"
    CLOSED_LOST = "closed_lost"


# ── 客户意向信号 ──────────────────────────────────────────────

class IntentSignal(str, Enum):
    """客户意向信号类型"""
    PAIN_POINT = "pain_point"
    BUDGET = "budget"
    TIMELINE = "timeline"
    DECISION_MAKER = "decision_maker"
    COMPETITOR = "competitor"
    OBJECTION = "objection"
    POSITIVE = "positive"
    NEGATIVE = "negative"


class IntentAnalysis(BaseModel):
    """客户意图分析结果"""
    signals: list[dict[str, str]] = Field(default_factory=list)
    overall_sentiment: str = Field(default="neutral")
    key_pain_points: list[str] = Field(default_factory=list)
    budget_indication: Optional[str] = Field(default=None)
    timeline_indication: Optional[str] = Field(default=None)
    competitor_mentioned: list[str] = Field(default_factory=list)
    risk_factors: list[str] = Field(default_factory=list)


# ── 客户信息 ──────────────────────────────────────────────────

class CustomerProfile(BaseModel):
    """客户画像"""
    id: str
    name: str
    company: str
    industry: str = "未知"
    role: str = ""
    contact_history: list[dict] = Field(default_factory=list)
    current_stage: SalesStage = SalesStage.LEAD
    deal_size: Optional[float] = None
    created_at: str = Field(default_factory=lambda: datetime.now().isoformat())
    last_contact_at: Optional[str] = None
    notes: str = ""


# ── 跟进建议 ──────────────────────────────────────────────────

class FollowUpAction(BaseModel):
    """单个跟进动作"""
    priority: str = "medium"
    action_type: str
    description: str
    rationale: str
    suggested_script: Optional[str] = None
    deadline: Optional[str] = None


class FollowUpPlan(BaseModel):
    """跟进计划"""
    customer_id: str
    current_stage: SalesStage
    target_stage: SalesStage
    actions: list[FollowUpAction] = Field(default_factory=list)
    summary: str = ""


# ── 异常预警 ──────────────────────────────────────────────────

class AlertLevel(str, Enum):
    NORMAL = "normal"
    WARNING = "warning"
    CRITICAL = "critical"


class Alert(BaseModel):
    """异常预警"""
    customer_id: str
    customer_name: str
    level: AlertLevel
    alert_type: str
    description: str
    suggested_action: str
    detected_at: str = Field(default_factory=lambda: datetime.now().isoformat())


# ── Pipeline 概览 ─────────────────────────────────────────────

class PipelineStats(BaseModel):
    """销售管道统计"""
    total_deals: int = 0
    total_value: float = 0.0
    by_stage: dict[str, int] = Field(default_factory=dict)
    avg_deal_size: float = 0.0
    win_rate: float = 0.0
    stalled_deals: int = 0
    alerts: list[Alert] = Field(default_factory=list)


class AnalysisReport(BaseModel):
    """综合分析报告"""
    customer_id: str
    intent: IntentAnalysis
    stage_assessment: dict = Field(default_factory=dict)
    followup_plan: FollowUpPlan
    alerts: list[Alert] = Field(default_factory=list)
    generated_at: str = Field(default_factory=lambda: datetime.now().isoformat())
