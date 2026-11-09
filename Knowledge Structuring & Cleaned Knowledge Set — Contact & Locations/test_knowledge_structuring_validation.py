"""Unit test suite for validating Department 4 Knowledge Base Structuring and Schema Compliance.
Author: Ali Hassan (Team Lead, Department 4)
"""
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parent
SCHEMA_PATH = ROOT / "department4_knowledge_block_schema.json"
DATASET_PATH = ROOT / "xictek_contact_locations_structured_dataset.json"
REPORT_PATH = ROOT / "xictek_contact_locations_structured_report.md"


class KnowledgeStructuringValidationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.assertTrue(SCHEMA_PATH.is_file(), "Schema file must exist")
        self.assertTrue(DATASET_PATH.is_file(), "Structured dataset must exist")
        with open(SCHEMA_PATH, "r", encoding="utf-8") as f:
            self.schema = json.load(f)
        with open(DATASET_PATH, "r", encoding="utf-8") as f:
            self.dataset = json.load(f)

    def test_schema_definition(self) -> None:
        self.assertEqual(self.schema.get("title"), "Department4KnowledgeBlockSchema")
        required_fields = self.schema.get("required", [])
        expected = [
            "block_id", "domain_id", "domain_name", "organization",
            "canonical_url", "last_reviewed", "verification_status",
            "lead_auditor", "domain_owner", "content_payload",
            "negative_constraints", "plain_language_summary"
        ]
        for field in expected:
            self.assertIn(field, required_fields)

    def test_blocks_conform_to_schema(self) -> None:
        blocks = self.dataset.get("blocks", [])
        self.assertEqual(len(blocks), 6, "Expected 6 cleaned blocks for Contact & Locations")

        required_fields = self.schema["required"]
        valid_statuses = self.schema["properties"]["verification_status"]["enum"]

        for b in blocks:
            for field in required_fields:
                self.assertIn(field, b, f"Block {b.get('block_id')} missing {field}")
            self.assertEqual(b["organization"], "XICTEK Systems")
            self.assertEqual(b["domain_id"], "DOM-01")
            self.assertIn(b["verification_status"], valid_statuses)
            self.assertTrue(b["canonical_url"].startswith("https://www.xicteksystems.com/"))
            self.assertIsInstance(b["content_payload"], dict)
            self.assertIsInstance(b["negative_constraints"], list)
            self.assertTrue(len(b["plain_language_summary"]) > 20)

    def test_negative_constraints_guardrails(self) -> None:
        """Verify that unpublished fields have explicit fallback instructions."""
        blocks = self.dataset.get("blocks", [])
        block_map = {b["block_id"]: b for b in blocks}

        # Check Office Location
        loc_block = block_map["xictek_office_location"]
        self.assertEqual(loc_block["verification_status"], "NEGATIVE_CONSTRAINT_VERIFIED")
        constraints = loc_block["negative_constraints"]
        self.assertTrue(any("Physical Office Street Address" in c["attribute"] for c in constraints))
        for c in constraints:
            self.assertIn("does not publish", c["fallback_instruction"].lower())

        # Check Office Hours
        hours_block = block_map["xictek_support_hours_availability"]
        self.assertEqual(hours_block["verification_status"], "NEGATIVE_CONSTRAINT_VERIFIED")
        h_constraints = hours_block["negative_constraints"]
        self.assertTrue(any("Fixed Office Operating Hours" in c["attribute"] for c in h_constraints))
        for c in h_constraints:
            self.assertIn("not published", c["fallback_instruction"].lower())

        # Check Post-Launch Support
        supp_block = block_map["xictek_post_launch_support"]
        s_constraints = supp_block["negative_constraints"]
        self.assertTrue(any("Support Turnaround Time" in c["attribute"] for c in s_constraints))
        for c in s_constraints:
            self.assertIn("never quote hisabdo", c["fallback_instruction"].lower())

    def test_report_completeness(self) -> None:
        self.assertTrue(REPORT_PATH.is_file(), "Report file must exist")
        text = REPORT_PATH.read_text(encoding="utf-8")
        self.assertIn("Ali Hassan", text)
        self.assertIn("Department 4", text)
        self.assertIn("Cleaned Contact & Locations Knowledge Set", text)
        self.assertIn("Team-Wide Department 4 Schema Sign-Off Register", text)
        self.assertIn("DEPARTMENT 4 KNOWLEDGE STRUCTURING CERTIFICATE", text)


if __name__ == "__main__":
    unittest.main()

