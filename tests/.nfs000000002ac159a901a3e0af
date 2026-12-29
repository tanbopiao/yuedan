"""命令行入口行为测试。"""
import json
import subprocess
import sys
import unittest


class TestCli(unittest.TestCase):
    def _run(self, *args):
        proc = subprocess.run(
            [sys.executable, "-m", "yuedan.cli", *args],
            capture_output=True, text=True, check=False,
        )
        return proc

    def test_demo_full_run(self):
        proc = self._run("demo")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        report = json.loads(proc.stdout)
        self.assertEqual(len(report["domains"]), 6)
        self.assertIn(report["total_grade"], ("D-", "D", "D+", "C-", "C", "C+", "B-", "B", "B+", "A-", "A"))

    def test_single_domain(self):
        proc = self._run("domain", "1")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        out = json.loads(proc.stdout)
        self.assertEqual(out["domain_no"], 1)

    def test_run_with_grades(self):
        grades = json.dumps({name: "B" for name in
                             ("内核架构", "源码工程", "运行态", "编排闭环", "进化能力", "治理安全")})
        proc = self._run("run", "--grades", grades)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        report = json.loads(proc.stdout)
        self.assertEqual(report["total_grade"], "B")

    def test_run_with_missing_domain_fails(self):
        grades = json.dumps({"内核架构": "A"})
        proc = self._run("run", "--grades", grades)
        self.assertEqual(proc.returncode, 2)
        self.assertIn("六域未齐", proc.stderr)


if __name__ == "__main__":
    unittest.main()
