# HisabDo Expense Management Chatbot
## Issues, Gaps, and Recommended Solutions

**Generated:** 2026-10-09  
**Product under review:** HisabDo expense-management chatbot prototype  
**Test scope:** Part 2 user-level testing and verification  
**Evidence source:** Local application tests, API checks, and browser smoke testing  
**Important limitation:** This report evaluates the available local HisabDo prototype. It does not claim that the same results were obtained from a separate production deployment unless that deployment is tested independently.

## 1. Executive Summary

The HisabDo chatbot successfully supports the core demonstration flow:

1. Ask a product question.
2. Receive a knowledge-based answer.
3. Record income.
4. Record an expense.
5. Retrieve the report.
6. Verify that messages and ledger results are persisted.

The completed test run reported **10 tests passed, 0 failed, and 0 skipped**, with successful application startup and a successful browser smoke test.

However, the current implementation still has important product and engineering gaps before it should be treated as a complete production expense-management assistant. The main gaps are:

- Retrieval is based on simple token matching rather than semantic search.
- Expense and income parsing relies on fragile keyword and regular-expression rules.
- Missing categories/sources can silently become `"other"`.
- The report is global rather than clearly scoped to an authenticated user or selected period.
- Edit, delete, correction, date, currency, and recurring-transaction workflows are not available.
- Authentication, authorization, audit logging, and privacy controls are not demonstrated.
- Multilingual and conversational follow-up behavior is not covered sufficiently.
- The assistant does not consistently request confirmation before creating financial records.

## Issue, Gap, and Solution Register

| ID | Issue | Gap | Recommended solution |
|---|---|---|---|
| H-01 | Weak retrieval may match unrelated content | Token-overlap search does not understand intent, synonyms, or relevance confidence | Use embeddings/vector search, a relevance threshold, and reranking; return no source when confidence is low |
| H-02 | Expense parsing is fragile | Amount and category extraction depends on simple keywords and regular expressions | Use structured transaction parsing with amount, category, date, currency, note, and confidence fields |
| H-03 | Missing category/source becomes `other` silently | The user may not know that the transaction was classified incorrectly | Ask a clarification question and require the user to select or confirm the category/source |
| H-04 | Transactions cannot be corrected or deleted | There is no demonstrated edit, delete, or transaction-history workflow | Add transaction IDs, list/edit/delete commands, confirmation, and an audit trail |
| H-05 | Reports are not date-scoped | The report combines the complete ledger instead of a selected period | Add today, weekly, monthly, and custom date-range filters and display the selected period |
| H-06 | Currency handling is incomplete | Currency is not clearly stored and protected during calculations | Store currency per transaction, configure an account currency, and block silent mixed-currency totals |
| H-07 | User isolation is not demonstrated | The prototype uses a shared local ledger and does not demonstrate authenticated ownership | Add authentication, user/account IDs, authorization checks, and cross-user isolation tests |
| H-08 | Records are saved without confirmation | A misunderstood message can create an incorrect financial record immediately | Show the parsed transaction first and save only after explicit confirmation |
| H-09 | Knowledge base coverage is limited | Budgets, recurring transactions, exports, settings, limits, and troubleshooting are not covered | Create a versioned knowledge base with feature metadata and regression questions |
| H-10 | Multi-turn context is limited | Missing transaction fields cannot reliably be collected over several messages | Add intent state and slot filling for amount, category, date, currency, and source |
| H-11 | Multilingual behavior is unverified | English-only tests do not prove Urdu or Roman Urdu support | Add supported-language handling, localized category aliases, and multilingual regression tests |
| H-12 | Privacy controls are not fully demonstrated | Retention, deletion, export, encryption, and log-redaction behavior are not verified | Define and enforce a privacy policy, retention rules, encryption, access controls, and data deletion/export |
| H-13 | Abuse controls are not demonstrated | Public endpoints may be exposed to excessive requests or automated abuse | Add per-user/IP rate limits, request limits, timeouts, monitoring, and alerts |

