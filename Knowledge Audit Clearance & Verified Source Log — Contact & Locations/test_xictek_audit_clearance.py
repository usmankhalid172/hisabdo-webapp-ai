"""Automated Verification Suite for Department 4 Audit Clearance & Verified Source Log.
Author: Ali Hassan (Team Lead, Department 4)
"""
import csv
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parent
JSON_LOG_PATH = ROOT / "xictek_contact_locations_verified_source_log.json"
CSV_LOG_PATH = ROOT / "xictek_contact_locations_verified_source_log.csv"
REPORT_MD_PATH = ROOT / "xictek_team_audit_clearance_report.md"


class Department4AuditClearanceTests(unittest.TestCase):
    def setUp(self) -> None:
        self.assertTrue(JSON_LOG_PATH.is_file(), "Verified source log JSON must exist")
        with open(JSON_LOG_PATH, "r", encoding="utf-8") as f:
            self.data = json.load(f)

    def test_audit_metadata_integrity(self) -> None:
        meta = self.data.get("audit_metadata", {})
        self.assertEqual(meta.get("auditor_name"), "Ali Hassan")
        self.assertEqual(meta.get("auditor_role"), "Team Lead, Department 4")
        self.assertEqual(meta.get("total_sources_audited"), 115)
        self.assertEqual(meta.get("authorized_department4_sources"), 77)
        self.assertEqual(meta.get("quarantined_product_sources"), 38)
        self.assertEqual(meta.get("department4_authorization_rate"), "100.0%")
        self.assertIn("PASSED", meta.get("contact_locations_audit_clearance"))

    def test_contact_locations_verified_log_completeness(self) -> None:
        log = self.data.get("contact_locations_verified_log", [])
        self.assertEqual(len(log), 15, "Expected 15 verified attributes in the source log")
        
        valid_statuses = {"AUTHORIZED", "NEGATIVE_CONSTRAINT_VERIFIED", "QUARANTINED_PRODUCT_NAMESPACE"}
        for item in log:
            self.assertTrue(item.get("attribute_id").startswith("CNT-"))
            self.assertTrue(len(item.get("attribute_name")) > 0)
            self.assertTrue(len(item.get("canonical_url")) > 0)
            self.assertTrue(len(item.get("published_fact")) > 0)
            self.assertTrue(len(item.get("domain_owner")) > 0)
            self.assertIn(item.get("authorization_status"), valid_statuses)
            self.assertEqual(item.get("freshness_status"), "CURRENT")
            self.assertTrue(len(item.get("guardrail_directive")) > 0)
            
            # Check fallback alignment
            if item.get("fallback_required"):
                self.assertIn(item.get("authorization_status"), {"NEGATIVE_CONSTRAINT_VERIFIED", "QUARANTINED_PRODUCT_NAMESPACE"})
            else:
                self.assertEqual(item.get("authorization_status"), "AUTHORIZED")

    def test_csv_log_parity_with_json(self) -> None:
        self.assertTrue(CSV_LOG_PATH.is_file(), "Verified source log CSV must exist")
        with open(CSV_LOG_PATH, "r", encoding="utf-8") as f:
            reader = list(csv.DictReader(f))
        
        self.assertEqual(len(reader), 15)
        json_log = self.data.get("contact_locations_verified_log", [])
        for r_row, j_row in zip(reader, json_log):
            self.assertEqual(r_row["attribute_id"], j_row["attribute_id"])
            self.assertEqual(r_row["canonical_url"], j_row["canonical_url"])
            self.assertEqual(r_row["authorization_status"], j_row["authorization_status"])

    def test_team_wide_department4_inventory(self) -> None:
        inventory = self.data.get("team_wide_department4_inventory", {})
        self.assertEqual(inventory.get("total_authorized_sources"), 77)
        domains = inventory.get("domains", [])
        self.assertEqual(len(domains), 9, "Expected 9 core domains in Department 4")
        
        total_urls = 0
        total_chunks = 0
        for d in domains:
            self.assertTrue(d.get("domain_id").startswith("DOM-"))
            self.assertTrue(len(d.get("domain_name")) > 0)
            self.assertTrue(len(d.get("lead_auditor")) > 0)
            self.assertTrue(len(d.get("domain_owner")) > 0)
            self.assertEqual(d.get("audit_clearance"), "CLEARED")
            total_urls += d.get("source_count")
            total_chunks += d.get("chunk_count")
            
        self.assertEqual(total_urls, 77, "Total authorized sources across domains must be 77")
        self.assertEqual(total_chunks, 571, "Total authorized chunks across domains must be 571")

    def test_quarantined_product_sources_summary(self) -> None:
        quarantine = self.data.get("quarantined_product_sources_summary", {})
        self.assertEqual(quarantine.get("namespace"), "hisabdo-product")
        self.assertEqual(quarantine.get("total_sources"), 38)
        self.assertEqual(quarantine.get("total_chunks"), 405)
        self.assertEqual(quarantine.get("action"), "QUARANTINED_FROM_PUBLIC_ASSISTANT_INDEX")

    def test_markdown_report_exists_and_contains_formal_certificate(self) -> None:
        self.assertTrue(REPORT_MD_PATH.is_file(), "Clearance Markdown report must exist")
        text = REPORT_MD_PATH.read_text(encoding="utf-8")
        self.assertIn("Ali Hassan", text)
        self.assertIn("Team Lead, Department 4", text)
        self.assertIn("OFFICIAL AUDIT CLEARANCE CERTIFICATE", text)
        self.assertIn("100% of knowledge sources in Department 4", text)


if __name__ == "__main__":
    unittest.main()

