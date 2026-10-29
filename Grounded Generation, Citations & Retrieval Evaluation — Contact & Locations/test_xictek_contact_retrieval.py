import json
import unittest
from pathlib import Path

from xictek_contact_retrieval_eval import (
    DEFAULT_CONFIG,
    DEFAULT_CORPUS,
    evaluate,
    expand_query,
    query_categories,
    retrieval_variants,
    tokenize,
)


class ContactRetrievalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.corpus = json.loads(DEFAULT_CORPUS.read_text(encoding="utf-8"))
        cls.config = json.loads(DEFAULT_CONFIG.read_text(encoding="utf-8"))

    def test_query_normalization_expands_location_synonyms(self) -> None:
        expanded = expand_query(
            "Where is the office located?",
            self.config["retrieval"]["query_synonyms"],
        )
        self.assertIn("location", expanded)
        self.assertIn("address", expanded)

    def test_metadata_filter_routes_form_queries_to_form_content(self) -> None:
        categories = query_categories(
            "Which fields are required on the inquiry form?",
            self.config["retrieval"]["metadata_filter"]["query_category_rules"],
        )
        self.assertIn("form", categories)
        variants = retrieval_variants(
            "Which fields are required on the inquiry form?",
            self.corpus["documents"],
            self.config,
        )
        self.assertEqual(variants["optimized_hybrid"][0][0], "contact_form")

    def test_contact_intent_overrides_ambiguous_where_location_term(self) -> None:
        rules = self.config["retrieval"]["metadata_filter"]["query_category_rules"]
        self.assertEqual(
            query_categories("Where can I send my product idea?", rules),
            {"contact"},
        )
        variants = retrieval_variants(
            "Where can I send my product idea?",
            self.corpus["documents"],
            self.config,
        )
        self.assertEqual(variants["optimized_hybrid"][0][0], "contact_general")

    def test_location_queries_retrieve_unknown_location_guidance(self) -> None:
        variants = retrieval_variants(
            "Where is the XICTEK office located?",
            self.corpus["documents"],
            self.config,
        )
        self.assertEqual(variants["optimized_hybrid"][0][0], "office_location")

    def test_hybrid_results_stay_within_detected_metadata_categories(self) -> None:
        documents_by_id = {
            document["id"]: document for document in self.corpus["documents"]
        }
        variants = retrieval_variants(
            "What are your office opening hours?",
            self.corpus["documents"],
            self.config,
        )
        ranking, candidates = variants["optimized_hybrid"]
        self.assertTrue(ranking)
        self.assertTrue(all(documents_by_id[item]["category"] == "location" for item in candidates))

    def test_evaluation_has_all_methods_and_queries(self) -> None:
        result = evaluate(self.corpus, self.config)
        self.assertEqual(result["query_count"], len(self.corpus["queries"]))
        self.assertEqual(
            set(result["summary"]),
            {
                "baseline_similarity",
                "query_normalized",
                "metadata_filtered",
                "optimized_hybrid",
            },
        )
        self.assertEqual(len(result["results"]), len(self.corpus["queries"]) * 4)

    def test_corpus_and_query_terms_are_nonempty(self) -> None:
        self.assertTrue(all(tokenize(document["text"]) for document in self.corpus["documents"]))
        self.assertTrue(all(tokenize(case["query"]) for case in self.corpus["queries"]))


if __name__ == "__main__":
    unittest.main()
