"""月旦 —— 评测点评算子 v1

道统出处：《后汉书·许劭传》：「劭与靖俱有高名，好共核论乡党人物，
每月辄更其品题，故汝南俗有月旦评焉。」月旦其人，臧否有度。

工程映射：体系评测点评层。量规定义（维度 + 权重）、逐维评分、
加权总分、甲乙丙丁定等、评语留痕。

铭文：月旦品题，臧否有度。
"""

from __future__ import annotations

import copy
from typing import Any, Dict, List, Optional

GRADES = ((85, "甲上"), (70, "甲下"), (55, "乙"), (30, "丙"), (0, "丁"))
"""定等线：加权总分落段定等，自上而下取首段。"""


class YuedanError(Exception):
    """月旦算子业务异常。"""


class YuedanReview:
    """一次月旦评：量规定义与评分。

    - define_rubric：定维度与权重（权重和须为 1）。
    - score：逐维打分（0–10），未评维度不得定等。
    - grade：加权总分定等，附评语。
    """

    def __init__(self, subject: str) -> None:
        if not subject.strip():
            raise YuedanError("受评对象不可为空")
        self.subject = subject.strip()
        self.rubric: Dict[str, float] = {}
        self.scores: Dict[str, float] = {}
        self.events: List[Dict[str, Any]] = []

    def _log(self, kind: str, detail: Dict[str, Any]) -> None:
        self.events.append({"kind": kind, "detail": detail})

    def define_rubric(self, rubric: Dict[str, float]) -> None:
        """定量规：权重须在 (0,1] 且总和为 1。"""
        if not rubric:
            raise YuedanError("量规不可为空")
        total = sum(rubric.values())
        if abs(total - 1.0) > 1e-9:
            raise YuedanError(f"权重之和须为 1，现为 {total}")
        for dim, weight in rubric.items():
            if not dim.strip() or not (0 < weight <= 1):
                raise YuedanError(f"维度 {dim!r} 权重非法")
        self.rubric = dict(rubric)
        self._log("rubric_defined", {"dims": len(rubric)})

    def score(self, dim: str, value: float) -> None:
        """逐维打分（0–10）。未定量规或维度不在量规即拒。"""
        if dim not in self.rubric:
            raise YuedanError(f"维度 {dim!r} 不在量规之内")
        if not 0 <= value <= 10:
            raise YuedanError("评分须在 0–10 之间")
        self.scores[dim] = value
        self._log("scored", {"dim": dim, "value": value})

    def grade(self, comment: str = "") -> Dict[str, Any]:
        """定等：全维评毕方可定等。"""
        if not self.rubric:
            raise YuedanError("量规未定，无从评起")
        missing = [d for d in self.rubric if d not in self.scores]
        if missing:
            raise YuedanError(f"尚有维度未评：{missing}")
        total = sum(self.scores[d] * self.rubric[d] for d in self.rubric) * 10
        grade = next(g for floor, g in GRADES if total >= floor)
        result = {"subject": self.subject, "total": round(total, 2),
                  "grade": grade, "comment": comment.strip()}
        self._log("graded", {"total": result["total"], "grade": grade})
        return result

    def ledger(self) -> List[Dict[str, Any]]:
        """导出事件留痕（只读深拷贝）。"""
        return copy.deepcopy(self.events)
