"""月旦·六域评测算子（v2 新增）

对应《平台原生实力深度评测规范》四维六域框架，每域一个最小可复算算子：

- ① 内核架构：依赖方向无环检测 + 接口契约覆盖率（DependencyAudit）
- ② 源码工程：文档覆盖率 + 构建复现 + 测试通过率（SourceEngineeringAudit）
- ③ 运行态：时延采样 + 故障注入恢复（RuntimeProbe）
- ④ 编排闭环：发起→执行→反馈→修正逐环追踪（OrchestrationLoop）
- ⑤ 进化能力：喂新任务测进化 + 版本历史审计（EvolutionAudit）
- ⑥ 治理安全：安全扫描 + 权限矩阵 + 留痕链核验（GovernanceAudit）

每个算子输出 DomainResult：档位（A/B/C/D±半档）+ 可复算证据链。
证据来源分三档：self_tested（本方实测）/ self_reported（自报未复现）/ public（公开资料）。

铭文：月旦品题，臧否有度。
"""

from __future__ import annotations

import hashlib
import json
import re
import time
from typing import Any, Callable, Dict, List, Optional

EVIDENCE_SOURCES = ("self_tested", "self_reported", "public")
"""证据来源三档：本方实测 / 自报未复现 / 公开资料。"""


class YuedanDomainError(Exception):
    """六域评测算子业务异常。"""


class Evidence:
    """一条证据：主张 + 来源 + 可复算性。"""

    def __init__(self, claim: str, source: str = "self_tested",
                 verifiable: bool = True, detail: Optional[Dict[str, Any]] = None) -> None:
        if source not in EVIDENCE_SOURCES:
            raise YuedanDomainError(f"证据来源须为 {EVIDENCE_SOURCES}，现为 {source!r}")
        if not claim.strip():
            raise YuedanDomainError("证据主张不可为空")
        self.claim = claim.strip()
        self.source = source
        self.verifiable = bool(verifiable)
        if detail is None:
            self.detail: Dict[str, Any] = {}
        elif isinstance(detail, dict):
            self.detail = dict(detail)
        else:
            self.detail = {"records": detail}

    def to_dict(self) -> Dict[str, Any]:
        return {"claim": self.claim, "source": self.source,
                "verifiable": self.verifiable, "detail": self.detail}


class DomainResult:
    """单域评测结果：档位 + 证据链 + 定档理由。"""

    def __init__(self, domain_no: int, name: str, grade: str,
                 evidence: List[Evidence], reason: str = "") -> None:
        self.domain_no = domain_no
        self.name = name
        self.grade = grade
        self.evidence = list(evidence)
        self.reason = reason

    def to_dict(self) -> Dict[str, Any]:
        return {"domain_no": self.domain_no, "name": self.name, "grade": self.grade,
                "evidence": [e.to_dict() for e in self.evidence], "reason": self.reason}


# ---------------------------------------------------------------------------
# ① 内核架构：依赖方向无环检测 + 接口契约覆盖率
# ---------------------------------------------------------------------------

