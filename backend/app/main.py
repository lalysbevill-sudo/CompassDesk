from __future__ import annotations

from fastapi import BackgroundTasks, FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.agent.advisor import AdvisorDeps, advisor_agent
from app.config import settings
from app.memory.mem0_service import memory_service
from app.rules.governance import match_guidelines, normalize_domain_terms
from app.schemas import AdvisorTurnRequest, AdvisorTurnResponse, ClientProfile

app = FastAPI(title="CompassDesk API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok", "service": "compassdesk-backend"}


@app.post("/api/advisor/turn", response_model=AdvisorTurnResponse)
async def advisor_turn(
    payload: AdvisorTurnRequest,
    background_tasks: BackgroundTasks,
) -> AdvisorTurnResponse:
    """单轮专业问答闭环：术语归一化 -> 规则匹配 -> Mem0 召回重排 -> PydanticAI 生成 -> 异步写回软记忆。"""
    normalized = normalize_domain_terms(payload.message)
    guidelines = match_guidelines(normalized)
    recalled = memory_service.search_soft_memories(user_id=payload.user_id, query=normalized)

    # MVP 骨架：后续替换为 PostgreSQL 客户硬事实真源查询
    profile = ClientProfile(user_id=payload.user_id)
    deps = AdvisorDeps(profile=profile, soft_memories=recalled, guidelines=guidelines)

    if settings.llm_api_key:
        result = await advisor_agent.run(normalized, deps=deps)
        reply = str(result.output)
    else:
        reply = (
            f"[演示模式：未配置 LLM_API_KEY] 已完成术语归一化与规则匹配（命中 {len(guidelines)} 条规则）。"
            f"归一化问题：{normalized}"
        )

    background_tasks.add_task(
        memory_service.add_turn_memories,
        payload.user_id,
        payload.session_id,
        payload.message,
        reply,
    )

    return AdvisorTurnResponse(
        reply=reply,
        normalized_query=normalized,
        applied_guidelines=[g.id for g in guidelines],
        recalled_memories=recalled,
    )
