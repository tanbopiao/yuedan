"""木桶合成器行为测试。"""
import json
import unittest

from yuedan.domains import DependencyAudit, Evidence
from yuedan.synthesis import (
    DOMAIN_NAMES,
    BarrelSynthesizer,
    SynthesisError,
    validate_grade,
)


class TestValidateGrade(unittest.TestCase):
    def test_all_valid_grades(self):
        for g in ("D-", "D", "D+", "C-", "C", "C+", "B-", "B", "B+", "A-", "A"):
            self.assertEqual(validate_grade(g), g)

    def test_invalid_grade(self):
        with self.assertRaises(SynthesisError):
            validate_grade("E")
        with self.assertRaises(SynthesisError):
            validate_grade("A++")


class TestBarrelSynthesizer(unittest.TestCase):
    def _grades(self, lowest="C-"):
        grades = {name: "A" for name in DOMAIN_NAMES}
        grades["治理安全"] = lowest
        return grades

    def test_barrel_lowest_wins(self):
        synth = BarrelSynthesizer(grades=self._grades("C-"))
        self.assertEqual(synth.total_grade(), "C-")
        self.assertEqual(synth.lowest_domains(), ["治理安全"])

    def test_missing_domain_rejected(self):
        grades = self._grades()
        grades.pop("运行态")
        synth = BarrelSynthesizer(grades=grades)
        with self.assertRaises(SynthesisError):
            synth.total_grade()

    def test_unknown_domain_rejected(self):
        with self.assertRaises(SynthesisError):
            BarrelSynthesizer(grades={"不存在的域": "A"})

    def test_report_skeleton(self):
        audit = DependencyAudit()
        for m in ("a", "b"):
            audit.add_module(m, has_contract=True)
        audit.add_dependency("a", "b")
        result = audit.evaluate()
        synth = BarrelSynthesizer(results=[result])
        for name in DOMAIN_NAMES:
            if name not in synth._grades:
                synth.set_grade(name, "A")
        report = synth.report_skeleton("示例平台")
        self.assertEqual(report["total_grade"], "A")
        self.assertEqual(len(report["domains"]), 6)
        arch = next(d for d in report["domains"] if d["name"] == "内核架构")
        self.assertTrue(arch["evidence"])
        self.assertEqual(arch["evidence"][0]["source"], "self_tested")
        # 三问占位齐备
        self.assertEqual(set(report["three_questions"]),
                         {"capability_ceiling", "weakness", "evolution_potential"})
        # JSON 可序列化
        json.dumps(report, ensure_ascii=False)

    def test_evidence_source_labels(self):
        e1 = Evidence("实测主张", source="self_tested")
        e2 = Evidence("自报主张", source="self_reported", verifiable=False)
        e3 = Evidence("公开主张", source="public")
        self.assertEqual(e1.source, "self_tested")
        self.assertEqual(e2.source, "self_reported")
        self.assertFalse(e2.verifiable)
        self.assertEqual(e3.source, "public")
        with self.assertRaises(Exception):
            Evidence("来源非法", source="rumor")

    def test_grades_and_results_mutually_exclusive(self):
        audit = DependencyAudit()
        for m in ("a", "b"):
            audit.add_module(m, has_contract=True)
        audit.add_dependency("a", "b")
        result = audit.evaluate()
        with self.assertRaises(SynthesisError):
            BarrelSynthesizer(grades=self._grades(), results=[result])


if __name__ == "__main__":
    unittest.main()