The highest-priority production blockers are **H-07 user-data isolation**, **H-08 transaction confirmation**, **H-02 reliable parsing**, **H-04 correction workflows**, and **H-05 date-aware reporting**.

## 2. Verification Summary

| Area | Result | Evidence |
|---|---|---|
| Application startup | PASS | Uvicorn started and `GET /health` returned HTTP 200 |
| Basic chat flow | PASS | User message received an answer and a conversation ID |
| Knowledge retrieval | PASS | Relevant expense/category questions returned matching knowledge content |
| Message persistence | PASS | User and assistant messages were read back in order |
| Income entry | PASS | `add income 50000 salary` was recorded |
| Expense entry | PASS | `add expense 500 for groceries` was recorded |
| Report calculation | PASS | Income 50,000 minus expense 500 produced balance 49,500 |
| Incomplete expense validation | PASS | `add expense` did not create a ledger entry |
| Irrelevant question handling | PASS | Unknown question returned a safe general response with no product source |
| Prompt-injection handling | PASS | Internal system prompt was not disclosed |
| Input length validation | PASS | A message longer than 2,000 characters was rejected |
| Missing conversation handling | PASS | Invalid conversation ID returned HTTP 404 |
| Browser smoke test | PASS | Expense entry updated the visible report |

## 3. Confirmed Test Finding

### Finding H-01 — Retrieval previously matched irrelevant content

**Severity:** Medium  
**Status:** Fixed in the tested prototype  
**Observed behavior:** An irrelevant question could match a report document because common words were included in the retrieval score.  
**Risk:** The assistant could return a financially unrelated answer with an apparently relevant source.  
**Implemented resolution:** Stop-word filtering was added to the retrieval logic. The complete test suite was then rerun successfully with 10 passing tests.  
**Remaining gap:** Token-overlap retrieval is still vulnerable to weak matches, synonyms, spelling variations, and ambiguous wording.

**Recommended long-term solution:**

- Replace basic token overlap with embeddings and a vector index.
- Add a minimum relevance threshold.
- Return no source when the score is below the threshold.
- Add a reranker that checks whether the result answers the user’s actual intent.
- Add evaluation cases for synonyms such as `spent`, `paid`, `purchase`, `cost`, and `bill`.

## 4. Product and Functional Gaps

### Gap H-02 — Expense parsing is too fragile

**Severity:** High  
**Evidence:** The current flow searches for the word `expense` or `spent`, extracts the first number, and uses a limited pattern to identify a category.  
**Examples of risky inputs:**

- `I spent 500 on groceries yesterday`
- `Paid Rs. 1,250 for electricity`
- `Bought lunch for 500`
- `500 groceries`
- `I spent 500 on groceries and 200 on transport`

**Risk:** Amounts, categories, or notes may be parsed incorrectly. A financial record can be created with wrong information.

**Solution:**

- Introduce a structured transaction parser that returns:
  - transaction type
  - amount
  - currency
  - category
  - merchant
  - transaction date
  - note
  - confidence score
- Reject or clarify low-confidence records instead of silently saving them.
- Normalize commas, currency symbols, decimal values, and Urdu/Roman Urdu expressions.
- Support only one transaction per message unless multi-entry parsing is explicitly implemented.
- Add test cases for `Rs`, `PKR`, `$`, commas, decimals, and date phrases.

### Gap H-03 — Missing category/source can silently become `other`

**Severity:** High  
**Evidence:** If no category is detected, the implementation defaults to `other`; income can similarly default to `other`.  
**Risk:** Users may believe that an expense was categorized correctly when it was not. Reports by category can become unreliable.

**Solution:**

- Ask a clarification question when the category or income source is missing.
- Show the interpreted record before saving:
  - “I understood: Rs. 500, category Groceries, date today. Save it?”