class DependencyAudit:
    """内核架构审计：模块依赖图无环检测与接口契约覆盖。

    - add_module / add_dependency：建依赖图。
    - has_cycle / cycle_path：三色标记 DFS 找环。
    - contract_coverage：接口契约覆盖率（已声明契约的模块占比）。
    - evaluate：无环且覆盖率达标升档，有环压档。
    """

    def __init__(self) -> None:
        self._graph: Dict[str, List[str]] = {}
        self._contracts: Dict[str, bool] = {}

    def add_module(self, name: str, has_contract: bool = False) -> None:
        if not name.strip():
            raise YuedanDomainError("模块名不可为空")
        self._graph.setdefault(name.strip(), [])
        self._contracts[name.strip()] = bool(has_contract)

    def add_dependency(self, src: str, dst: str) -> None:
        if src not in self._graph or dst not in self._graph:
            raise YuedanDomainError("依赖两端须均为已登记模块")
        if dst not in self._graph[src]:
            self._graph[src].append(dst)

    def cycle_path(self) -> List[str]:
        """返回找到的一条环路径（无环返回空表）。"""
        WHITE, GRAY, BLACK = 0, 1, 2
        color = {m: WHITE for m in self._graph}
        parent: Dict[str, Optional[str]] = {}

        def dfs(node: str) -> Optional[str]:
            color[node] = GRAY
            for nxt in self._graph[node]:
                if color[nxt] == GRAY:
                    parent[nxt] = node
                    return nxt
                if color[nxt] == WHITE:
                    parent[nxt] = node
                    found = dfs(nxt)
                    if found is not None:
                        return found
            color[node] = BLACK
            return None

        for m in self._graph:
            if color[m] == WHITE:
                parent[m] = None
                start = dfs(m)
                if start is not None:
                    # 回溯出环路径
                    path, cur = [], start
                    while cur is not None:
                        path.append(cur)
                        cur = parent.get(cur)
                        if cur == start:
                            break
                    return list(reversed(path))
        return []

    def has_cycle(self) -> bool:
        return bool(self.cycle_path())

    def contract_coverage(self) -> float:
        if not self._contracts:
            raise YuedanDomainError("依赖图未建，无从算覆盖率")
        covered = sum(1 for ok in self._contracts.values() if ok)
        return covered / len(self._contracts)

    def evaluate(self) -> DomainResult:
        if not self._graph:
            raise YuedanDomainError("依赖图未建，无从评起")
        cycle = self.cycle_path()
        coverage = self.contract_coverage()
        evidence = [
            Evidence(f"依赖图 {len(self._graph)} 模块，环检测={'有环' if cycle else '无环'}",
                     detail={"cycle": cycle}),
            Evidence(f"接口契约覆盖率 {coverage:.0%}", detail={"coverage": coverage}),
        ]
        if cycle:
            grade, reason = "C-", "依赖存在环，架构分层被破坏，压档"
        elif coverage >= 0.9:
            grade, reason = "A", "无环且契约覆盖充分"
        elif coverage >= 0.7:
            grade, reason = "B", "无环，契约覆盖尚可"
        elif coverage >= 0.5:
            grade, reason = "C", "无环，契约覆盖不足"
        else:
            grade, reason = "D", "契约覆盖严重缺失"
        return DomainResult(1, "内核架构", grade, evidence, reason)


# ---------------------------------------------------------------------------
# ② 源码工程：文档覆盖率 + 构建复现 + 测试通过率
# ---------------------------------------------------------------------------

class SourceEngineeringAudit:
    """源码工程审计：文档覆盖率、构建复现记录、测试通过率。

    - add_source：登记模块源码（自动统计公开定义的文档覆盖）。
    - record_build：记录一次从零构建是否成功。
    - record_tests：记录测试通过数与总数。
    - evaluate：三项可测锚全部出数定档。
    """

    _DEF_RE = re.compile(r"^\s*def\s+(\w+)|^\s*class\s+(\w+)", re.M)

    def __init__(self) -> None:
        self._sources: Dict[str, str] = {}
        self._builds: List[bool] = []
        self._tests: Optional[Dict[str, int]] = None

    def add_source(self, name: str, code: str) -> None:
        if not name.strip():
            raise YuedanDomainError("模块名不可为空")
        self._sources[name.strip()] = code

    def docstring_coverage(self) -> float:
        if not self._sources:
            raise YuedanDomainError("未登记源码，无从算文档覆盖率")
        total, covered = 0, 0
        for code in self._sources.values():
            for match in self._DEF_RE.finditer(code):
                name = match.group(1) or match.group(2)
                if name.startswith("_"):
                    continue
                total += 1
                # 定义行后 3 行内出现三引号即视为有文档
                tail = code[match.end():match.end() + 200]
                if '"""' in tail or "'''" in tail:
                    covered += 1
        return covered / total if total else 1.0

    def record_build(self, ok: bool, from_clean: bool = True) -> None:
        self._builds.append(bool(ok and from_clean))

    def record_tests(self, passed: int, total: int) -> None:
        if total <= 0 or not 0 <= passed <= total:
            raise YuedanDomainError("测试计数非法")
        self._tests = {"passed": passed, "total": total}

    def evaluate(self) -> DomainResult:
        if not self._sources or not self._builds or self._tests is None:
            raise YuedanDomainError("三项可测锚未取全（源码/构建/测试），按规范保守定档")
        doc = self.docstring_coverage()
        build_ok = all(self._builds)
        pass_rate = self._tests["passed"] / self._tests["total"]
        evidence = [
            Evidence(f"文档覆盖率 {doc:.0%}", detail={"coverage": doc}),
            Evidence(f"从零构建 {len(self._builds)} 次，成功 {sum(self._builds)} 次",
                     detail={"builds": self._builds}),
            Evidence(f"测试通过率 {pass_rate:.0%}（{self._tests['passed']}/{self._tests['total']}）",
                     detail=self._tests),
        ]
        if build_ok and pass_rate >= 0.95 and doc >= 0.8:
            grade, reason = "A", "三项可测锚全绿"
        elif build_ok and pass_rate >= 0.8:
            grade, reason = "B", "构建可复现，测试与文档尚可"
        elif pass_rate >= 0.6:
            grade, reason = "C", "测试或文档存在缺口"
        else:
            grade, reason = "D", "测试通过率过低"
        return DomainResult(2, "源码工程", grade, evidence, reason)


