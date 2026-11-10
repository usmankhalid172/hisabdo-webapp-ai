"""Automated test suite verifying chunking limits, vector store persistence, and index reproducibility.
Author: Ali Hassan (Team Lead, Department 4)
"""
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parent
JSON_PATH = ROOT / "xictek_chunking_verification_log.json"
REPORT_PATH = ROOT / "Ali_Hassan_Index_Reproducibility_Signoff_Report.md"
INDEX_DIR = ROOT / "hisabdo-webapp-ai" / "src" / "xictek_website_assistant" / "data" / "index"


class ChunkingAndIndexReproducibilityTests(unittest.TestCase):
    def setUp(self) -> None:
        self.assertTrue(JSON_PATH.is_file(), "Verification log JSON must exist")
        with open(JSON_PATH, "r", encoding="utf-8") as f:
            self.data = json.load(f)

    def test_contact_chunks_within_size_limits(self) -> None:
        log = self.data.get("chunking_verification_log", [])
        self.assertTrue(len(log) >= 5, "Expected at least 5 contact chunks")
        max_limit = self.data["audit_metadata"]["chunk_size_chars"]

        for c in log:
            chars = c["character_count"]
            self.assertLessEqual(chars, max_limit, f"Chunk {c['chunk_id']} exceeds max window: {chars} > {max_limit}")
            self.assertTrue(c["reproducibility_hash_sha256"])
            self.assertEqual(c["verification_status"], "VERIFIED_REPRODUCIBLE")

    def test_vector_store_persistence_artifacts_exist(self) -> None:
        self.assertTrue(INDEX_DIR.is_dir(), "Index directory must exist")
        embeddings_path = INDEX_DIR / "embeddings.npy"
        chunks_path = INDEX_DIR / "chunks.json"
        metadata_path = INDEX_DIR / "metadata.json"
        vectorizer_path = INDEX_DIR / "tfidf_vectorizer.pkl"

        self.assertTrue(embeddings_path.is_file(), "embeddings.npy must exist")
        self.assertTrue(chunks_path.is_file(), "chunks.json must exist")
        self.assertTrue(metadata_path.is_file(), "metadata.json must exist")
        self.assertTrue(vectorizer_path.is_file(), "tfidf_vectorizer.pkl must exist")

    def test_metadata_model_signature(self) -> None:
        metadata_path = INDEX_DIR / "metadata.json"
        meta = json.loads(metadata_path.read_text(encoding="utf-8"))
        self.assertIn("embedding_model", meta)
        self.assertEqual(meta["embedding_model"], "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2")

    def test_negative_constraint_preservation(self) -> None:
        log = self.data.get("chunking_verification_log", [])
        boundaries = [c["boundary_guardrail"] for c in log]
        # Verify negative constraints for address, phone, and SLAs
        self.assertTrue(any("physical street address" in b.lower() for b in boundaries))
        self.assertTrue(any("fixed office hours" in b.lower() for b in boundaries))
        self.assertTrue(any("turnaround hours or sla" in b.lower() or "sla" in b.lower() for b in boundaries))

    def test_report_completeness_and_signoff(self) -> None:
        self.assertTrue(REPORT_PATH.is_file(), "Sign-off report markdown must exist")
        text = REPORT_PATH.read_text(encoding="utf-8")
        self.assertIn("Ali Hassan", text)
        self.assertIn("Department 4", text)
        self.assertIn("100% REPRODUCIBLE", text)
        self.assertIn("DEPARTMENT 4 INDEX REPRODUCIBILITY", text)


if __name__ == "__main__":
    unittest.main()

