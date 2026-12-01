import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import sample_size as s  # noqa: E402


class SampleSizeTest(unittest.TestCase):
    def test_even_split_matches_known_values(self):
        small, total = s.required_users(0.04, 0.05)
        self.assertEqual(small, 154304)
        self.assertEqual(total, 2 * 154304)

    def test_small_group_needs_fewer_users_but_more_total_traffic(self):
        even_small, even_total = s.required_users(0.04, 0.05, small_share=0.5)
        hold_small, hold_total = s.required_users(0.04, 0.05, small_share=0.05)
        self.assertLess(hold_small, even_small)
        self.assertGreater(hold_total, even_total)

    def test_smaller_effects_need_more_users(self):
        self.assertGreater(s.required_users(0.04, 0.01)[0], s.required_users(0.04, 0.10)[0])

    def test_higher_baseline_needs_fewer_users_for_the_same_relative_lift(self):
        self.assertLess(s.required_users(0.20, 0.05)[0], s.required_users(0.04, 0.05)[0])

    def test_required_users_gives_the_target_power(self):
        for share in (0.5, 0.05):
            small, _ = s.required_users(0.04, 0.10, small_share=share)
            self.assertAlmostEqual(s.power_for(0.04, 0.10, small, small_share=share), 0.80, places=2)

    def test_minimum_detectable_lift_round_trips(self):
        small, _ = s.required_users(0.04, 0.10)
        self.assertAlmostEqual(s.minimum_detectable_lift(0.04, small), 0.10, places=2)

    def test_tiny_test_cannot_detect_anything_reasonable(self):
        mde = s.minimum_detectable_lift(0.04, 500)
        self.assertTrue(mde is None or mde > 0.5)

    def test_invalid_inputs_are_rejected(self):
        with self.assertRaises(ValueError):
            s.required_users(1.2, 0.05)
        with self.assertRaises(ValueError):
            s.required_users(0.04, 0.05, small_share=0.7)
        with self.assertRaises(ValueError):
            s.required_users(0.9, 0.5)


if __name__ == "__main__":
    unittest.main()