# ---------------------------------------------------------------------------
# ③ 运行态：时延采样 + 故障注入恢复
# ---------------------------------------------------------------------------

class FaultInjected(Exception):
    """故障注入异常：模拟依赖在指定调用次序上失败。"""


class RuntimeProbe:
    """运行态实测：时延采样、故障注入、恢复时间。

    - sample_latency：对目标函数采样 n 次，记录时延分布。
    - run_with_fault：在第 fail_at 次调用注入故障，观察 fallback 恢复。
    - evaluate：恢复成功且时延分布完整则给档。
    """

    def __init__(self) -> None:
        self._latencies: List[float] = []
        self._faults: List[Dict[str, Any]] = []

    def sample_latency(self, fn: Callable[[], Any], rounds: int = 5) -> List[float]:
        if rounds <= 0:
            raise YuedanDomainError("采样轮次须为正")
        out = []
        for _ in range(rounds):
            t0 = time.perf_counter()
            fn()
            out.append(time.perf_counter() - t0)
        self._latencies.extend(out)
        return out

    def p95(self) -> float:
        if not self._latencies:
            raise YuedanDomainError("无时延样本")
        xs = sorted(self._latencies)
        idx = min(len(xs) - 1, max(0, round(0.95 * (len(xs) - 1))))
        return xs[idx]

    def run_with_fault(self, fn: Callable[[int], Any], fail_at: int,
                       fallback: Callable[[], Any]) -> Dict[str, Any]:
        """在第 fail_at 次调用注入故障，fallback 兜底，记录是否恢复。"""
        if fail_at <= 0:
            raise YuedanDomainError("故障注入位置须为正")
        calls = 0
        recovered = False
        recovery_calls = 0
        for i in range(1, fail_at + 1):
            calls = i
            if i == fail_at:
                t0 = time.perf_counter()
                try:
                    raise FaultInjected(f"注入故障于第 {i} 次调用")
                except FaultInjected:
                    fallback()
                    recovery_calls = 1
                    recovered = True
                self._faults.append({"fail_at": fail_at, "recovered": recovered,
                                     "recovery_time": time.perf_counter() - t0,
                                     "recovery_calls": recovery_calls})
                return self._faults[-1]
            fn(i)
        return {"fail_at": fail_at, "recovered": False, "recovery_time": 0.0,
                "recovery_calls": 0}

    def evaluate(self) -> DomainResult:
        if not self._latencies or not self._faults:
            raise YuedanDomainError("时延与故障注入证据未取全，按规范保守定档")
        all_recovered = all(f["recovered"] for f in self._faults)
        evidence = [
            Evidence(f"时延采样 {len(self._latencies)} 轮，p95={self.p95():.6f}s",
                     detail={"p95": self.p95()}),
            Evidence(f"故障注入 {len(self._faults)} 次，恢复 "
                     f"{'全部成功' if all_recovered else '存在未恢复'}",
                     detail=self._faults),
        ]
        if all_recovered:
            grade, reason = "A-", "故障全部恢复，时延分布完整"
        else:
            grade, reason = "C", "存在未恢复故障"
        return DomainResult(3, "运行态", grade, evidence, reason)


# ---------------------------------------------------------------------------
# ④ 编排闭环：发起→执行→反馈→修正逐环追踪
# ---------------------------------------------------------------------------

_LOOP_STAGES = ("initiated", "executed", "feedback", "corrected")


