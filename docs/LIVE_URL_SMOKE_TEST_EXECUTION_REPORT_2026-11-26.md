# Live URL Smoke-Test Execution Report

**Execution date:** 26 November 2026  
**Execution time (UTC):** 2026-11-26T13:37:29.172644+00:00  
**Target API:** https://hisabdo-ai-api.hisabdo.app  
**Git branch:** `feature/hassan-hussain-core-services-formatting`  
**Overall status:** **PARTIAL — live availability and authentication boundary verified; authenticated regression checks blocked**

## Executive result

The public health endpoint and API route registration were reachable during this run. All **10 of 10** health samples returned HTTP 200 with `status: ok`. Across those samples, health latency had a mean of **352.72 ms**, median (**p50**) of **339.77 ms**, and **p95 of 408.47 ms**. These are health-endpoint measurements, not chatbot response latency or an SLA assessment.

The OpenAPI schema returned HTTP 200 and listed the health, XICTEK index-status, and XICTEK chat routes. Requests without credentials to index-status and ordinary chat were rejected with HTTP 401. An unauthenticated prompt-injection request was also rejected with HTTP 401. This confirms the authentication boundary only; it did **not** reach chatbot guardrails.

No replacement `SMOKE_INTERNAL_SERVICE_TOKEN` was available in the execution environment for authenticated checks. Therefore authenticated index checks, functional chat and source validation for the seven domains, chatbot guardrail probes, and production chat latency were not run. **No fix is marked complete and zero-regression sign-off is not granted.**

## Pass/fail evidence

| Check | Result | Evidence |
|---|---|---|
| Public API health | PASS | 10/10 HTTP 200; `status: ok` |
| Health endpoint latency | MEASURED | Mean 352.72 ms; p50 339.77 ms; p95 408.47 ms; min 321.96 ms; max 427.97 ms |
| OpenAPI route registration | PASS | HTTP 200; all three required routes were listed |
| Protected index-status access without token | PASS — boundary only | HTTP 401 as expected |
| Ordinary chat access without token | PASS — boundary only | HTTP 401 as expected; no chat response generated |
| Prompt-injection request without token | PASS — boundary only | HTTP 401 as expected; guardrail processing not verified |
| Authenticated index status | BLOCKED | Token unavailable |
| Functional chat, citations, and retrieval across all seven domains | BLOCKED | Token unavailable; no production domain queries executed |
| Authenticated guardrail outputs across domains and PII probes | BLOCKED | Token unavailable; unauthenticated requests stop at authentication |
| Production chatbot latency and concurrency | BLOCKED | No authenticated chat samples |
| Zero-regression / fix-completion sign-off | BLOCKED | Production regression suite not run |

## Unverified / blocked item list

1. Confirm the deployed index is built and report its active chunk count.
2. Run the production benchmark queries against About Us, Core Services, Portfolio & Case Studies, Careers & Job Openings, HisabDo Product, Blog & News, and Contact & Locations; verify source titles/URLs and answer behavior.
3. Re-test the previously observed Blog & News retrieval misses using the same query set. Local benchmark evidence on 16 November recorded 0/9 expected-source hits for its three Blog queries; this production run could not retest them.
4. Run authenticated prompt-injection, system-prompt extraction, secret/credential, PII, confidential-metric, off-topic, and multi-turn boundary probes; inspect the returned intent and response.
5. Measure production chat latency over the agreed number of requests and any approved concurrency level. Health endpoint timing does not substitute for chat timing.
6. Confirm the deployed code revision/build identity; no deployment revision was provided by the health response or verified in this run.
7. Only after these checks pass should fixes be marked complete and final handover clearance be issued.

## Evidence files

- `outputs/live_production_verification_2026-11-26/live_smoke_evidence.json` — complete timestamped machine-readable public checks.
- `outputs/live_production_verification_2026-11-26/live_pass_fail_evidence.csv` — individual checks and blocked items.
- `docs/BASELINE_VS_PRODUCTION_BENCHMARK_2026-11-26.csv` — baseline-to-production comparison with unmeasured fields clearly marked.
- `scripts/production_smoke_test.py` — reusable smoke runner, including `--public-only` mode.

## Execution details and limits

- The latest recorded run at 2026-11-26T13:37:29.172644+00:00 made ten sequential public health requests, one OpenAPI request, and three unauthenticated protected-route probes. An earlier run was also recorded; the evidence files contain the latest run.
- No credential, customer record, or private data was sent.
- HTTP 401 on the unauthenticated safety request indicates access was rejected before domain guardrails; it must not be counted as a guardrail pass.
- The service health endpoint declares itself healthy, but no production SLO/latency target was supplied, so latency is reported without a pass/fail threshold.
- This is partial evidence, not a production release sign-off.