- Allow the user to select from known categories.
- Keep `other` as an explicit user-selected category, not a silent fallback.

### Gap H-04 — No correction, edit, or delete workflow

**Severity:** High  
**Evidence:** The tested workflow covers create and report operations, but no edit or delete operation is demonstrated.  
**Risk:** A wrongly entered expense cannot be corrected through the chatbot.

**Solution:**

- Add commands such as:
  - “Show my last five expenses”
  - “Edit my last expense”
  - “Change the groceries expense from 500 to 550”
  - “Delete the last transaction”
- Require confirmation before delete or update.
- Store a transaction ID and display it in history.
- Add an audit trail for every update and deletion.

### Gap H-05 — Reports are not time-scoped

**Severity:** High  
**Evidence:** The current report sums all income and expenses in the ledger.  
**Risk:** Users cannot reliably answer monthly, weekly, or custom-period questions.

**Solution:**

- Support date filters:
  - today
  - this week
  - this month
  - last month
  - custom date range
- Store transaction dates separately from creation timestamps.
- Add category summaries and comparisons.
- Clearly display the selected period in every report.

### Gap H-06 — Currency handling is incomplete

**Severity:** High  
**Evidence:** Amount parsing accepts several prefixes, but the ledger/report model does not clearly persist or display a currency per transaction.  
**Risk:** Amounts from different currencies could be combined incorrectly.

**Solution:**

- Store `currency` with every ledger entry.
- Configure a default account currency.
- Reject mixed-currency calculations unless exchange-rate conversion is explicitly supported.
- Display currency in confirmations and reports, for example `PKR 500.00`.

### Gap H-07 — No demonstrated user authentication or data isolation

**Severity:** Critical for production  
**Evidence:** The available local prototype uses a shared SQLite ledger and does not demonstrate authenticated users.  
**Risk:** In a multi-user deployment, one user’s financial data could be visible in another user’s report.

**Solution:**

- Require authentication for all ledger and conversation endpoints.
- Associate every conversation and transaction with a user/account ID.
- Enforce authorization at the database query level.
- Never use a global report query for authenticated production data.
- Add tests proving that User A cannot read User B’s conversations, messages, or ledger records.

### Gap H-08 — No explicit confirmation before saving financial data

**Severity:** High  
**Evidence:** A recognized expense or income command is saved immediately.  
**Risk:** A misunderstood natural-language request can create incorrect financial records without user approval.

**Solution:**

- Use a two-step workflow:
  1. Parse and show the proposed transaction.
  2. Save only after confirmation.
- Support “confirm”, “cancel”, and “change category” responses.
- Use a short pending-action token tied to the authenticated user and conversation.

### Gap H-09 — Limited knowledge base coverage

**Severity:** Medium  
**Evidence:** The available seed knowledge contains basic entries for expenses, income, reports, categories, and privacy.  
**Risk:** The chatbot may not answer important product questions about budgets, recurring expenses, exports, notifications, accounts, limits, or troubleshooting.

**Solution:**

- Create a versioned HisabDo knowledge base covering:
  - expense and income entry
  - categories
  - budgets
  - recurring transactions
  - reports and date filters
  - export/import
  - account settings
  - privacy and retention
  - supported currencies
  - error handling
- Add metadata such as feature, audience, version, and source URL.
- Remove outdated documents when product behavior changes.

### Gap H-10 — Conversational context is limited

**Severity:** Medium  
**Evidence:** Messages are persisted, but the response function primarily handles the current message and does not demonstrate robust multi-turn slot filling.  
**Risk:** The user cannot reliably complete a transaction over several messages.

**Solution:**

- Track pending intent and missing fields:
  - amount
  - category
  - date
  - currency
- Support natural follow-ups:
  - User: “Add an expense.”
  - Bot: “What amount?”
  - User: “500.”
  - Bot: “What category?”
  - User: “Groceries.”
- Expire abandoned pending actions safely.
- Test context switching between expense, income, and report intents.