class OrchestrationLoop:
    """编排闭环追踪：逐环记录任务在四环上的状态。

    - advance：推进任务到下一环。
    - closure_rate：完成环（走满四环）占已发起任务的比例。
    - state_consistency：状态一致性（不得跳环、不得倒退）。
    - evaluate：闭环率与一致性出数定档。
    """

    def __init__(self) -> None:
        self._tasks: Dict[str, int] = {}  # task_id -> 当前环序号（-1 未发起）

    def start(self, task_id: str) -> None:
        if task_id in self._tasks:
            raise YuedanDomainError(f"任务 {task_id!r} 已发起")
        self._tasks[task_id] = 0

    def advance(self, task_id: str, ok: bool = True) -> None:
        if task_id not in self._tasks:
            raise YuedanDomainError(f"任务 {task_id!r} 未发起")
        cur = self._tasks[task_id]
        if cur >= len(_LOOP_STAGES):
            raise YuedanDomainError(f"任务 {task_id!r} 已走满闭环")
        if not ok:
            # 失败即停在当前环，记为未闭合
            self._tasks[task_id] = cur
            return
        self._tasks[task_id] = cur + 1

    def stage_of(self, task_id: str) -> str:
        cur = self._tasks[task_id]
        return _LOOP_STAGES[cur] if cur < len(_LOOP_STAGES) else "closed"

    def closure_rate(self) -> float:
        if not self._tasks:
            raise YuedanDomainError("无任务，无从算闭环率")
        closed = sum(1 for v in self._tasks.values() if v >= len(_LOOP_STAGES))
        return closed / len(self._tasks)

    def state_consistency(self) -> bool:
        # 本实现按序推进，天然无跳环；保留接口供外部注入历史校验
        return all(0 <= v <= len(_LOOP_STAGES) for v in self._tasks.values())

    def evaluate(self) -> DomainResult:
        rate = self.closure_rate()
        consistent = self.state_consistency()
        evidence = [
            Evidence(f"闭环完成率 {rate:.0%}（{sum(1 for v in self._tasks.values() if v >= len(_LOOP_STAGES))}/{len(self._tasks)}）",
                     detail={"closure_rate": rate}),
            Evidence(f"状态一致性 {'通过' if consistent else '不通过'}",
                     verifiable=consistent),
        ]
        if rate >= 0.9 and consistent:
            grade, reason = "A-", "闭环真实闭合且状态一致"
        elif rate >= 0.7:
            grade, reason = "B", "闭环基本闭合"
        elif rate >= 0.4:
            grade, reason = "C", "闭环存在断环"
        else:
            grade, reason = "D", "闭环大面积未闭合"
        return DomainResult(4, "编排闭环", grade, evidence, reason)


# ---------------------------------------------------------------------------
# ⑤ 进化能力：喂新任务测进化 + 版本历史审计
# ---------------------------------------------------------------------------

class EvolutionAudit:
    """进化能力审计：喂新任务看能否长出新能力，版本历史审计兜底。

    - feed_task：喂一个新任务，记录是否长出对应能力。
    - capability_growth：长出新能力的任务占比。
    - audit_versions：版本号单调递增审计（不得回退、不得跳号缺失）。
    - evaluate：进化实证 + 版本健康出数定档。
    """

    def __init__(self) -> None:
        self._tasks: List[Dict[str, Any]] = []
        self._versions: List[str] = []

    def feed_task(self, name: str, learned: bool) -> None:
        if not name.strip():
            raise YuedanDomainError("任务名不可为空")
        self._tasks.append({"name": name.strip(), "learned": bool(learned)})

    def capability_growth(self) -> float:
        if not self._tasks:
            raise YuedanDomainError("未喂任务，无从算进化")
        return sum(1 for t in self._tasks if t["learned"]) / len(self._tasks)

    def audit_versions(self, versions: List[str]) -> Dict[str, Any]:
        if not versions:
            raise YuedanDomainError("版本历史为空")
        parsed = []
        for v in versions:
            parts = v.strip().split(".")
            if not all(p.isdigit() for p in parts):
                raise YuedanDomainError(f"版本号 {v!r} 非法")
            parsed.append(tuple(int(p) for p in parts))
        monotonic = all(parsed[i] < parsed[i + 1] for i in range(len(parsed) - 1))
        self._versions = list(versions)
        return {"count": len(parsed), "monotonic": monotonic,
                "latest": versions[-1]}

    def evaluate(self) -> DomainResult:
        growth = self.capability_growth()
        if not self._versions:
            raise YuedanDomainError("版本历史未审计，按规范保守定档")
        audit = self.audit_versions(self._versions)
        evidence = [
            Evidence(f"喂新任务 {len(self._tasks)} 个，长出新能力 {growth:.0%}",
                     detail={"growth": growth}),
            Evidence(f"版本历史 {audit['count']} 个，单调递增="
                     f"{'是' if audit['monotonic'] else '否'}，最新 {audit['latest']}",
                     detail=audit),
        ]
        if growth >= 0.8 and audit["monotonic"]:
            grade, reason = "A-", "进化实证充分且版本健康"
        elif growth >= 0.5:
            grade, reason = "B", "进化有实证"
        elif growth >= 0.3:
            grade, reason = "C", "进化信号弱"
        else:
            grade, reason = "D", "无进化实证"
        return DomainResult(5, "进化能力", grade, evidence, reason)


