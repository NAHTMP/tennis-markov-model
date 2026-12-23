import unittest


def analytic_game_win_prob(p):
    q = 1.0 - p
    return (
        p**4
        + 4 * p**4 * q
        + 10 * p**4 * q**2
        + (20 * p**5 * q**3) / (p**2 + q**2)
    )


class AnalyticGameWinProbabilityTests(unittest.TestCase):
    def test_equal_point_probabilities_give_half(self):
        self.assertAlmostEqual(analytic_game_win_prob(0.5), 0.5, places=12)

    def test_probability_at_point_six(self):
        self.assertAlmostEqual(analytic_game_win_prob(0.6), 0.7357, delta=0.01)

    def test_probability_at_point_seven(self):
        self.assertAlmostEqual(analytic_game_win_prob(0.7), 0.9008, delta=0.01)


if __name__ == "__main__":
    unittest.main()
