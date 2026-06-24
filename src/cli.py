"""
CLI — AI 销售助理命令行工具
用法: python -m src.cli demo
"""
from __future__ import annotations

import json
import sys
import io
from pathlib import Path

# 修复 Windows GBK 编码问题
try:
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
except Exception:
    pass
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.models.schemas import CustomerProfile, SalesStage
from src.agents.orchestrator import SalesAgentOrchestrator

SAMPLE_CUSTOMERS = [
    CustomerProfile(id="C001", name="张总", company="远航科技", industry="智能制造",
                    role="CIO", current_stage=SalesStage.PROPOSAL, deal_size=120.0,
                    last_contact_at="2026-06-20T14:30:00",
                    notes="对方案整体认可，但对价格有疑虑"),
    CustomerProfile(id="C002", name="李经理", company="通达物流", industry="物流运输",
                    role="IT负责人", current_stage=SalesStage.DISCOVERY, deal_size=80.0,
                    last_contact_at="2026-06-22T10:00:00",
                    notes="正在对比3家供应商"),
    CustomerProfile(id="C003", name="王主任", company="明源地产", industry="房地产",
                    role="办公室主任", current_stage=SalesStage.QUALIFIED, deal_size=200.0,
                    last_contact_at="2026-06-10T09:00:00", notes=""),
]

SAMPLE_CONVERSATIONS = {
    "C001": """销售：张总您好，上次的方案您看过了吗？有什么想法？
张总：方案整体思路不错，跟我们目前的需求是匹配的。不过说实话，120万这个价格，我们内部还需要再讨论一下。
销售：理解理解，价格方面我们可以根据具体范围做一些调整。您比较关注哪些模块？
张总：主要是数据中台这块，我们现在的业务数据散在七八个系统里，确实是痛点。但你们这个实施周期要6个月，我们年底前就要上线，时间比较紧。
销售：如果在范围上做适当裁剪，3-4个月可以交付核心功能，后续再迭代。
张总：这个思路可以。对了，华为的人也来聊过，他们的方案更偏平台化，但你们的行业经验更匹配我们。
销售：是的，我们在智能制造领域有十几家客户案例，对行业痛点理解更深。
张总：好，你下周拿一个精简版的方案和排期过来，我们再详细聊一轮。预算的话，如果能控制在80-100万，我这边推进会顺利很多。""",
    "C002": """销售：李经理，上次聊完你们物流调度的问题，我整理了一些思路。
李经理：挺好的，你说说看。
销售：你们目前人工调度效率低、空载率高，我们有一个AI调度引擎可以直接接入你们的TMS，预计能降低15-20%的空载率。
李经理：这个数据有案例支撑吗？
销售：有的，我们给顺丰旗下的一个合资公司做过类似项目，空载率从32%降到了18%。
李经理：行，你发个详细的案例资料过来。我们也在看另外两家，但你们的行业案例确实更对口。下周我们CTO有空，可以安排一次技术交流。
销售：太好了，我明天把案例和方案大纲发您。""",
    "C003": """销售：王主任您好，好久不见了，最近怎么样？
王主任：还行，事情比较多。你们那个项目我记得，但我们最近内部架构在调整，可能得缓一缓。
销售：大概要调整多久呢？有什么我能帮上忙的吗？
王主任：不好说，至少一两个月吧。你先不用急，等我们这边理顺了我再联系你。
销售：好的，那您先忙，有什么需要随时找我。""",
}


def cmd_demo():
    orch = SalesAgentOrchestrator(mock_mode=True)
    print("=" * 70)
    print("  🤖 AI 销售助理 — 演示模式")
    print("=" * 70)
    for customer in SAMPLE_CUSTOMERS:
        conv = SAMPLE_CONVERSATIONS.get(customer.id, "")
        report = orch.run(customer, conv)
        print(f"\n{'─' * 60}")
        print(f"  📋 {customer.name} ({customer.company})")
        print(f"     行业: {customer.industry} | 阶段: {customer.current_stage.value} | 预估: {customer.deal_size}万")
        print(f"{'─' * 60}")
        print(f"\n  🧠 意图: 情感={report.intent.overall_sentiment}, 痛点={', '.join(report.intent.key_pain_points) or '无'}")
        if report.intent.budget_indication:
            print(f"     预算: {report.intent.budget_indication}")
        if report.intent.competitor_mentioned:
            print(f"     竞品: {', '.join(report.intent.competitor_mentioned)}")
        stage = report.stage_assessment
        print(f"\n  📊 阶段: {stage.get('stage', 'N/A')} (置信度: {stage.get('confidence', 'N/A')})")
        for r in stage.get('reasons', []):
            print(f"     └ {r}")
        fp = report.followup_plan
        print(f"\n  📝 策略: {fp.summary}")
        for i, action in enumerate(fp.actions, 1):
            print(f"     {i}. [{action.priority.upper()}] {action.description}")
        if report.alerts:
            print(f"\n  🚨 预警 ({len(report.alerts)}条):")
            for alert in report.alerts:
                print(f"     [{alert.level.value.upper()}] {alert.description}")
        else:
            print(f"\n  ✅ 无预警")
    print(f"\n{'=' * 70}")
    print("  📈 销售管道概览")
    print("=" * 70)
    summary = orch.get_pipeline_summary(SAMPLE_CUSTOMERS)
    print(f"  总商机: {summary['total_deals']} | 总金额: {summary['total_value']}万 | 平均: {summary['avg_deal_size']:.1f}万")
    print(f"  阶段分布: {summary['by_stage']}")
    print(f"  预警数: {len(summary['alerts'])} | 停滞: {summary['stalled_deals']}")
    print(f"\n  💡 设置 OPENAI_API_KEY 环境变量可使用真实 LLM 分析")


def main():
    if len(sys.argv) < 2:
        print("AI 销售助理 CLI\n用法: python -m src.cli <command>")
        print("  demo    运行演示\n  pipeline  查看Pipeline概览")
        return
    cmd = sys.argv[1]
    if cmd == "demo":
        cmd_demo()
    elif cmd == "pipeline":
        orch = SalesAgentOrchestrator(mock_mode=True)
        summary = orch.get_pipeline_summary(SAMPLE_CUSTOMERS)
        print(json.dumps(summary, ensure_ascii=False, indent=2))
    else:
        print(f"未知命令: {cmd}")


if __name__ == "__main__":
    main()
