"""
Agent 编排器 — AI 销售助理的核心调度层
Pipeline 模式：意图分析 → 阶段判断 → 跟进生成 → 预警检测
"""
from __future__ import annotations

from datetime import datetime

from .intent_analyzer import IntentAnalyzerAgent
from .stage_detector import StageDetectorAgent
from .followup_generator import FollowUpGeneratorAgent
from .alert_detector import AlertDetectorAgent
from ..models.schemas import CustomerProfile, AnalysisReport, PipelineStats


class SalesAgentOrchestrator:
    """AI 销售助理编排器"""

    def __init__(self, mock_mode=False):
        self.intent_agent = IntentAnalyzerAgent(mock_mode=mock_mode)
        self.stage_agent = StageDetectorAgent(mock_mode=mock_mode)
        self.followup_agent = FollowUpGeneratorAgent(mock_mode=mock_mode)
        self.alert_agent = AlertDetectorAgent()

    def run(self, customer, conversation):
        """执行完整分析流水线：意图→阶段→跟进→预警"""
        context = {"company": customer.company, "industry": customer.industry,
                   "role": customer.role, "stage": customer.current_stage.value,
                   "deal_size": customer.deal_size}
        intent = self.intent_agent.analyze(conversation, context)
        stage_result = self.stage_agent.detect(customer, intent)
        followup = self.followup_agent.generate(customer, intent, stage_result)
        alerts = self.alert_agent.detect(customer, intent)
        return AnalysisReport(
            customer_id=customer.id, intent=intent,
            stage_assessment=stage_result, followup_plan=followup,
            alerts=alerts, generated_at=datetime.now().isoformat(),
        )

    def run_batch(self, customers, conversations):
        return [self.run(c, conversations.get(c.id, "")) for c in customers]

    def get_pipeline_summary(self, customers):
        stats = PipelineStats()
        stats.total_deals = len(customers)
        stats.total_value = sum(c.deal_size or 0 for c in customers)
        stats.avg_deal_size = stats.total_value / max(stats.total_deals, 1)
        for c in customers:
            stage = c.current_stage.value
            stats.by_stage[stage] = stats.by_stage.get(stage, 0) + 1
        won = stats.by_stage.get("closed_won", 0)
        lost = stats.by_stage.get("closed_lost", 0)
        closed = won + lost
        stats.win_rate = won / max(closed, 1)
        for c in customers:
            stats.alerts.extend(self.alert_agent.detect(c))
        stats.stalled_deals = len([a for a in stats.alerts if a.alert_type == "stalled"])
        return stats.model_dump()
