import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import check_results as c  # noqa: E402


class StatsTest(unittest.TestCase):
    def test_known_result(self):
        r = c.two_proportion_test(1000, 100, 1000, 130)
        self.assertAlmostEqual(r["diff"], 0.03)
        self.assertAlmostEqual(r["relative_lift"], 0.30)
        self.assertAlmostEqual(r["z"], 2.103, places=2)
        self.assertAlmostEqual(r["p_value"], 0.0355, places=3)
        self.assertAlmostEqual(r["ci_low"], 0.0021, places=3)
        self.assertAlmostEqual(r["ci_high"], 0.0579, places=3)
        self.assertTrue(r["significant"])

    def test_identical_groups_are_not_significant(self):
        r = c.two_proportion_test(1000, 100, 1000, 100)
        self.assertEqual(r["diff"], 0)
        self.assertAlmostEqual(r["p_value"], 1.0)
        self.assertFalse(r["significant"])

    def test_critical_value_matches_textbook(self):
        self.assertAlmostEqual(c._z_critical(0.05), 1.95996, places=4)
        self.assertAlmostEqual(c._z_critical(0.01), 2.57583, places=4)

    def test_balanced_split_passes_sample_ratio_check(self):
        _, p = c.sample_ratio_check(5000, 5000)
        self.assertAlmostEqual(p, 1.0)

    def test_skewed_split_is_flagged(self):
        chi2, p = c.sample_ratio_check(5200, 4800)
        self.assertAlmostEqual(chi2, 16.0)
        self.assertLess(p, 0.001)


if __name__ == "__main__":
    unittest.main()
