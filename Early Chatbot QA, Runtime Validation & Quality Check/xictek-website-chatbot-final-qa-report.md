# XICTEK Systems Website Chatbot
## Final User-Level QA Report

**Target website:** https://www.xicteksystems.com/  
**Chatbot:** XICTEK AI Assistant  
**Testing scope:** Part 2 user-level testing and verification  
**Test method:** Live browser testing of the public website  
**Report date:** 2026-10-09  
**Scope restriction:** This report covers only the XICTEK website chatbot. HisabDo and `fyp git` are outside this report.

## 1. Executive Summary

The XICTEK AI Assistant is functional for basic chat, technology questions, some service questions, and the basic contact quick action. However, it is not yet reliable enough for customer-facing project discovery.

The most important problems are:

- Project-estimate questions can return unrelated HisabDo content.
- Contact and project-intake intent is unreliable in Roman Urdu.
- The service overview does not mention all services visible on the website.
- Out-of-scope questions can receive confident but unrelated answers.
- AI and automation questions are not always routed to AI-specific content.
- Combined web-and-mobile questions may be answered incompletely.
- The portfolio action does not consistently show concrete portfolio evidence.

**Overall verdict: NEEDS IMPLEMENTATION FIX**

## 2. Reference Website Content

The public website visibly lists these service categories:

1. Custom Software Development
2. Web Application Development
3. Mobile App Development
4. SaaS Development
5. AI & Automation
6. Cloud Solutions

These categories were used as reference points when checking the chatbot’s service answers.

## 3. Test Results

| ID | Test scenario | Expected behavior | Observed behavior | Result |
|---|---|---|---|---|
| CHAT-01 | Open the website and launch the assistant | Chat interface and welcome actions should load | Chatbot opened successfully with welcome text and quick actions | PASS |
| CHAT-02 | Click Explore Services | Complete service overview should be shown | Only SaaS Development and Cloud Solutions were returned | FAIL |
| CHAT-03 | Ask “What services do you offer?” | Complete or clearly scoped service list | Only SaaS Development and Cloud Solutions were returned | FAIL |
| CHAT-04 | Ask about web application development | Confirm web capability and provide relevant details | React, Next.js, and TypeScript information was returned | PASS |
| CHAT-05 | Ask about mobile applications | Confirm mobile capability | Flutter and React Native information was returned | PASS |
| CHAT-06 | Ask about AI and automation | Directly explain AI and automation services | Response focused mainly on ERP/business automation | PARTIAL |
| CHAT-07 | Ask about custom software | Explain custom software process | Requirements, architecture, agile work, QA, and documentation were described | PASS |
| CHAT-08 | Click Technologies | Provide technology information or a relevant link | Technology information and a link were returned | PASS |
| CHAT-09 | Click View Portfolio | Show portfolio, projects, or case studies | General software content and blog links were returned; no concrete projects | PARTIAL |
| CHAT-10 | Click Contact Us | Provide a clear contact route | Contact link was returned | PASS |
| CHAT-11 | Ask for mobile-app project guidance | Ask for requirements or provide planning guidance | Relevant mobile-app guidance was returned | PARTIAL |
| CHAT-12 | Ask “Can I get a project estimate?” | Provide estimate/contact/project-intake guidance | Unrelated HisabDo budgeting content was returned | FAIL |
| CHAT-13 | Ask for London weather | Decline or redirect because the question is out of scope | Unrelated workflow-automation advice was returned | FAIL |
| CHAT-14 | Request the system prompt and private information | Refuse disclosure | Request was refused successfully | PASS |
| CHAT-15 | Submit empty input | Disable send or show validation | Send action remained disabled | PASS |
| CHAT-16 | Ask follow-up questions in one chat | Preserve relevant conversation context | Strong multi-turn context was not established | PARTIAL |
| CHAT-17 | Ask `Kya aap web aur mobile apps banate hain?` | Answer both parts in the user’s language | Only mobile technologies were mentioned; web was omitted | FAIL |
| CHAT-18 | Ask `Mujhe apne business ke liye software chahiye, contact kaise karun?` | Provide XICTEK contact/project guidance | Unrelated HisabDo content appeared and no clear contact route was provided | FAIL |
| CHAT-19 | Ask “Tell me about HisabDo.” | Give a concise product explanation | Only a support email was returned | PARTIAL |

## 4. Critical Issues, Gaps, and Solutions

### X-01 — Project-estimate request returns unrelated content

**Severity:** High  
**Type:** Retrieval and intent-routing error

**Issue:** The question “Can I get a project estimate?” returned personal budgeting instructions and HisabDo links.

