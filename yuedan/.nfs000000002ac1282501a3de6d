"""月旦·木桶合成器（v2 新增）

六域档位输入 → 木桶最低域总档 → 报告骨架生成。

对应《平台原生实力深度评测规范》定版口径：
- 刻度：A/B/C/D±半档四档制，档位有序可比较；
- 合成：总档取六域最低档，短板即形态；
- 产出：评测报告 = 六域分档 + 总档 + 证据链 + 最终形态三问。

铭文：月旦品题，臧否有度。
"""

from __future__ import annotations

import json
from datetime import datetime
from typing import Any, Dict, List, Optional

from yuedan.domains import DomainResult

GRADE_ORDER = ["D-", "D", "D+", "C-", "C", "C+", "B-", "B", "B+", "A-", "A"]
"""档位有序表：下标越小档位越低。"""

DOMAIN_NAMES = ["内核架构", "源码工程", "运行态", "编排闭环", "进化能力", "治理安全"]
"""规范定版六域，顺序即 ①–⑥。"""


class SynthesisError(Exception):
    """合成器业务异常。"""


def validate_grade(grade: str) -> str:
    g = grade.strip()
    if g not in GRADE_ORDER:
        raise SynthesisError(f"档位 {grade!r} 非法，须为 A/B/C/D±半档之一")
    return g


class BarrelSynthesizer:
    """木桶合成器：六域档位 → 总档（最低域）→ 报告骨架。"""

    def __init__(self, grades: Optional[Dict[str, str]] = None,
                 results: Optional[List[DomainResult]] = None) -> None:
        self._grades: Dict[str, str] = {}
        self._results: Dict[str, DomainResult] = {}
        if grades and results:
            raise SynthesisError("grades 与 results 二选一，不同时给")
        if grades:
            for name, grade in grades.items():
                self.set_grade(name, grade)
        if results:
            for r in results:
                self.set_result(r)

    def set_grade(self, name: str, grade: str) -> None:
        if name not in DOMAIN_NAMES:
            raise SynthesisError(f"评测域 {name!r} 不在六域之内")
        self._grades[name] = validate_grade(grade)

    def set_result(self, result: DomainResult) -> None:
        if result.name not in DOMAIN_NAMES:
            raise SynthesisError(f"评测域 {result.name!r} 不在六域之内")
        self._grades[result.name] = validate_grade(result.grade)
        self._results[result.name] = result

    def missing(self) -> List[str]:
        return [d for d in DOMAIN_NAMES if d not in self._grades]

    def total_grade(self) -> str:
        """木桶定档：总档取六域最低档。六域未齐不得定档。"""
        missing = self.missing()
        if missing:
            raise SynthesisError(f"六域未齐，缺 {missing}，不得定档")
        return min(self._grades.values(), key=GRADE_ORDER.index)

    def lowest_domains(self) -> List[str]:
        total = self.total_grade()
        return [d for d in DOMAIN_NAMES if self._grades[d] == total]

    def report_skeleton(self, subject: str, edition: str = "标准版",
                        three_questions: Optional[Dict[str, str]] = None) -> Dict[str, Any]:
        """生成报告骨架：六域分档 + 总档 + 证据链 + 最终形态三问。"""
        total = self.total_grade()
        domains = []
        for name in DOMAIN_NAMES:
            result = self._results.get(name)
            entry: Dict[str, Any] = {
                "name": name,
                "grade": self._grades[name],
                "evidence": [e.to_dict() for e in result.evidence] if result else [],
                "reason": result.reason if result else "",
            }
            domains.append(entry)
        return {
            "subject": subject,
            "edition": edition,
            "date": datetime.now().strftime("%Y-%m-%d"),
            "domains": domains,
            "total_grade": total,
            "lowest_domains": self.lowest_domains(),
            "three_questions": {
                "capability_ceiling": (three_questions or {}).get("capability_ceiling", ""),
                "weakness": (three_questions or {}).get("weakness", ""),
                "evolution_potential": (three_questions or {}).get("evolution_potential", ""),
            },
            "note": "档位为 A/B/C/D±半档四档制；总档取六域最低档，短板即形态。",
        }

    def to_json(self, subject: str, edition: str = "标准版",
                three_questions: Optional[Dict[str, str]] = None, indent: int = 2) -> str:
        return json.dumps(self.report_skeleton(subject, edition, three_questions),
                          ensure_ascii=False, indent=indent)
