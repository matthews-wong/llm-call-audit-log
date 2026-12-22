import unittest

from llmaudit.summary import _percentile


class PercentileTest(unittest.TestCase):
    def test_nearest_rank_returns_an_observed_value(self):
        self.assertEqual(_percentile([10, 20, 30, 40], 50), 20)
        self.assertEqual(_percentile([10, 20, 30, 40], 100), 40)

    def test_single_value(self):
        self.assertEqual(_percentile([7], 50), 7)

    def test_empty_is_none(self):
        self.assertIsNone(_percentile([], 50))


if __name__ == "__main__":
    unittest.main()