# ---------------------------------------------------------------------------
# ⑥ 治理安全：安全扫描 + 权限矩阵 + 留痕链核验
# ---------------------------------------------------------------------------

_SECRET_PATTERNS = (
    re.compile(r"(?i)(api[_-]?key|secret|token|password)\s*[=:]\s*['\"][^'\"]{8,}['\"]"),
    re.compile(r"(?i)-----BEGIN [A-Z ]*PRIVATE KEY-----"),
)


class GovernanceAudit:
    """治理安全审计：凭据扫描、权限矩阵最小化、留痕链完整性。

    - scan_secrets：对文本集合做凭据模式扫描，返回命中。
    - check_permission_matrix：权限矩阵最小化（禁通配、禁越级）。
    - append_trail / verify_trail：哈希链留痕，逐条可验。
    - evaluate：三项出数定档。
    """

    def __init__(self) -> None:
        self._trail: List[Dict[str, Any]] = []

    def scan_secrets(self, texts: Dict[str, str]) -> List[Dict[str, Any]]:
        findings = []
        for name, text in texts.items():
            for pat in _SECRET_PATTERNS:
                for match in pat.finditer(text):
                    findings.append({"file": name, "pattern": pat.pattern,
                                     "preview": match.group(0)[:24] + "…"})
        return findings

    def check_permission_matrix(self, matrix: Dict[str, List[str]]) -> Dict[str, Any]:
        """权限矩阵：主体 -> 权限列表。通配符 * 视为违反最小化。"""
        violations = []
        for subject, perms in matrix.items():
            if "*" in perms:
                violations.append({"subject": subject, "issue": "wildcard"})
            if len(set(perms)) != len(perms):
                violations.append({"subject": subject, "issue": "duplicate"})
        return {"subjects": len(matrix), "violations": violations,
                "minimal": not violations}

    def append_trail(self, action: str) -> Dict[str, Any]:
        prev = self._trail[-1]["hash"] if self._trail else "GENESIS"
        entry = {"action": action, "prev": prev}
        entry["hash"] = hashlib.sha256(
            json.dumps(entry, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
        self._trail.append(entry)
        return dict(entry)

    def verify_trail(self) -> bool:
        prev = "GENESIS"
        for entry in self._trail:
            if entry["prev"] != prev:
                return False
            body = {"action": entry["action"], "prev": entry["prev"]}
            expect = hashlib.sha256(
                json.dumps(body, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
            if entry["hash"] != expect:
                return False
            prev = entry["hash"]
        return True

    def evaluate(self, findings: Optional[List[Dict[str, Any]]] = None,
                 permission: Optional[Dict[str, Any]] = None) -> DomainResult:
        if findings is None or permission is None or not self._trail:
            raise YuedanDomainError("三项审计未取全，按规范保守定档")
        trail_ok = self.verify_trail()
        evidence = [
            Evidence(f"凭据扫描命中 {len(findings)} 处", detail={"findings": findings}),
            Evidence(f"权限矩阵最小化={'通过' if permission['minimal'] else '不通过'}"
                     f"（{permission['subjects']} 主体）", detail=permission),
            Evidence(f"留痕链 {len(self._trail)} 条，完整性={'通过' if trail_ok else '不通过'}",
                     verifiable=trail_ok),
        ]
        if not findings and permission["minimal"] and trail_ok:
            grade, reason = "A-", "三项审计全绿"
        elif trail_ok and permission["minimal"]:
            grade, reason = "B", "留痕与权限达标，存在凭据命中"
        elif trail_ok:
            grade, reason = "C", "留痕完整但权限或凭据存在缺口"
        else:
            grade, reason = "D", "留痕链不完整，信任底座缺失"
        return DomainResult(6, "治理安全", grade, evidence, reason)