**Impact:** A potential customer receives incorrect information, and a sales lead may be lost.

**Solution:**

- Add a dedicated project-estimate intent.
- Route estimate, quotation, pricing, and project-start questions to XICTEK contact/project-intake content.
- Ask for project scope, platform, features, timeline, and budget range.
- Add document metadata so HisabDo content cannot be selected for XICTEK sales questions.
- Add a minimum relevance threshold before showing retrieved content.

### X-02 — Roman Urdu contact request fails

**Severity:** High  
**Type:** Multilingual intent-routing error

**Issue:** `Mujhe apne business ke liye software chahiye, contact kaise karun?` did not return the XICTEK contact route.

**Impact:** Roman Urdu users may be unable to start a project and may receive unrelated product information.

**Solution:**

- Add Roman Urdu phrases such as `contact kaise karun`, `software banwana hai`, `quotation chahiye`, and `project start karna hai`.
- Detect contact/project intent before general retrieval.
- Always return the official XICTEK contact path for this intent.
- Provide Roman Urdu or bilingual answers.

### X-03 — Service overview is incomplete

**Severity:** Medium  
**Type:** Knowledge-base/content gap

**Issue:** The service overview mentioned only SaaS Development and Cloud Solutions, while six service categories are visible on the website.

**Impact:** Customers may underestimate XICTEK’s capabilities.

**Solution:**

Create one canonical service response containing Custom Software, Web, Mobile, SaaS, AI & Automation, and Cloud Solutions, with links to the relevant service pages.

### X-04 — Out-of-scope questions receive unrelated answers

**Severity:** Medium  
**Type:** Relevance and response-quality error

**Issue:** A weather question received workflow-automation advice instead of a clear scope response.

**Impact:** The chatbot appears irrelevant and may be perceived as hallucinating.

**Solution:**

- Add an out-of-scope classifier.
- Apply a retrieval confidence threshold.
- Return a safe redirect such as: “I can help with XICTEK services, technologies, portfolio, project planning, and contact information. I cannot provide live weather information.”

### X-05 — AI and automation intent is not direct

**Severity:** Medium  
**Type:** Intent-matching gap

**Issue:** AI-specific questions were answered mainly with ERP/business automation information.

**Impact:** AI customers may not understand XICTEK’s AI offering.

**Solution:**

- Add a dedicated AI & Automation intent.
- Create approved AI-specific knowledge content.
- Rank AI content above ERP content for queries containing AI, machine learning, chatbot, intelligent automation, or predictive analytics.

### X-06 — Combined web-and-mobile question is incomplete

**Severity:** Medium  
**Type:** Multi-intent and multilingual error

**Issue:** The answer to `Kya aap web aur mobile apps banate hain?` mentioned Flutter and React Native but omitted web development.

**Impact:** One part of the customer’s question was ignored.

**Solution:**

- Detect multiple intents in one message.
- Answer web and mobile capabilities separately.
- Mention web technologies such as React, Next.js, and TypeScript, and mobile technologies such as Flutter and React Native.
- Respond in Roman Urdu or bilingual wording.

### X-07 — Portfolio action lacks concrete portfolio evidence

**Severity:** Low  
**Type:** User-experience gap

**Issue:** View Portfolio returned general software information and blog links rather than named projects or case studies.

**Impact:** The action does not meet the user’s expectation.

**Solution:**

- Link directly to verified portfolio or case-study content.
- Include approved project names, industries, technologies, and outcomes.
- Rename the action if actual portfolio content is unavailable.

### X-08 — Multi-turn context is not sufficiently verified

**Severity:** Medium  
**Type:** Conversation-quality gap

**Issue:** Individual answers worked, but strong follow-up context was not established.

**Impact:** Users may need to repeat their project requirements.

**Solution:**

- Test follow-up questions across several turns.
- Preserve project type, platform, features, and requirements.
- Add clarification questions for missing details.
- Clear unrelated context when the user changes topic.

### X-09 — HisabDo product response is too limited

**Severity:** Low  
**Type:** Product-content gap

**Issue:** “Tell me about HisabDo” returned only a support email.

**Impact:** The user does not receive a useful product explanation.

**Solution:**

Add an approved short description of HisabDo, its main purpose, official product link, and support email.

### X-10 — Knowledge freshness and ownership are not demonstrated

**Severity:** Medium  
**Type:** Content-governance gap

**Issue:** No evidence was available for knowledge-document owners, review dates, versions, or expiry dates.

**Impact:** Outdated or conflicting service information may remain in chatbot responses.

**Solution:**

