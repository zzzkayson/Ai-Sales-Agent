"""
客户阶段判断 Agent — 使用 BANT 框架判断销售漏斗阶段
"""
from __future__ import annotations

from ..models.schemas import SalesStage, CustomerProfile
from ..utils.llm_client import get_llm_client

SYSTEM_PROMPT = """你是 B2B 销售漏斗管理专家。
根据客户信息和最近沟通记录，判断客户处于哪个销售阶段。

七阶段漏斗：
- lead: 初步接触，未验证意向
- qualified: 已验证 BANT（预算+需求+决策权+时间线）
- discovery: 深入挖掘需求阶段
- proposal: 已提交方案或报价
- negotiation: 价格/条款谈判中
- closed_won: 已成交
- closed_lost: 已丢单

给出阶段、置信度、2-3条判断依据。"""


class StageDetectorAgent:
    """客户阶段判断 Agent"""

    def __init__(self, mock_mode=False):
        self.llm = get_llm_client(mock_mode=mock_mode)

    def detect(self, customer, intent=None):
        intent_str = ""
        if intent:
            intent_str = f"""
最近意图分析：
- 整体情感: {intent.overall_sentiment}
- 关键痛点: {', '.join(intent.key_pain_points)}
- 预算信号: {intent.budget_indication or '无'}
- 时间线: {intent.timeline_indication or '无'}
- 风险因素: {', '.join(intent.risk_factors) or '无'}"""

        user_message = f"""客户信息：
- 公司: {customer.company} | 行业: {customer.industry}
- 对接人角色: {customer.role or '未知'}
- 当前阶段: {customer.current_stage.value}
- 历史联系次数: {len(customer.contact_history)}
- 预估金额: {customer.deal_size or '未知'}万元
- 最近联系时间: {customer.last_contact_at or '未知'}
{intent_str}

请判断该客户当前应处于哪个销售阶段。"""

        result = self.llm.chat_structured(
            user_message=user_message,
            system_prompt=SYSTEM_PROMPT,
            output_schema={
                "stage": "string",
                "confidence": "string (high/medium/low)",
                "reasons": ["string"],
                "should_advance": "boolean",
            },
        )
        if "error" in result:
            return {"stage": customer.current_stage.value, "confidence": "low",
                    "reasons": ["无法获取 AI 分析结果"], "should_advance": False}
        # mock 模式下可能返回非标准字段，只提取需要的字段
        return {
            "stage": result.get("stage", customer.current_stage.value),
            "confidence": result.get("confidence", "medium"),
            "reasons": result.get("reasons", ["基于当前阶段判断"]),
            "should_advance": result.get("should_advance", False),
        }

    def suggest_next_stage(self, current_stage):
        flow = {
            SalesStage.LEAD: SalesStage.QUALIFIED,
            SalesStage.QUALIFIED: SalesStage.DISCOVERY,
            SalesStage.DISCOVERY: SalesStage.PROPOSAL,
            SalesStage.PROPOSAL: SalesStage.NEGOTIATION,
            SalesStage.NEGOTIATION: SalesStage.CLOSED_WON,
        }
        return flow.get(current_stage, current_stage)
