"""
客户意图分析 Agent — 从销售对话中提取意向信号
"""
from __future__ import annotations

import json
from ..models.schemas import IntentAnalysis
from ..utils.llm_client import get_llm_client

SYSTEM_PROMPT = """你是 B2B 销售场景的客户意图分析专家。
从销售与客户的对话记录中提取关键的意向信号。

识别以下信号类型：
1. pain_point - 客户表达的痛点或业务问题
2. budget - 预算相关信号（金额、决策流程、审批层级）
3. timeline - 时间线信号
4. decision_maker - 决策权信号
5. competitor - 竞品提及
6. positive - 积极信号
7. negative - 消极信号

输出 JSON 格式。"""


class IntentAnalyzerAgent:
    """客户意图分析 Agent"""

    def __init__(self, mock_mode=False):
        self.llm = get_llm_client(mock_mode=mock_mode)

    def analyze(self, conversation, customer_context=None):
        context_str = json.dumps(customer_context or {}, ensure_ascii=False)
        user_message = f"客户背景：\n{context_str}\n\n销售对话记录：\n{conversation}\n\n请分析对话中的客户意向信号。"
        result = self.llm.chat_structured(
            user_message=user_message,
            system_prompt=SYSTEM_PROMPT,
            output_schema={
                "signals": [{"type": "string", "evidence": "string"}],
                "overall_sentiment": "string",
                "key_pain_points": ["string"],
                "budget_indication": "string or null",
                "timeline_indication": "string or null",
                "competitor_mentioned": ["string"],
                "risk_factors": ["string"],
            },
        )
        return IntentAnalysis(**result) if "error" not in result else IntentAnalysis()

    def batch_analyze(self, conversations):
        return [self.analyze(c["text"], c.get("context")) for c in conversations]
