from __future__ import annotations

from typing import Literal
from pydantic import BaseModel, Field


class ProfileField(BaseModel):
    """带来源与确认状态的硬事实字段，未知一律留 None，禁止用 0 占位。"""

    value: str | float | None = None
    source: Literal["self_report", "document", "user_confirmed"] = "self_report"
    confirmed: bool = False


class ConflictItem(BaseModel):
    """自述与材料数值冲突项，推送到前端 CopilotKit 卡片由用户一键拍板。"""

    field_name: str
    label: str
    self_report_value: str
    document_value: str


class ClientProfile(BaseModel):
    """客户硬事实真源档案（PostgreSQL 唯一可写 Owner，不交由 Mem0 自动覆写）。"""

    user_id: str
    background_summary: str = ""
    confirmed_facts: dict[str, ProfileField] = Field(default_factory=dict)
    pending_conflicts: list[ConflictItem] = Field(default_factory=list)
    unknown_gaps: list[str] = Field(default_factory=list)


class AdvisorTurnRequest(BaseModel):
    user_id: str
    session_id: str
    message: str


class AdvisorTurnResponse(BaseModel):
    reply: str
    normalized_query: str
    applied_guidelines: list[str]
    recalled_memories: list[str]
