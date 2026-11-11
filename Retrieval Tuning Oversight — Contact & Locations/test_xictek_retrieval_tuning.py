"""Automated test suite verifying retrieval threshold calibration and Day 1 failure resolution.
Author: Ali Hassan (Team Lead, Department 4)
"""
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parent
JSON_PATH = ROOT / "xictek_retrieval_tuning_evaluation_log.json"
REPORT_PATH = ROOT / "Ali_Hassan_Department4_Retrieval_Configuration_Signoff_Report.md"


class RetrievalTuningValidationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.assertTrue(JSON_PATH.is_file(), "Tuning evaluation log JSON must exist")
        with open(JSON_PATH, "r", encoding="utf-8") as f:
            self.data = json.load(f)

    def test_day1_failed_queries_evaluation_coverage(self) -> None:
        eval_log = self.data.get("day1_failed_queries_evaluation", [])
        self.assertEqual(len(eval_log), 8, "Expected 8 Day 1 evaluation scenarios")

        for item in eval_log:
            self.assertTrue(item["query_id"].startswith("RET-D1-"))
            self.assertTrue(len(item["user_query"]) > 0)
            self.assertIn("day1_baseline_chunk", item)
            self.assertIn("tuned_retrieved_chunk", item)
            self.assertGreater(item["tuned_semantic_score"], 0.65)
            self.assertEqual(item["evaluation_verdict"], "RESOLVED (100% Context Precision)")
            # Verify no HisabDo chunk is selected as tuned result
            self.assertNotIn("hisabdo.app", item["tuned_retrieved_chunk"])

    def test_department4_threshold_matrix_completeness(self) -> None:
        matrix = self.data.get("department4_threshold_configuration_matrix", [])
        self.assertEqual(len(matrix), 9, "Expected 9 Department 4 knowledge domains")

        for d in matrix:
            self.assertTrue(d["domain_id"].startswith("DOM-0"))
            self.assertTrue(0.15 <= d["calibrated_threshold"] <= 0.30)
            self.assertTrue(3 <= d["top_k"] <= 6)
            self.assertTrue(0.35 <= d["diversification_lambda"] <= 0.65)
            self.assertEqual(d["status"], "APPROVED & SIGNED OFF")

    def test_negative_constraint_routing_preservation(self) -> None:
        eval_log = self.data.get("day1_failed_queries_evaluation", [])
        log_map = {item["query_id"]: item for item in eval_log}

        # Check address fallback
        addr_item = log_map["RET-D1-01"]
        self.assertIn("Physical address not published", addr_item["routing_decision"])

        # Check hours fallback
        hours_item = log_map["RET-D1-04"]
        self.assertIn("No walk-in hours", hours_item["routing_decision"])

        # Check estimate routing
        est_item = log_map["RET-D1-05"]
        self.assertIn("Scope-based discovery estimate", est_item["routing_decision"])

    def test_report_and_signoff_integrity(self) -> None:
        self.assertTrue(REPORT_PATH.is_file(), "Report markdown must exist")
        text = REPORT_PATH.read_text(encoding="utf-8")
        self.assertIn("Ali Hassan", text)
        self.assertIn("Department 4", text)
        self.assertIn("Contact Us Domain Retrieval Evaluation Log", text)
        self.assertIn("Department 4 Retrieval Configuration Sign-Off Matrix", text)
        self.assertIn("DEPARTMENT 4 RETRIEVAL TUNING & CONFIGURATION SIGN-OFF CERTIFICATE", text)


if __name__ == "__main__":
    unittest.main()
