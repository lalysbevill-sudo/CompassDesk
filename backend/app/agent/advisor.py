from __future__ import annotations

from dataclasses import dataclass
from pydantic_ai import Agent, RunContext

from app.config import settings
from app.rules.governance import Guideline
from app.schemas import ClientProfile


@dataclass
class AdvisorDeps:
    profile: ClientProfile
    soft_memories: list[str]
    guidelines: list[Guideline]


advisor_agent = Agent(
    model=settings.llm_model,
    deps_type=AdvisorDeps,
    system_prompt=(
        "你是 CompassDesk 专业领域顾问。回答必须克制、有理有据、"
        "严格遵守注入的硬事实档案与业务规则，绝不编造数据。"
    ),
)


@advisor_agent.system_prompt
def inject_governance_and_context(ctx: RunContext[AdvisorDeps]) -> str:
    deps = ctx.deps
    rules_text = "\n".join(f"- [{g.id}] {g.instruction}" for g in deps.guidelines) or "无"
    memories_text = "\n".join(f"- {m}" for m in deps.soft_memories) or "暂无历史软记忆"
    facts_text = (
        "\n".join(
            f"- {k}: {v.value} (来源: {v.source}, 已确认: {v.confirmed})"
            for k, v in deps.profile.confirmed_facts.items()
        )
        or "暂无已确认硬事实"
    )
    return (
        f"## 本轮命中的业务规则\n{rules_text}\n\n"
        f"## 客户硬事实真源（PostgreSQL）\n{facts_text}\n\n"
        f"## 客户长期软记忆（Mem0 + VoyageAI Rerank）\n{memories_text}"
    )
