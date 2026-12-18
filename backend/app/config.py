from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """CompassDesk 后端运行时配置。所有密钥仅通过环境变量注入。"""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_env: str = "development"
    cors_origins: list[str] = ["http://localhost:3000"]

    # PostgreSQL + pgvector（业务真源表与 Mem0 共享同一实例）
    database_url: str = "postgresql://compass:compass@localhost:5432/compassdesk"

    # 主对话大模型（支持 OpenAI 兼容协议，如 DeepSeek / Qwen / OpenAI）
    llm_model: str = "openai:gpt-4o-mini"
    llm_api_key: str = ""
    llm_base_url: str | None = None

    # Mem0 后台异步抽取使用的轻量模型
    mem0_llm_model: str = "gpt-4o-mini"

    # VoyageAI 向量与重排（默认使用免费额度充裕的 voyage-4 / rerank-3 系列）
    voyage_api_key: str = ""
    voyage_embed_model: str = "voyage-4"
    voyage_embed_dims: int = 1024
    voyage_rerank_model: str = "rerank-3"


settings = Settings()
