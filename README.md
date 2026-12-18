# CompassDesk

面向专业领域的**有状态问答与长期顾问平台**（CopilotKit + PydanticAI + FastAPI + Mem0 + VoyageAI + PostgreSQL/pgvector）。

## 核心架构原则

1. **双层记忆严格分离**：
   - **硬事实真源层（PostgreSQL 结构化表）**：零容错业务字段、字段来源与人工确认锁定状态，绝不由 Mem0 自动覆盖。
   - **软记忆层（Mem0 OSS + pgvector + VoyageAI）**：存储个人偏好、顾虑、沟通习惯与长周期背景碎片；向量化默认使用 `voyage-4`（1024 维），召回后使用 `rerank-3` 精排；写入通过 FastAPI `BackgroundTasks` 异步执行，不阻塞前端流式响应。
2. **专家规则治理（轻量化吸收 Parlant 思想）**：
   - `backend/app/rules/governance.py` 负责领域黑话归一化（Glossary）与按意图动态注入精简规则（Guidelines），避免塞入数万字大 Prompt。
3. **前后端交互解耦**：
   - 前端基于 **Next.js + CopilotKit**，承接左侧对话流、右侧结构化档案视图与人类确认（HITL）交互卡片。

## 快速启动

```bash
cp .env.example .env
docker compose up -d
```

### 后端
```bash
cd backend
pip install -e ".[dev]"
uvicorn app.main:app --reload --port 8000
```

### 前端
```bash
cd frontend
npm install
npm run dev
```
