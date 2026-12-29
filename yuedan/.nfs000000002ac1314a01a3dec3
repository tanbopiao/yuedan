"""月旦·命令行入口（v2 新增）

用法：
  python -m yuedan.cli demo                 # 内置示例：六域全跑 + 木桶合成
  python -m yuedan.cli domain 1..6          # 单域示例评测
  python -m yuedan.cli run --grades '<json>'  # 六域档位直接合成总档

输出为结构化 JSON（ensure_ascii=False）。
"""

from __future__ import annotations

import argparse
import json
import sys
from typing import Any, Dict, List

from yuedan.domains import (
    DependencyAudit,
    EvolutionAudit,
    GovernanceAudit,
    OrchestrationLoop,
    RuntimeProbe,
    SourceEngineeringAudit,
    YuedanDomainError,
)
from yuedan.synthesis import DOMAIN_NAMES, BarrelSynthesizer, SynthesisError


def _demo_domain_1() -> Any:
    audit = DependencyAudit()
    for mod in ("gateway", "core", "memory", "tools"):
        audit.add_module(mod, has_contract=True)
    audit.add_dependency("gateway", "core")
    audit.add_dependency("core", "memory")
    audit.add_dependency("core", "tools")
    return audit.evaluate()


def _demo_domain_2() -> Any:
    audit = SourceEngineeringAudit()
    audit.add_source("core", 'def run():\n    """执行入口。"""\n')
    audit.add_source("util", 'class Helper:\n    """工具类。"""\n')
    audit.record_build(True)
    audit.record_tests(19, 20)
    return audit.evaluate()


def _demo_domain_3() -> Any:
    probe = RuntimeProbe()
    probe.sample_latency(lambda: sum(range(1000)), rounds=5)
    probe.run_with_fault(lambda i: i, fail_at=3, fallback=lambda: None)
    return probe.evaluate()


def _demo_domain_4() -> Any:
    loop = OrchestrationLoop()
    for tid in ("t1", "t2", "t3", "t4", "t5"):
        loop.start(tid)
        for _ in range(4):
            loop.advance(tid, ok=True)
    loop.start("t6")
    loop.advance("t6", ok=False)  # 执行失败，闭环未闭合
    return loop.evaluate()


def _demo_domain_5() -> Any:
    audit = EvolutionAudit()
    for name, learned in (("新格式解析", True), ("新协议对接", True),
                          ("新语言适配", True), ("新硬件调试", False)):
        audit.feed_task(name, learned)
    audit.audit_versions(["0.1.0", "0.2.0", "0.3.0"])
    return audit.evaluate()


def _demo_domain_6() -> Any:
    audit = GovernanceAudit()
    findings = audit.scan_secrets({"config.py": 'api_key = "abcd1234efgh"\n'})
    permission = audit.check_permission_matrix({"reader": ["read"], "writer": ["read", "write"]})
    for action in ("提交评测", "评审通过", "发布报告"):
        audit.append_trail(action)
    return audit.evaluate(findings, permission)


_DEMOS = {1: _demo_domain_1, 2: _demo_domain_2, 3: _demo_domain_3,
          4: _demo_domain_4, 5: _demo_domain_5, 6: _demo_domain_6}


def _run_demo(domain_no: int) -> Dict[str, Any]:
    result = _DEMOS[domain_no]()
    return result.to_dict()


def main(argv: List[str] = None) -> int:
    parser = argparse.ArgumentParser(prog="yuedan.cli", description="月旦·平台原生实力评测工具链")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_demo = sub.add_parser("demo", help="六域全跑 + 木桶合成")
    p_domain = sub.add_parser("domain", help="单域示例评测")
    p_domain.add_argument("no", type=int, choices=range(1, 7))
    p_run = sub.add_parser("run", help="六域档位直接合成总档")
    p_run.add_argument("--grades", required=True, help='六域档位 JSON，如 {"内核架构":"C-",...}')

    args = parser.parse_args(argv)
    try:
        if args.cmd == "demo":
            results = [_run_demo(i) for i in range(1, 7)]
            synth = BarrelSynthesizer(grades={r["name"]: r["grade"] for r in results})
            report = synth.report_skeleton("示例对象", "标准版")
            report["domains"] = results
            print(json.dumps(report, ensure_ascii=False, indent=2))
        elif args.cmd == "domain":
            print(json.dumps(_run_demo(args.no), ensure_ascii=False, indent=2))
        elif args.cmd == "run":
            grades = json.loads(args.grades)
            synth = BarrelSynthesizer(grades=grades)
            print(synth.to_json("指定对象"))
    except (YuedanDomainError, SynthesisError, ValueError) as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
