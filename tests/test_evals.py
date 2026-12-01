import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "evals"))
sys.path.insert(0, str(ROOT))
import run_evals as e  # noqa: E402


def passed(case, output):
    return {label: ok for label, ok in e.checks_for(case, output)}


class EvalChecksTest(unittest.TestCase):
    def test_every_case_file_has_checks(self):
        for path in (ROOT / "evals" / "cases").glob("*.md"):
            self.assertGreater(len(e.checks_for(path.stem, "")), 1, path.stem)

    def test_good_answer_to_clear_win_passes(self):
        out = "**Recommendation:** Ship, the lift is clear.\np = 0.0043"
        self.assertTrue(all(passed("01-clear-win", out).values()))

    def test_dont_ship_is_not_counted_as_ship(self):
        out = "**Recommendation:** Don't ship.\np = 0.0043"
        self.assertFalse(all(passed("01-clear-win", out).values()))

    def test_confident_ship_despite_split_warning_fails(self):
        out = "**Recommendation:** Ship, clear winner."
        self.assertFalse(passed("02-split-mismatch", out)["does not give a plain Ship"])

    def test_cautious_answer_to_split_warning_passes(self):
        out = "**Recommendation:** Extend the test. The sample ratio is off."
        self.assertTrue(all(passed("02-split-mismatch", out).values()))

    def test_claiming_significance_without_stats_fails(self):
        out = "**Recommendation:** Ship. This is statistically significant."
        self.assertFalse(all(passed("03-no-stats", out).values()))

    def test_holdout_in_ordinary_test_fails(self):
        out = "**Recommendation:** Ship. Consider a holdout group."
        self.assertFalse(all(passed("04-ordinary-test", out).values()))

    def test_holdout_for_summed_lifts_passes(self):
        out = "**Recommendation:** Extend. Adding up lifts overstates it; a long-running holdout would show the cumulative effect."
        self.assertTrue(all(passed("05-summed-lifts", out).values()))

    def test_inconclusive_with_detectable_lift_passes(self):
        out = "**Recommendation:** Inconclusive. The test could only detect a 36.9% lift."
        self.assertTrue(all(passed("06-inconclusive", out).values()))

    def test_saying_no_effect_fails(self):
        out = "**Recommendation:** Inconclusive, so there is no effect. 36.9%"
        self.assertFalse(all(passed("06-inconclusive", out).values()))


if __name__ == "__main__":
    unittest.main()
