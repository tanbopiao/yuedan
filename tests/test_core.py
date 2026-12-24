"""月旦算子行为测试。"""

import unittest
from yuedan.core import YuedanReview, YuedanError


class TestYuedan(unittest.TestCase):
    def setUp(self):
        self.review = YuedanReview("某智能体")
        self.review.define_rubric({"能力": 0.6, "稳定": 0.4})

    def test_full_score_is_top(self):
        self.review.score("能力", 10)
        self.review.score("稳定", 10)
        result = self.review.grade("全维满分")
        self.assertEqual(result["grade"], "甲上")
        self.assertEqual(result["total"], 100.0)

    def test_mid_score(self):
        for dim in ("能力", "稳定"):
            self.review.score(dim, 7)
        self.assertEqual(self.review.grade()["grade"], "甲下")

    def test_low_score(self):
        for dim in ("能力", "稳定"):
            self.review.score(dim, 3)
        self.assertEqual(self.review.grade()["grade"], "丙")

    def test_missing_dimension_blocks(self):
        self.review.score("能力", 8)
        with self.assertRaisesRegex(YuedanError, "未评"):
            self.review.grade()

    def test_rubric_weight_must_sum_one(self):
        with self.assertRaises(YuedanError):
            self.review.define_rubric({"甲": 0.5, "乙": 0.4})

    def test_score_out_of_range(self):
        with self.assertRaises(YuedanError):
            self.review.score("能力", 11)

    def test_unknown_dimension(self):
        with self.assertRaises(YuedanError):
            self.review.score("不存在", 5)


if __name__ == "__main__":
    unittest.main()
