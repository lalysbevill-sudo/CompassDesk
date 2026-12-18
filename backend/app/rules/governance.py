from __future__ import annotations

from dataclasses import dataclass
from typing import Callable


# 吸收 Parlant Glossary 思想：在进入 LLM 前用确定性代码完成领域黑话归一化
DOMAIN_GLOSSARY: dict[str, str] = {
    "大金科": "香港大学金融科技硕士（HKU MSc FinTech）",
    "港三": "香港大学 / 香港中文大学 / 香港科技大学",
    "王爱曼华": "KCL / 爱丁堡大学 / 曼彻斯特大学 / 华威大学",
}


def normalize_domain_terms(text: str) -> str:
    """将用户输入中的领域简称/黑话补充标准全称，避免模型误判。"""
    normalized = text
    for alias, canonical in DOMAIN_GLOSSARY.items():
        if alias in normalized and canonical not in normalized:
            normalized = normalized.replace(alias, f"{alias}（{canonical}）")
    return normalized


@dataclass(frozen=True)
class Guideline:
    """吸收 Parlant Guidelines 思想：条件-动作规则，按轮次动态注入而非整本手册塞入 Prompt。"""

    id: str
    condition: Callable[[str], bool]
    instruction: str


GUIDELINES: list[Guideline] = [
    Guideline(
        id="fact_vs_gap",
        condition=lambda _: True,
        instruction="严格区分已确认事实、个人偏好与未知缺口；档案中为空的字段绝不猜默认值或填 0。",
    ),
    Guideline(
        id="no_fabrication",
        condition=lambda msg: any(k in msg for k in ("简历", "CV", "经历", "润色", "改写")),
        instruction="简历优化严禁编造数据与职责；遵循反编造红线，准确校准动词分量，不夸大协助为独立主导。",
    ),
    Guideline(
        id="evidence_balance",
        condition=lambda msg: any(k in msg for k in ("选校", "定校", "冲", "稳", "保", "录取", "项目")),
        instruction="选校评估必须先核对客观硬门槛，并同时参考同背景录取与拒信正反案例，不编造黑盒匹配度分数。",
    ),
]


def match_guidelines(message: str) -> list[Guideline]:
    return [g for g in GUIDELINES if g.condition(message)]
