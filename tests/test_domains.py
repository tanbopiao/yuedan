"""六域评测算子行为测试。"""
import unittest

from yuedan.domains import (
    DependencyAudit,
    EvolutionAudit,
    GovernanceAudit,
    OrchestrationLoop,
    RuntimeProbe,
    SourceEngineeringAudit,
    YuedanDomainError,
)


class TestDependencyAudit(unittest.TestCase):
    def test_acyclic_graph(self):
        audit = DependencyAudit()
        for m in ("a", "b", "c"):
            audit.add_module(m, has_contract=True)
        audit.add_dependency("a", "b")
        audit.add_dependency("b", "c")
        self.assertFalse(audit.has_cycle())
        self.assertEqual(audit.contract_coverage(), 1.0)
        result = audit.evaluate()
        self.assertEqual(result.domain_no, 1)
        self.assertEqual(result.grade, "A")

    def test_cycle_detected(self):
        audit = DependencyAudit()
        for m in ("a", "b", "c"):
            audit.add_module(m, has_contract=True)
        audit.add_dependency("a", "b")
        audit.add_dependency("b", "c")
        audit.add_dependency("c", "a")
        self.assertTrue(audit.has_cycle())
        self.assertEqual(audit.evaluate().grade, "C-")

    def test_rejects_unknown_dependency(self):
        audit = DependencyAudit()
        audit.add_module("a")
        with self.assertRaises(YuedanDomainError):
            audit.add_dependency("a", "ghost")

    def test_empty_graph_rejected(self):
        with self.assertRaises(YuedanDomainError):
            DependencyAudit().evaluate()


class TestSourceEngineeringAudit(unittest.TestCase):
    def test_full_green(self):
        audit = SourceEngineeringAudit()
        audit.add_source("core", 'def run():\n    """入口。"""\n')
        audit.record_build(True)
        audit.record_tests(20, 20)
        self.assertEqual(audit.evaluate().grade, "A")

    def test_low_pass_rate(self):
        audit = SourceEngineeringAudit()
        audit.add_source("core", 'def run():\n    """入口。"""\n')
        audit.record_build(True)
        audit.record_tests(5, 20)
        self.assertEqual(audit.evaluate().grade, "D")

    def test_incomplete_evidence_rejected(self):
        audit = SourceEngineeringAudit()
        audit.add_source("core", "def run():\n    ...\n")
        with self.assertRaises(YuedanDomainError):
            audit.evaluate()


class TestRuntimeProbe(unittest.TestCase):
    def test_fault_recovered(self):
        probe = RuntimeProbe()
        probe.sample_latency(lambda: sum(range(100)), rounds=3)
        out = probe.run_with_fault(lambda i: i, fail_at=2, fallback=lambda: None)
        self.assertTrue(out["recovered"])
        self.assertEqual(probe.evaluate().grade, "A-")

    def test_no_evidence_rejected(self):
        with self.assertRaises(YuedanDomainError):
            RuntimeProbe().evaluate()


class TestOrchestrationLoop(unittest.TestCase):
    def test_full_closure(self):
        loop = OrchestrationLoop()
        for tid in ("t1", "t2"):
            loop.start(tid)
            for _ in range(4):
                loop.advance(tid)
        self.assertEqual(loop.closure_rate(), 1.0)
        self.assertEqual(loop.evaluate().grade, "A-")

    def test_partial_closure(self):
        loop = OrchestrationLoop()
        for tid in ("t1", "t2", "t3", "t4", "t5"):
            loop.start(tid)
            for _ in range(4):
                loop.advance(tid)
        loop.start("t6")
        loop.advance("t6", ok=False)
        self.assertAlmostEqual(loop.closure_rate(), 5 / 6)
        self.assertEqual(loop.evaluate().grade, "B")

    def test_rejects_duplicate_start(self):
        loop = OrchestrationLoop()
        loop.start("t1")
        with self.assertRaises(YuedanDomainError):
            loop.start("t1")


class TestEvolutionAudit(unittest.TestCase):
    def test_growth_and_versions(self):
        audit = EvolutionAudit()
        audit.feed_task("a", True)
        audit.feed_task("b", True)
        audit.feed_task("c", False)
        audit.audit_versions(["0.1.0", "0.2.0"])
        self.assertAlmostEqual(audit.capability_growth(), 2 / 3)
        self.assertEqual(audit.evaluate().grade, "B")

    def test_non_monotonic_versions(self):
        audit = EvolutionAudit()
        audit.feed_task("a", True)
        result = audit.audit_versions(["0.2.0", "0.1.0"])
        self.assertFalse(result["monotonic"])

    def test_invalid_version_rejected(self):
        audit = EvolutionAudit()
        with self.assertRaises(YuedanDomainError):
            audit.audit_versions(["not-a-version"])


class TestGovernanceAudit(unittest.TestCase):
    def test_all_green(self):
        audit = GovernanceAudit()
        findings = audit.scan_secrets({"config.py": "timeout = 30\n"})
        permission = audit.check_permission_matrix({"r": ["read"]})
        audit.append_trail("action-1")
        audit.append_trail("action-2")
        self.assertEqual(findings, [])
        self.assertTrue(permission["minimal"])
        self.assertTrue(audit.verify_trail())
        self.assertEqual(audit.evaluate(findings, permission).grade, "A-")

    def test_secret_detected(self):
        audit = GovernanceAudit()
        findings = audit.scan_secrets({"cfg.py": 'api_key = "abcd1234efgh"\n'})
        self.assertEqual(len(findings), 1)

    def test_wildcard_violation(self):
        audit = GovernanceAudit()
        out = audit.check_permission_matrix({"admin": ["*"]})
        self.assertFalse(out["minimal"])

    def test_trail_tamper_detected(self):
        audit = GovernanceAudit()
        audit.append_trail("a")
        audit.append_trail("b")
        audit._trail[0]["action"] = "tampered"
        self.assertFalse(audit.verify_trail())


if __name__ == "__main__":
    unittest.main()
