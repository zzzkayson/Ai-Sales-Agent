"""
异常预警 Agent — 监控销售管道中的异常信号
规则引擎 + LLM 混合模式
"""
from __future__ import annotations

from datetime import datetime
from ..models.schemas import CustomerProfile, Alert, AlertLevel, SalesStage


class AlertDetectorAgent:
    """异常预警 Agent"""

    STALL_THRESHOLDS = {
        SalesStage.LEAD: 7,
        SalesStage.QUALIFIED: 14,
        SalesStage.DISCOVERY: 21,
        SalesStage.PROPOSAL: 14,
        SalesStage.NEGOTIATION: 7,
    }

    def detect(self, customer, intent=None, use_llm=False):
        alerts = []
        # 规则1: 商机停滞检测
        stall = self._check_stall(customer)
        if stall:
            alerts.append(stall)
        # 规则2: 高价值商机缺乏跟进
        if customer.deal_size and customer.deal_size > 50:
            if not customer.last_contact_at:
                alerts.append(Alert(
                    customer_id=customer.id, customer_name=customer.name,
                    level=AlertLevel.WARNING, alert_type="high_value_stalled",
                    description=f"高价值商机({customer.deal_size}万)缺少最近联系记录",
                    suggested_action="建议在24小时内进行电话或会议跟进",
                ))
        # 规则3: 意向情感检测
        if intent and intent.overall_sentiment == "negative":
            alerts.append(Alert(
                customer_id=customer.id, customer_name=customer.name,
                level=AlertLevel.CRITICAL, alert_type="sentiment_drop",
                description=f"客户情绪负面，风险因素: {', '.join(intent.risk_factors)}",
                suggested_action="立即了解客户不满原因，考虑升级处理或调整方案",
            ))
        # 规则4: 竞品威胁
        if intent and intent.competitor_mentioned:
            alerts.append(Alert(
                customer_id=customer.id, customer_name=customer.name,
                level=AlertLevel.WARNING, alert_type="competitor_threat",
                description=f"客户提及竞品: {', '.join(intent.competitor_mentioned)}",
                suggested_action="准备竞品对比材料，梳理差异化优势，主动约客户做方案汇报",
            ))
        return alerts

    def _check_stall(self, customer):
        if not customer.last_contact_at:
            return Alert(
                customer_id=customer.id, customer_name=customer.name,
                level=AlertLevel.WARNING, alert_type="no_contact_record",
                description="无最近联系记录", suggested_action="安排初次电话或拜访",
            )
        try:
            last_contact = datetime.fromisoformat(customer.last_contact_at)
            days_since = (datetime.now() - last_contact).days
        except (ValueError, TypeError):
            return None
        threshold = self.STALL_THRESHOLDS.get(customer.current_stage, 14)
        if days_since > threshold:
            level = AlertLevel.CRITICAL if days_since > threshold * 2 else AlertLevel.WARNING
            return Alert(
                customer_id=customer.id, customer_name=customer.name,
                level=level, alert_type="stalled",
                description=f"商机停滞 {days_since} 天（阶段: {customer.current_stage.value}, 阈值: {threshold}天）",
                suggested_action=f"已超过跟进周期 {days_since - threshold} 天，建议立即安排客户沟通",
            )
        return None
