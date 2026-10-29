# XICTEK Contact & Locations Retrieval Evaluation

**Generated:** 2026-10-28T05:46:46.239160+00:00
**Dataset:** 15 labelled queries over 6 curated source blocks.

## Scope and evidence

Curated from the publicly retrievable XICTEK Systems Contact page and the previously prepared contact/location cleanup blocks. These records are evaluation fixtures, not a production knowledge-base export.

The Contact page content was checked against the public page at [xicteksystems.com/contact](https://www.xicteksystems.com/contact). The source text reviewed does not verify form field labels, office address, office hours, telephone number, or support SLA. The corpus deliberately encodes these as unknown; retrieval must not turn missing facts into answers.

This is a deterministic lexical benchmark, not a run against the production chatbot, an embedding model, or a live vector database. Baseline similarity uses TF-IDF cosine. Hybrid retrieval combines normalized-query TF-IDF cosine with BM25 after metadata filtering.

## Method comparison

| Method | Top-1 accuracy | Recall@3 | Precision@3 | MRR@3 | nDCG@3 |
|---|---:|---:|---:|---:|---:|
| baseline_similarity | 0.933 | 1.000 | 0.333 | 0.967 | 0.975 |
| query_normalized | 1.000 | 1.000 | 0.333 | 1.000 | 1.000 |
| metadata_filtered | 0.933 | 1.000 | 0.333 | 0.967 | 0.975 |
| optimized_hybrid | 1.000 | 1.000 | 0.333 | 1.000 | 1.000 |

Top-1 accuracy change versus baseline: +0.067.
MRR change versus baseline: +0.033.

Precision@3 uses a fixed denominator of three. Each query has one labelled relevant document, so the resulting 0.333 is expected for a three-result list.
The hybrid method corrected Q06 (office location) from the baseline's office-hours/phone chunk to the labelled office-location chunk.
Regression tests: 7 passed, pytest exit code 0.

## Interpretation

- Use `optimized_hybrid` as the candidate configuration for this contact/location domain.
- Normalize common paraphrases (for example, `located` to `location`, `phone` to `telephone`, and `quote` to `estimate`).
- Apply category metadata filtering only when a contact-domain category is detected; fall back to the full candidate set when no category matches.
- Keep verified source URLs and verification state with each chunk. If the returned source only says a detail is unavailable, the answer should state that and link to the Contact page.
- Do not treat this small manually labelled set as evidence of production improvement. Validate against representative production queries and the live retrieval index before rollout.

## Per-query top result

| Query ID | Query | Baseline top-1 | Hybrid top-1 | Hybrid reciprocal rank |
|---|---|---|---|---:|
| Q01 | How do I get in touch with XICTEK about a project? | contact_general | contact_general | 1.000 |
| Q02 | Where can I send my product idea? | contact_general | contact_general | 1.000 |
| Q03 | What is the contact form asking me to fill in? | contact_form | contact_form | 1.000 |
| Q04 | Which fields are required on the inquiry form? | contact_form | contact_form | 1.000 |
| Q05 | Does the contact page confirm my submission? | contact_form | contact_form | 1.000 |
| Q06 | Where is the XICTEK office located? | office_hours_phone | office_location | 1.000 |
| Q07 | What is the company's street address and city? | office_location | office_location | 1.000 |
| Q08 | What are the office opening hours? | office_hours_phone | office_hours_phone | 1.000 |
| Q09 | What phone number should I call? | office_hours_phone | office_hours_phone | 1.000 |
| Q10 | Can I visit your office? Please share the map. | office_location | office_location | 1.000 |
| Q11 | Do you provide support after launch? | post_launch_support | post_launch_support | 1.000 |
| Q12 | What are your maintenance response times and support hours? | post_launch_support | post_launch_support | 1.000 |
| Q13 | Can I get a quote or project estimate? | contact_general | contact_general | 1.000 |
| Q14 | How long could my web application take to build? | project_faq | project_faq | 1.000 |
| Q15 | Do you work with startups and what is your process? | project_faq | project_faq | 1.000 |

## Reproduction

Run `python xictek_contact_retrieval_eval.py` to regenerate the JSON, CSV, and Markdown evidence. The regression suite is `pytest -q test_xictek_contact_retrieval.py`.

## Artifacts

- `xictek_contact_retrieval_config.json` - candidate settings.
- `xictek_contact_locations_retrieval_corpus.json` - labelled evaluation fixture.
- `xictek_contact_retrieval_comparison.csv` - per-query/per-method results.
- `xictek_contact_retrieval_comparison.json` - full machine-readable output.
