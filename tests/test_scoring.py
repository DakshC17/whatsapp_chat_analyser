import unittest

from src.scoring import calculate_score


class ScoringTests(unittest.TestCase):
    def test_weighted_score_and_coverage(self):
        criteria = [
            {"name": "Requirement Understanding", "score": 5},
            {"name": "Communication Clarity and Accuracy", "score": 4},
        ]
        score, coverage = calculate_score(criteria)
        self.assertEqual(score, 4.5)
        self.assertEqual(coverage, 40.0)

    def test_not_observable_has_no_score(self):
        score, coverage = calculate_score([
            {"name": "Relevant Product Knowledge", "score": None}
        ])
        self.assertEqual(score, None)
        self.assertEqual(coverage, 0)

    def test_boolean_is_rejected(self):
        score, coverage = calculate_score([
            {"name": "Requirement Understanding", "score": True}
        ])
        self.assertEqual(score, None)
        self.assertEqual(coverage, 0)


if __name__ == "__main__":
    unittest.main()
