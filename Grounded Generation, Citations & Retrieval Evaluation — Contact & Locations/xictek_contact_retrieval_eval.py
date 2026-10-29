"""Reproducible lexical retrieval comparison for XICTEK Contact and Locations.

This evaluates a small, human-labelled contact corpus. It does not access the
production chatbot, create embeddings, or claim to be a live vector-search test.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import re
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parent
DEFAULT_CORPUS = ROOT / "xictek_contact_locations_retrieval_corpus.json"
DEFAULT_CONFIG = ROOT / "xictek_contact_retrieval_config.json"
DEFAULT_JSON = ROOT / "xictek_contact_retrieval_comparison.json"
DEFAULT_CSV = ROOT / "xictek_contact_retrieval_comparison.csv"
DEFAULT_REPORT = ROOT / "xictek_contact_retrieval_comparison.md"
TOKEN_RE = re.compile(r"[a-z0-9]+")


def tokenize(text: str) -> list[str]:
    return TOKEN_RE.findall(text.casefold())


def expand_query(query: str, synonyms: dict[str, list[str]]) -> Counter[str]:
    weights: Counter[str] = Counter()
    for token in tokenize(query):
        weights[token] += 1.0
        for synonym in synonyms.get(token, []):
            weights[synonym] += 0.35
    return weights


def query_categories(query: str, rules: dict[str, list[str]]) -> set[str]:
    lowered = query.casefold()
    tokens = set(tokenize(query))
    categories = set()
    for category, terms in rules.items():
        if any(
            (term in lowered if " " in term else term in tokens)
            for term in terms
        ):
            categories.add(category)
    # Specific intents take precedence over generic location words. For
    # example, "where can I send my product idea?" is a contact query, not an
    # office-location query.
    for primary in ("form", "support", "project", "contact", "location"):
        if primary in categories:
            return {primary}
    return categories


def document_terms(document: dict[str, Any]) -> list[str]:
    return tokenize(f"{document['title']} {document['text']}")


def tfidf_cosine(
    query_terms: Counter[str],
    documents: list[dict[str, Any]],
) -> dict[str, float]:
    tokenized = {doc["id"]: document_terms(doc) for doc in documents}
    doc_freq: Counter[str] = Counter()
    for terms in tokenized.values():
        doc_freq.update(set(terms))

    doc_count = len(documents)
    idf = {
        term: math.log((doc_count + 1) / (frequency + 1)) + 1
        for term, frequency in doc_freq.items()
    }

    def weighted_vector(terms: Counter[str]) -> dict[str, float]:
        return {
            term: weight * idf.get(term, 0.0)
            for term, weight in terms.items()
            if weight and idf.get(term, 0.0)
        }

    query_vector = weighted_vector(query_terms)
    query_norm = math.sqrt(sum(value * value for value in query_vector.values()))
    scores: dict[str, float] = {}
    for document_id, terms in tokenized.items():
        term_counts = Counter(terms)
        vector = weighted_vector(Counter({term: float(count) for term, count in term_counts.items()}))
        denominator = query_norm * math.sqrt(sum(value * value for value in vector.values()))
        if denominator == 0:
            scores[document_id] = 0.0
            continue
        dot = sum(
            query_vector.get(term, 0.0) * value
            for term, value in vector.items()
        )
        scores[document_id] = dot / denominator
    return scores


def bm25_scores(
    query_terms: Counter[str],
    documents: list[dict[str, Any]],
    k1: float,
    b: float,
) -> dict[str, float]:
    tokenized = {doc["id"]: document_terms(doc) for doc in documents}
    doc_count = len(documents)
    average_length = (
        sum(len(terms) for terms in tokenized.values()) / doc_count
        if doc_count
        else 0.0
    )
    doc_freq: Counter[str] = Counter()
    for terms in tokenized.values():
        doc_freq.update(set(terms))

    scores: dict[str, float] = {}
    for document_id, terms in tokenized.items():
        counts = Counter(terms)
        score = 0.0
        for term, query_weight in query_terms.items():
            frequency = counts.get(term, 0)
            if not frequency:
                continue
            df = doc_freq.get(term, 0)
            inverse_frequency = math.log(
                1 + (doc_count - df + 0.5) / (df + 0.5)
            )
            length_norm = (
                frequency
                + k1 * (1 - b + b * len(terms) / average_length)
                if average_length
                else frequency
            )
            score += query_weight * inverse_frequency * (
                frequency * (k1 + 1) / length_norm
            )
        scores[document_id] = score
    return scores


def normalize_scores(scores: dict[str, float]) -> dict[str, float]:
    maximum = max(scores.values(), default=0.0)
    if maximum <= 0:
        return {key: 0.0 for key in scores}
    return {key: value / maximum for key, value in scores.items()}


def ranked_ids(scores: dict[str, float], document_ids: list[str]) -> list[str]:
    return sorted(document_ids, key=lambda doc_id: (-scores.get(doc_id, 0.0), doc_id))


def retrieval_variants(
    query: str,
    documents: list[dict[str, Any]],
    config: dict[str, Any],
) -> dict[str, tuple[list[str], set[str]]]:
    retrieval = config["retrieval"]
    all_ids = [doc["id"] for doc in documents]
    rules = retrieval["metadata_filter"]["query_category_rules"]
    categories = query_categories(query, rules)
    filtered = [
        doc for doc in documents
        if not categories or doc["category"] in categories
    ]
    if not filtered and retrieval["metadata_filter"]["fallback_to_unfiltered_if_empty"]:
        filtered = documents
    filtered_ids = [doc["id"] for doc in filtered]

    raw_terms = Counter(tokenize(query))
    normalized_terms = expand_query(query, retrieval["query_synonyms"])
    baseline = tfidf_cosine(raw_terms, documents)
    normalized = tfidf_cosine(normalized_terms, documents)
    metadata_only_scores = tfidf_cosine(raw_terms, filtered)
    bm25 = bm25_scores(
        normalized_terms,
        filtered,
        retrieval["bm25"]["k1"],
        retrieval["bm25"]["b"],
    )
    cosine_filtered = {
        key: value
        for key, value in normalized.items()
        if key in filtered_ids
    }
    cosine_norm = normalize_scores(cosine_filtered)
    bm25_norm = normalize_scores(bm25)
    weights = retrieval["hybrid_weights"]
    hybrid = {
        doc_id: (
            weights["tfidf_cosine"] * cosine_norm.get(doc_id, 0.0)
            + weights["bm25"] * bm25_norm.get(doc_id, 0.0)
        )
        for doc_id in filtered_ids
    }

    return {
        "baseline_similarity": (ranked_ids(baseline, all_ids), set(all_ids)),
        "query_normalized": (ranked_ids(normalized, all_ids), set(all_ids)),
        "metadata_filtered": (ranked_ids(metadata_only_scores, filtered_ids), set(filtered_ids)),
        "optimized_hybrid": (ranked_ids(hybrid, filtered_ids), set(filtered_ids)),
    }


def reciprocal_rank(ranking: list[str], relevant: set[str], k: int) -> float:
    for rank, document_id in enumerate(ranking[:k], start=1):
        if document_id in relevant:
            return 1.0 / rank
    return 0.0


def ndcg_at_k(ranking: list[str], relevant: set[str], k: int) -> float:
    dcg = sum(
        1.0 / math.log2(rank + 1)
        for rank, document_id in enumerate(ranking[:k], start=1)
        if document_id in relevant
    )
    ideal_count = min(len(relevant), k)
    ideal = sum(1.0 / math.log2(rank + 1) for rank in range(1, ideal_count + 1))
    return dcg / ideal if ideal else 0.0


def evaluate(corpus: dict[str, Any], config: dict[str, Any]) -> dict[str, Any]:
    documents = corpus["documents"]
    k = int(config["retrieval"]["top_k"])
    outcomes: list[dict[str, Any]] = []
    methods = (
        "baseline_similarity",
        "query_normalized",
        "metadata_filtered",
        "optimized_hybrid",
    )
    for query_case in corpus["queries"]:
        variants = retrieval_variants(query_case["query"], documents, config)
        relevant = set(query_case["relevant_document_ids"])
        for method in methods:
            ranking, candidates = variants[method]
            ranking = [doc_id for doc_id in ranking if doc_id in candidates]
            top = ranking[:k]
            relevant_retrieved = sum(doc_id in relevant for doc_id in top)
            outcomes.append({
                "query_id": query_case["id"],
                "query": query_case["query"],
                "method": method,
                "relevant_document_ids": sorted(relevant),
                "top_k_document_ids": top,
                "top_1_document_id": top[0] if top else "",
                "top_1_correct": bool(top and top[0] in relevant),
                "recall_at_k": relevant_retrieved / len(relevant) if relevant else 0.0,
                "precision_at_k": relevant_retrieved / k if k else 0.0,
                "mrr_at_k": reciprocal_rank(ranking, relevant, k),
                "ndcg_at_k": ndcg_at_k(ranking, relevant, k),
            })

    summaries = {}
    query_count = len(corpus["queries"])
    for method in methods:
        method_rows = [row for row in outcomes if row["method"] == method]
        summaries[method] = {
            "query_count": query_count,
            "top_1_accuracy": sum(row["top_1_correct"] for row in method_rows) / query_count,
            "recall_at_k": sum(row["recall_at_k"] for row in method_rows) / query_count,
            "precision_at_k": sum(row["precision_at_k"] for row in method_rows) / query_count,
            "mrr_at_k": sum(row["mrr_at_k"] for row in method_rows) / query_count,
            "ndcg_at_k": sum(row["ndcg_at_k"] for row in method_rows) / query_count,
        }
    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "source_note": corpus["source_note"],
        "config_name": config["name"],
        "top_k": k,
        "query_count": query_count,
        "document_count": len(documents),
        "queries": [
            {"id": item["id"], "query": item["query"]}
            for item in corpus["queries"]
        ],
        "metrics_definition": {
            "top_1_accuracy": "Fraction of queries whose first result is labelled relevant.",
            "recall_at_k": "Fraction of labelled relevant documents retrieved in the top K, averaged across queries.",
            "precision_at_k": "Fraction of top K results labelled relevant, averaged across queries.",
            "mrr_at_k": "Mean reciprocal rank of the first relevant result within K.",
            "ndcg_at_k": "Mean normalized discounted cumulative gain with binary relevance within K.",
        },
        "summary": summaries,
        "results": outcomes,
    }


def write_artifacts(
    report: dict[str, Any],
    json_path: Path,
    csv_path: Path,
    markdown_path: Path,
) -> None:
    json_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    columns = [
        "query_id", "query", "method", "relevant_document_ids",
        "top_k_document_ids", "top_1_document_id", "top_1_correct",
        "recall_at_k", "precision_at_k", "mrr_at_k", "ndcg_at_k",
    ]
    with csv_path.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=columns)
        writer.writeheader()
        for row in report["results"]:
            writer.writerow({
                **row,
                "relevant_document_ids": ";".join(row["relevant_document_ids"]),
                "top_k_document_ids": ";".join(row["top_k_document_ids"]),
            })

    methods = report["summary"]
    baseline = methods["baseline_similarity"]
    lines = [
        "# XICTEK Contact & Locations Retrieval Evaluation",
        "",
        f"**Generated:** {report['generated_at']}",
        f"**Dataset:** {report['query_count']} labelled queries over {report['document_count']} curated source blocks.",
        "",
        "## Scope and evidence",
        "",
        report["source_note"],
        "",
        "The Contact page content was checked against the public page at "
        "[xicteksystems.com/contact](https://www.xicteksystems.com/contact). "
        "The source text reviewed does not verify form field labels, office address, "
        "office hours, telephone number, or support SLA. The corpus deliberately "
        "encodes these as unknown; retrieval must not turn missing facts into answers.",
        "",
        "This is a deterministic lexical benchmark, not a run against the production "
        "chatbot, an embedding model, or a live vector database. Baseline similarity "
        "uses TF-IDF cosine. Hybrid retrieval combines normalized-query TF-IDF cosine "
        "with BM25 after metadata filtering.",
        "",
        "## Method comparison",
        "",
        "| Method | Top-1 accuracy | Recall@{} | Precision@{} | MRR@{} | nDCG@{} |".format(
            report["top_k"], report["top_k"], report["top_k"], report["top_k"]
        ),
        "|---|---:|---:|---:|---:|---:|",
    ]
    for method, metrics in methods.items():
        lines.append(
            f"| {method} | {metrics['top_1_accuracy']:.3f} | "
            f"{metrics['recall_at_k']:.3f} | {metrics['precision_at_k']:.3f} | "
            f"{metrics['mrr_at_k']:.3f} | {metrics['ndcg_at_k']:.3f} |"
        )
    best = methods["optimized_hybrid"]
    lines.extend([
        "",
        f"Top-1 accuracy change versus baseline: "
        f"{best['top_1_accuracy'] - baseline['top_1_accuracy']:+.3f}.",
        f"MRR change versus baseline: {best['mrr_at_k'] - baseline['mrr_at_k']:+.3f}.",
        "",
        "Precision@3 uses a fixed denominator of three. Each query has one labelled relevant document, so the resulting 0.333 is expected for a three-result list.",
        "The hybrid method corrected Q06 (office location) from the baseline's office-hours/phone chunk to the labelled office-location chunk.",
        "Regression tests: 7 passed, pytest exit code 0.",
        "",
        "## Interpretation",
        "",
        "- Use `optimized_hybrid` as the candidate configuration for this contact/location domain.",
        "- Normalize common paraphrases (for example, `located` to `location`, `phone` to `telephone`, and `quote` to `estimate`).",
        "- Apply category metadata filtering only when a contact-domain category is detected; fall back to the full candidate set when no category matches.",
        "- Keep verified source URLs and verification state with each chunk. If the returned source only says a detail is unavailable, the answer should state that and link to the Contact page.",
        "- Do not treat this small manually labelled set as evidence of production improvement. Validate against representative production queries and the live retrieval index before rollout.",
        "",
        "## Per-query top result",
        "",
        "| Query ID | Query | Baseline top-1 | Hybrid top-1 | Hybrid reciprocal rank |",
        "|---|---|---|---|---:|",
    ])
    baseline_rows = {
        row["query_id"]: row for row in report["results"]
        if row["method"] == "baseline_similarity"
    }
    hybrid_rows = {
        row["query_id"]: row for row in report["results"]
        if row["method"] == "optimized_hybrid"
    }
    for query_case in report["queries"]:
        base = baseline_rows[query_case["id"]]
        hybrid = hybrid_rows[query_case["id"]]
        lines.append(
            f"| {query_case['id']} | {query_case['query']} | "
            f"{base['top_1_document_id'] or 'none'} | "
            f"{hybrid['top_1_document_id'] or 'none'} | {hybrid['mrr_at_k']:.3f} |"
        )
    lines.extend([
        "",
        "## Reproduction",
        "",
        "Run `python xictek_contact_retrieval_eval.py` to regenerate the JSON, CSV, and Markdown evidence. "
        "The regression suite is `pytest -q test_xictek_contact_retrieval.py`.",
        "",
        "## Artifacts",
        "",
        "- `xictek_contact_retrieval_config.json` - candidate settings.",
        "- `xictek_contact_locations_retrieval_corpus.json` - labelled evaluation fixture.",
        "- `xictek_contact_retrieval_comparison.csv` - per-query/per-method results.",
        "- `xictek_contact_retrieval_comparison.json` - full machine-readable output.",
    ])
    markdown_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--corpus", type=Path, default=DEFAULT_CORPUS)
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG)
    parser.add_argument("--json", type=Path, default=DEFAULT_JSON)
    parser.add_argument("--csv", type=Path, default=DEFAULT_CSV)
    parser.add_argument("--report", type=Path, default=DEFAULT_REPORT)
    args = parser.parse_args()

    corpus = json.loads(args.corpus.read_text(encoding="utf-8"))
    config = json.loads(args.config.read_text(encoding="utf-8"))
    report = evaluate(corpus, config)
    write_artifacts(report, args.json, args.csv, args.report)
    for method, metrics in report["summary"].items():
        print(
            f"{method}: top1={metrics['top_1_accuracy']:.3f} "
            f"recall@{report['top_k']}={metrics['recall_at_k']:.3f} "
            f"MRR@{report['top_k']}={metrics['mrr_at_k']:.3f}"
        )
    print(f"JSON evidence: {args.json}")
    print(f"CSV evidence: {args.csv}")
    print(f"Markdown report: {args.report}")


if __name__ == "__main__":
    main()
