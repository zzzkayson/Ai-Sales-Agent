"""
跟进建议生成 Agent — 根据客户阶段和意图生成个性化跟进方案
"""
from __future__ import annotations

from ..models.schemas import CustomerProfile, FollowUpPlan, FollowUpAction, SalesStage
from ..utils.llm_client import get_llm_client

SYSTEM_PROMPT = """你是 B2B 销售策略顾问，专精于设计客户下一步跟进方案。
建议需要：1.具体可执行 2.有策略逻辑 3.带话术模板 4.体现推进节奏
按优先级 high/medium/low 排序，每次输出 3-5 项行动。"""


class FollowUpGeneratorAgent:
    """跟进建议生成 Agent"""

    def __init__(self, mock_mode=False):
        self.llm = get_llm_client(mock_mode=mock_mode)

    def generate(self, customer, intent=None, stage_result=None):
        target_stage = (
            SalesStage(stage_result.get("stage", customer.current_stage.value))
            if stage_result else customer.current_stage
        )
        intent_str = ""
        if intent:
            sentiment = intent.overall_sentiment
            pains = "; ".join(intent.key_pain_points)
            risks = "; ".join(intent.risk_factors)
            intent_str = f"客户意图：情感={sentiment}, 痛点={pains}, 风险={risks}, 竞品={', '.join(intent.competitor_mentioned) or '无'}"

        stage_info = ""
        if stage_result:
            stage_info = f"阶段判断：{stage_result.get('stage')}（置信度: {stage_result.get('confidence')}）"

        user_message = f"""客户：{customer.company} | {customer.industry} | {customer.role or '未知角色'}
当前阶段: {customer.current_stage.value} → 目标: {target_stage.value}
预估金额: {customer.deal_size or '未知'}万 | 最近联系: {customer.last_contact_at or '未知'}
{intent_str}\n{stage_info}

请生成个性化跟进计划（3-5项行动），按优先级排序。"""

        result = self.llm.chat_structured(
            user_message=user_message,
            system_prompt=SYSTEM_PROMPT,
            output_schema={
                "summary": "string",
                "actions": [{
                    "priority": "string (high/medium/low)",
                    "action_type": "string",
                    "description": "string",
                    "rationale": "string",
                    "suggested_script": "string (optional)",
                    "deadline": "string (optional)",
                }],
            },
        )
        if "error" in result:
            return FollowUpPlan(customer_id=customer.id, current_stage=customer.current_stage,
                               target_stage=target_stage, actions=[], summary="AI 分析暂不可用。")
        actions = [FollowUpAction(**a) for a in result.get("actions", [])]
        return FollowUpPlan(customer_id=customer.id, current_stage=customer.current_stage,
                            target_stage=target_stage, actions=actions, summary=result.get("summary", ""))
