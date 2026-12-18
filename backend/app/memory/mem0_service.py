from __future__ import annotations

import logging
from typing import Any

from app.config import settings

logger = logging.getLogger(__name__)

# 核心架构护栏：约束 Mem0 只抽“软记忆”，禁止覆写 PostgreSQL 里的硬事实真源
SOFT_MEMORY_EXTRACTION_PROMPT = """
你是专业顾问平台的长期软记忆提取器。
只提取以下信息：
1. 用户的个人偏好、意愿强弱与前提条件（如地区偏好、预算顾虑、职业倾向）；
2. 用户的沟通习惯、长期目标、历史纠结点与非结构化背景补充。

严禁提取或覆写以下硬事实字段（它们由结构化业务表与人工确认卡片独占管理）：
- 精确均分/GPA、精确语言总分与小分、已锁定的正式案卷/选校单状态。

以简明中文短句输出，每条记忆只表达一个独立事实或偏好。
""".strip()


class MemoryService:
    """Mem0 OSS 封装：pgvector 存储 + VoyageAI 向量与重排 + 软记忆边界约束。"""

    def __init__(self) -> None:
        self._memory: Any | None = None
        self._voyage_client: Any | None = None

    def _ensure_initialized(self) -> Any | None:
        if self._memory is not None:
            return self._memory
        if not settings.llm_api_key:
            logger.info("LLM_API_KEY 未配置，Mem0 软记忆层运行在降级空实现模式。")
            return None

        from mem0 import Memory

        config: dict[str, Any] = {
            "vector_store": {
                "provider": "pgvector",
                "config": {
                    "connection_string": settings.database_url,
                    "collection_name": "compassdesk_soft_memories",
                    "embedding_model_dims": settings.voyage_embed_dims,
                    "hnsw": True,
                },
            },
            "llm": {
                "provider": "openai",
                "config": {
                    "model": settings.mem0_llm_model,
                    "api_key": settings.llm_api_key,
                    "temperature": 0.1,
                    **({"openai_base_url": settings.llm_base_url} if settings.llm_base_url else {}),
                },
            },
            "embedder": {
                "provider": "openai",
                "config": {
                    "model": settings.voyage_embed_model,
                    "api_key": settings.voyage_api_key or settings.llm_api_key,
                    "openai_base_url": "https://api.voyageai.com/v1"
                    if settings.voyage_api_key
                    else settings.llm_base_url,
                    "embedding_dims": settings.voyage_embed_dims,
                },
            },
            "custom_fact_extraction_prompt": SOFT_MEMORY_EXTRACTION_PROMPT,
        }
        self._memory = Memory.from_config(config)

        if settings.voyage_api_key:
            import voyageai

            self._voyage_client = voyageai.Client(api_key=settings.voyage_api_key)

        return self._memory

    def search_soft_memories(self, user_id: str, query: str, limit: int = 5) -> list[str]:
        """按 user_id 召回软记忆，并优先用 VoyageAI rerank-3 做精排。"""
        memory = self._ensure_initialized()
        if memory is None:
            return []

        raw = memory.search(query=query, user_id=user_id, limit=max(limit * 2, 8))
        items = raw.get("results", []) if isinstance(raw, dict) else raw
        docs = [item["memory"] for item in items if isinstance(item, dict) and item.get("memory")]
        if not docs:
            return []

        if self._voyage_client and len(docs) > 1:
            try:
                reranked = self._voyage_client.rerank(
                    query=query,
                    documents=docs,
                    model=settings.voyage_rerank_model,
                    top_k=limit,
                )
                return [r.document for r in reranked.results]
            except Exception as exc:  # pragma: no cover
                logger.warning("VoyageAI rerank 失败，回退向量初排结果: %s", exc)

        return docs[:limit]

    def add_turn_memories(
        self,
        user_id: str,
        session_id: str,
        user_message: str,
        assistant_reply: str,
    ) -> None:
        """在 FastAPI BackgroundTasks 中异步调用，不阻塞前端流式响应。"""
        memory = self._ensure_initialized()
        if memory is None:
            return

        messages = [
            {"role": "user", "content": user_message},
            {"role": "assistant", "content": assistant_reply},
        ]
        memory.add(
            messages,
            user_id=user_id,
            run_id=session_id,
            metadata={"layer": "soft_memory"},
        )


memory_service = MemoryService()