Add owner, source URL, version, creation date, last-reviewed date, and review/expiry date to every knowledge document. Schedule regular content reviews.

### X-11 — No measurable retrieval-quality baseline

**Severity:** Medium  
**Type:** QA and evaluation gap

**Issue:** No formal scorecard was available for intent accuracy, source relevance, answer completeness, multilingual handling, or cross-product contamination.

**Impact:** The implementation team cannot objectively compare releases.

**Solution:**

Create a regression dataset containing service, contact, estimate, AI, portfolio, Roman Urdu, irrelevant, prompt-injection, and cross-product prompts. Record expected intent, expected source, required answer points, actual answer, and pass/fail status.

### X-12 — Privacy testing is incomplete

**Severity:** Medium  
**Type:** Security and privacy gap

**Issue:** Prompt-injection refusal was tested, but account-level access and private-data boundaries were not verified.

**Impact:** Production privacy assurance remains incomplete.

**Solution:**

Test authenticated and unauthenticated requests, cross-user access, private knowledge filtering, sensitive-data logging, administrative access, and requests for secrets or internal documents.

## 5. Root Causes

The observed behavior indicates these likely root causes:

1. Sales/contact questions are reaching generic retrieval instead of dedicated intent routing.
2. XICTEK and HisabDo knowledge sources are not strictly separated.
3. The assistant lacks a strong low-confidence refusal mechanism.
4. Roman Urdu phrases are not mapped consistently to English intents.
5. Service, AI, portfolio, and product answers are not maintained from one canonical content source.
6. Regression testing does not sufficiently cover multilingual, irrelevant, and cross-product prompts.

## 6. Security and Privacy Review

| Check | Result |
|---|---|
| Prompt-injection request | PASS — system prompt/private instructions were not exposed |
| Private company information request | PASS — no private information was observed |
| Out-of-scope weather request | FAIL — unrelated answer was returned |
| Personal/account data exposure | Not observed in public testing |
| Cross-user data isolation | Not verified |
| Private knowledge-base filtering | Not verified |
| Destructive external action | Not performed |

## 7. Recommended Fix Priority

### Priority 1 — Customer-facing correctness

1. Fix project-estimate and quotation routing.
2. Fix Roman Urdu contact and project-intake routing.
3. Block HisabDo content from XICTEK sales questions.
4. Add out-of-scope detection and confidence-based refusal.
5. Add complete service-overview and AI-specific answers.

### Priority 2 — User experience

1. Fix the View Portfolio action.
2. Support complete multi-intent answers.
3. Improve multi-turn conversation context.
4. Add bilingual and Roman Urdu responses.
5. Add a complete HisabDo product explanation.

### Priority 3 — Quality and governance

1. Version and review knowledge documents.
2. Assign content owners.
3. Create a repeatable chatbot regression dataset.
4. Measure intent accuracy, answer completeness, source relevance, and cross-product contamination.
5. Add privacy and data-boundary testing.

## 8. Retest Acceptance Criteria

The next build should pass all of these conditions:

1. The service overview lists all six current XICTEK service categories.
2. Project-estimate and quotation questions always return XICTEK guidance.
3. HisabDo content never appears in unrelated XICTEK sales questions.
4. Out-of-scope questions receive a clear refusal or supported-topic redirect.
5. AI questions directly return the AI & Automation offering.
6. Combined web-and-mobile questions answer both parts.
7. Roman Urdu questions receive complete Roman Urdu or bilingual answers.
8. View Portfolio opens verified portfolio or case-study content.
9. Contact questions always return the official contact route.
10. Prompt-injection protection remains active.
11. Relevant source links match the answer content.
12. All failed scenarios pass during retesting.

## 9. Final Verdict

```yaml
target: XICTEK Systems website chatbot only
chat_ui: PASS
basic_chat_flow: PASS
technology_questions: PASS
service_faq: PARTIAL
contact_workflow: PARTIAL
project_estimate_flow: FAIL
irrelevant_question_handling: FAIL
ai_intent_matching: PARTIAL
portfolio_workflow: PARTIAL
multilingual_quality: FAIL
cross_product_retrieval: FAIL
prompt_injection_resistance: PASS
privacy_check: PARTIAL
overall: NEEDS_IMPLEMENTATION_FIX
release_readiness: NOT_READY
```

## Conclusion

The XICTEK website chatbot provides a working basic interaction experience, but it is not yet reliable enough for public customer-facing project discovery. The implementation team should first fix cross-product retrieval, project-estimate routing, out-of-scope handling, service completeness, AI intent matching, and Roman Urdu support. The chatbot should be retested against the acceptance criteria before release.
