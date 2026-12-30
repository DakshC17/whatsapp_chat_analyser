import unittest

from src.report import (
    evidence_is_supported,
    ensure_complete_criteria,
    validate_report_evidence,
)


class ReportTests(unittest.TestCase):
    def test_supported_evidence(self):
        transcript = "12/25/26 - Customer: The price is 500."
        self.assertTrue(evidence_is_supported("The price is 500", transcript))

    def test_null_score_is_normalized_to_not_observable(self):
        report = {
            "criteria": [{
                "name": "Next Steps and Follow-up",
                "score": None,
                "explanation": "Not enough context",
                "evidence": ["invented evidence"],
                "status": "Assessed",
            }]
        }
        validated = validate_report_evidence(report, "Customer: Hello")
        criterion = validated["criteria"][0]
        self.assertEqual(criterion["status"], "Not Observable")
        self.assertEqual(criterion["score"], None)
        self.assertEqual(criterion["evidence"], [])

    def test_unsupported_evidence_is_removed_and_not_observable(self):
        report = {
            "criteria": [{
                "name": "Relevant Product Knowledge",
                "score": 4,
                "explanation": "Good explanation",
                "evidence": ["The product lasts ten years"],
                "status": "Assessed",
            }]
        }
        validated = validate_report_evidence(report, "Customer: Hello")
        criterion = validated["criteria"][0]
        self.assertEqual(criterion["score"], None)
        self.assertEqual(criterion["status"], "Not Observable")
        self.assertEqual(criterion["evidence"], [])

    def test_omitted_criteria_are_completed_as_non_observable(self):
        report = {
            "criteria": [{
                "name": "Relevant Product Knowledge",
                "score": 4,
                "explanation": "Good explanation",
                "evidence": ["The product lasts ten years"],
                "status": "Assessed",
            }, {
                "name": "Next Steps and Follow-up",
                "score": None,
                "explanation": "Not enough context",
                "evidence": ["invented evidence"],
                "status": "Omitted",
            }]
        }
        validated = ensure_complete_criteria(report)
        self.assertEqual(len(validated["criteria"]), 6)
        criterion = next(
            item for item in validated["criteria"]
            if item["name"] == "Next Steps and Follow-up"
        )
        self.assertEqual(criterion["status"], "Not Observable")
        self.assertEqual(criterion["score"], None)
        self.assertEqual(criterion["evidence"], [])

    def test_missing_criteria_are_added_as_not_observable(self):
        complete = ensure_complete_criteria({"criteria": []})
        self.assertEqual(len(complete["criteria"]), 6)
        self.assertTrue(all(
            criterion["status"] == "Not Observable"
            for criterion in complete["criteria"]
        ))


if __name__ == "__main__":
    unittest.main()
