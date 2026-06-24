"""
LLM 客户端封装 — 支持 OpenAI 兼容 API，含 Mock 模式用于无 API Key 演示
"""
from __future__ import annotations

import json
import os
from typing import Optional

try:
    from openai import OpenAI
    _HAS_OPENAI = True
except ImportError:
    _HAS_OPENAI = False


class LLMClient:
    """LLM 调用客户端，支持 Mock 模式"""

    def __init__(self, api_key=None, base_url=None, model=None, mock_mode=False):
        self.mock_mode = mock_mode or not _HAS_OPENAI
        if not self.mock_mode:
            self.api_key = api_key or os.getenv("OPENAI_API_KEY") or os.getenv("ANTHROPIC_API_KEY")
            self.base_url = base_url or os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")
            self.model = model or os.getenv("LLM_MODEL", "gpt-4o-mini")
            if self.api_key:
                self.client = OpenAI(api_key=self.api_key, base_url=self.base_url)
            else:
                self.mock_mode = True

    def chat(self, user_message, system_prompt="你是一个专业的 B2B 销售分析助手。", temperature=0.3):
        if self.mock_mode:
            return self._mock_response(user_message)
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message},
                ],
                temperature=temperature,
            )
            return response.choices[0].message.content or ""
        except Exception as e:
            print(f"[LLM Error] {e}, falling back to mock mode")
            return self._mock_response(user_message)

    def chat_structured(self, user_message, system_prompt, output_schema, temperature=0.2):
        schema_hint = json.dumps(output_schema, ensure_ascii=False, indent=2)
        full_prompt = f"""{system_prompt}

请严格按以下 JSON Schema 输出分析结果（只输出 JSON，不要有其他文字）：
{schema_hint}

用户输入：
{user_message}"""
        text = self.chat(full_prompt, system_prompt="", temperature=temperature)
        return self._parse_json(text)

    def _parse_json(self, text):
        text = text.strip()
        if text.startswith("```"):
            text = text.split("\n", 1)[-1]
            if text.endswith("```"):
                text = text[:-3]
            text = text.strip()
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            import re
            match = re.search(r'\{.*\}', text, re.DOTALL)
            if match:
                try:
                    return json.loads(match.group())
                except json.JSONDecodeError:
                    pass
            return {"error": "JSON parse failed", "raw": text[:500]}

    def _mock_response(self, user_message):
        msg_lower = user_message.lower()

        # 根据消息内容判断是哪种分析请求
        if "应处于哪个销售阶段" in user_message:
            # 阶段判断 — 基于客户当前阶段返回合理结果
            stage = "proposal"
            if "lead" in msg_lower:
                stage = "lead"
            elif "qualified" in msg_lower:
                stage = "qualified"
            elif "discovery" in msg_lower:
                stage = "discovery"
            elif "negotiation" in msg_lower:
                stage = "negotiation"
            confidence = "high" if any(w in msg_lower for w in ["预算", "方案", "报价"]) else "medium"
            reasons = []
            if "方案" in user_message:
                reasons.append("客户已接收方案并给出反馈")
            if "价格" in user_message or "预算" in user_message:
                reasons.append("客户明确表达了预算信号")
            if "竞品" in user_message or "华为" in user_message:
                reasons.append("客户提及竞品但表达了偏好")
            if not reasons:
                reasons.append("基于历史交互和当前阶段判断")
            return json.dumps({
                "stage": stage, "confidence": confidence,
                "reasons": reasons, "should_advance": True,
            }, ensure_ascii=False)

        if "跟进" in user_message or "请生成" in user_message:
            # 跟进建议
            return json.dumps({
                "summary": "本周重点推进方案评估和竞品差异化",
                "actions": [
                    {"priority": "high", "action_type": "meeting",
                     "description": "安排方案汇报会议，邀请技术负责人参加",
                     "rationale": "客户处于方案评估阶段，需当面澄清疑问",
                     "suggested_script": "张总，我们准备了下周的方案汇报，届时会重点对比和竞品的差异点...",
                     "deadline": "3天内"},
                    {"priority": "high", "action_type": "email",
                     "description": "发送行业案例集和客户推荐信",
                     "rationale": "客户在对比供应商，案例是最有力的信任背书",
                     "suggested_script": "附上我们在XX行业的典型案例，其中XX公司与贵司情况非常相似...",
                     "deadline": "2天内"},
                    {"priority": "medium", "action_type": "proposal",
                     "description": "根据客户预算调整方案并重新报价",
                     "rationale": "客户给出了80-100万的预算范围，需做范围裁剪",
                     "suggested_script": None,
                     "deadline": "5天内"},
                ],
            }, ensure_ascii=False)

        # 默认：意图分析
        pain_points = []
        sentiment = "neutral"
        budget_signal = None
        if any(w in msg_lower for w in ["太贵", "预算", "价格", "成本", "cost"]):
            pain_points.append("价格敏感/预算限制")
            budget_signal = "客户对价格较为关注，可能存在预算限制"
        if any(w in msg_lower for w in ["竞品", "对比", "华为", "中兴", "其他"]):
            pain_points.append("正在进行竞品对比")
        if any(w in msg_lower for w in ["急需", "尽快", "紧急", "urgent"]):
            pain_points.append("需求紧迫，时间窗口有限")
            sentiment = "positive"
        if any(w in msg_lower for w in ["不错", "满意", "好用", "good"]):
            sentiment = "positive"
        if any(w in msg_lower for w in ["再看看", "考虑", "不确定", "缓一缓"]):
            sentiment = "neutral"
        if any(w in msg_lower for w in ["不行", "不满意", "不合适"]):
            sentiment = "negative"
        if not pain_points:
            pain_points.append("客户需求尚不明确，需进一步挖掘")
        return json.dumps({
            "signals": [{"type": "pain_point", "evidence": p} for p in pain_points],
            "overall_sentiment": sentiment,
            "key_pain_points": pain_points,
            "budget_indication": budget_signal,
            "timeline_indication": "暂无明确时间线信号" if "urgent" not in msg_lower else "客户有较强的时间紧迫性",
            "competitor_mentioned": [],
            "risk_factors": ["信息不足，需进一步跟进"] if len(pain_points) <= 1 else [],
        }, ensure_ascii=False, indent=2)


_client: Optional[LLMClient] = None


def get_llm_client(mock_mode=False):
    global _client
    if _client is None:
        _client = LLMClient(mock_mode=mock_mode)
    return _client