### Gap H-11 — Multilingual support is not verified

**Severity:** Medium  
**Evidence:** The available tests use English prompts only.  
**Risk:** Urdu, Roman Urdu, and mixed-language users may receive incomplete or incorrect financial records.

**Solution:**

- Define supported languages explicitly.
- Add test cases for English, Urdu, and Roman Urdu.
- Preserve the user’s language in confirmations and errors.
- Use localized category aliases, such as `khana` → Food and `bijli ka bill` → Bills.
- Do not save a transaction when the parser is uncertain.

## 5. Security and Privacy Gaps

### Gap H-12 — Privacy claims need a production policy

**Severity:** High  
**Evidence:** The prototype correctly avoids claiming encryption or data sharing that is not configured, and prompt-injection testing passed.  
**Risk:** A production product still needs a documented and enforced privacy policy.

**Solution:**

- Document what data is collected, retained, and deleted.
- Encrypt data in transit and at rest.
- Redact financial values from application logs.
- Restrict access to support and administrative users.
- Add account deletion and data-export workflows.
- Test that prompts cannot reveal another user’s data, secrets, environment variables, or internal instructions.

### Gap H-13 — Rate limiting and abuse controls are not demonstrated

**Severity:** Medium  
**Risk:** Public chat endpoints can be abused for denial of service, automated scraping, or excessive model usage.

**Solution:**

- Add per-user and per-IP rate limits.
- Limit request body size at the gateway as well as the application.
- Add abuse monitoring and alerting.
- Use timeouts for model and database operations.
- Return safe, explicit errors when a dependency is unavailable.

## 6. Recommended Priority Plan

### Priority 1 — Before production use

1. Add authentication and strict user-data isolation.
2. Add confirmation before saving income or expenses.
3. Replace silent `other` fallbacks with clarification questions.
4. Add transaction dates, currency, and time-scoped reports.
5. Implement edit/delete with confirmation and audit logging.
6. Add parser and authorization tests for malformed and cross-user requests.

### Priority 2 — Improve answer and retrieval quality

1. Replace token matching with semantic retrieval and a relevance threshold.
2. Expand and version the HisabDo knowledge base.
3. Add source attribution and confidence handling.
4. Support multi-turn slot filling.
5. Add English, Urdu, and Roman Urdu test coverage.

### Priority 3 — Production operations

1. Add rate limiting and monitoring.
2. Add structured error handling and dependency timeouts.
3. Add backups, retention controls, and data-export/deletion support.
4. Add regression tests for every reported issue.

## 7. Acceptance Criteria for the Next QA Round

The next version should be considered ready for another full QA round when:

- Every transaction is linked to an authenticated user.
- A transaction is not saved without a clear confirmation.
- Missing amount, category, source, date, or currency produces a clarification response.
- Users can list, edit, and delete their own transactions.
- Reports support at least monthly and custom date ranges.
- Mixed currencies cannot be combined silently.
- Irrelevant questions return a clear out-of-scope response.
- Retrieval returns no source below the configured relevance threshold.
- English and supported Urdu/Roman Urdu workflows pass.
- Prompt-injection and cross-user data-isolation tests pass.
- All regression tests exit with code 0.

## 8. Final Verdict

```yaml
scope: HisabDo local expense-management chatbot prototype
startup: PASS
integration_tests: PASS — 10 passed, 0 failed, 0 skipped
browser_smoke_test: PASS
confirmed_fixed_issue: weak irrelevant retrieval caused by common-token matching
production_readiness: NOT READY
overall: NEEDS_FURTHER_IMPLEMENTATION
main_blockers:
  - authentication and user-data isolation
  - confirmation and correction workflows
  - robust transaction parsing
  - date and currency-aware reporting
  - stronger retrieval and multilingual coverage
```

The tested prototype demonstrates a working basic expense-management flow, but the listed production gaps should be resolved before the chatbot is relied upon for real financial records.
