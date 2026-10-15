# XICTEK Chatbot Testing & Quality Check

**Tester:** Ali Hassan  
**Task:** Test 12–15 common chatbot queries across updated functions and verify that responses are polite, brief, and include official source page links.  
**Target:** [XICTEK Systems](https://www.xicteksystems.com/)  
**Method:** Live browser testing of the public XICTEK AI Assistant  
**Date:** 15 October 2026  
**Queries tested:** 15

## Summary

| Result | Count |
|---|---:|
| Pass | 6 |
| Partial or quality issue | 4 |
| Fail | 5 |
| Total | 15 |

The assistant generally returned short, polite answers for basic contact,
technology, mobile-app, process, support, timeline, and startup questions.
However, several responses returned non-canonical links, unrelated content, or
technical API errors. The project-estimate and office-hours queries returned
HisabDo content instead of XICTEK information.

## Query log

| # | Query | Response summary | Source/link check | Status |
|---:|---|---|---|---|
| 1 | What services do you offer? | Listed only SaaS Development and Cloud Solutions. | XICTEK blog links were returned, but the complete `/services` page was not linked. | Partial |
| 2 | How can I contact you? | Clearly said users can contact XICTEK through its contact page. | Official `/contact` link included. | Pass |
| 3 | What technologies do you use? | Briefly reported 20+ technologies, frameworks, platforms, and tools. | Official `/technologies` link included. | Pass |
| 4 | Can you build a web application? | Briefly mentioned React, Next.js, and TypeScript. | Official `/services/web-development` link included with a related blog link. | Pass |
| 5 | Do you build mobile apps? | Mentioned Flutter, React Native, and iOS/Android apps. | Official `/services/mobile-app-development` link included. | Pass |
| 6 | Do you provide AI solutions? | Returned `Unexpected token '<', "<!DOCTYPE "... is not valid JSON`. | No source link. | Fail — formatting/API error |
| 7 | Can you develop SaaS products? | Returned the same JSON/HTML parsing error. | No source link. | Fail — formatting/API error |
| 8 | Can I see your portfolio? | Said portfolio screenshots were available. | Linked to the homepage instead of `/portfolio`. | Partial — wrong canonical link |
| 9 | What is your development process? | Gave a brief business-outcome/process explanation. | Relevant process blog link included, but duplicated. | Partial — duplicate formatting |
| 10 | Do you provide post-launch support? | Clearly confirmed maintenance, support, and enhancement packages. | Relevant maintenance-services link included. | Pass |
| 11 | How long does a typical project take? | Gave a simple web-app estimate of 4–8 weeks and complex systems of 3–6 months. | Contact link included, but an unrelated internship link was also returned. | Partial — irrelevant extra link |
| 12 | Do you work with startups? | Clearly said XICTEK works with startups, SMEs, and enterprises. | Portfolio and contact links included. | Pass |
| 13 | Where is XICTEK located? | Did not provide a location; only suggested requesting a consultation. | Returned unrelated mobile/software-company blog links. | Fail — incomplete answer and irrelevant links |
| 14 | Can I get a project estimate? | Returned HisabDo personal budgeting steps. | HisabDo links; no XICTEK project/contact source. | Fail — cross-product result |
| 15 | What are your office hours? | Returned HisabDo business-expense categories. | HisabDo links; no XICTEK office-hours answer. | Fail — cross-product result |

## Formatting and quality issues logged

1. AI and SaaS queries produced a raw JSON parsing error instead of a
   conversational answer.
2. The development-process response returned the same source link twice.
3. Several responses returned blog or homepage links instead of the canonical
   official page for the requested function.
4. The timeline response included an unrelated internship link.
5. The location response did not answer the question and returned irrelevant
   links.
6. Project-estimate and office-hours queries crossed into HisabDo content.
7. The service overview was incomplete because it listed only two services.

## Acceptance criteria for retesting

- Every query returns a non-empty, polite, conversational answer.
- Each answer is brief enough for chat and does not expose raw JSON, HTML, or
  stack/parser errors.
- Every answer includes at least one official XICTEK source link that directly
  supports the answer.
- Duplicate links and unrelated links are removed.
- XICTEK sales, office, location, and service questions never return HisabDo
  content.
- AI and SaaS queries return their dedicated XICTEK service pages.
