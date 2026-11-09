# XICTEK Systems — Contact Us & Locations Content Cleanup

**Prepared for:** Ali Hassan  
**Date:** 26 October 2026  
**Purpose:** Standardize public contact, location, and support information into structured, reusable content blocks.  
**Scope:** Public pages on the official XICTEK Systems website. No company website, forms, or production content were modified.

## Evidence and limits

The official Contact page was retrieved at [Contact Us](https://www.xicteksystems.com/contact). It says users can get in touch about a project, product idea, operational challenge, or consultation. It also publishes FAQ answers about project duration, customer types, the development process, and post-launch support.

The page text available for review did **not** expose contact-form field labels, a street address, office hours, or a telephone number. Do not invent or publish these values as facts. Verify them on the rendered form or with the content owner before completing the corresponding fields.

The Privacy Policy says people can request access to, correction of, or deletion of personal data and withdraw consent for communications; it directs users to contact the company. Use [Privacy Policy](https://www.xicteksystems.com/privacy) for privacy-rights guidance.

The site footer was previously observed to publish `xicteksystems@gmail.com`; reconfirm that address on the current official site before relying on it as an active support channel. No direct phone number or WhatsApp destination is reproduced here because its exact target was not verified in this review.

## Cleaned structured blocks

### 1. General project and business inquiries

```yaml
block_id: xictek_contact_general
organization: XICTEK Systems
purpose: Project, product-idea, operational-challenge, and consultation inquiries
primary_channel:
  label: Contact Us form
  url: https://www.xicteksystems.com/contact
  availability: Official contact page is published
  form_fields: Not confirmed in the retrieved page text; inspect the live form before listing field names
published_prompt: "Tell us about your project, product idea, or operational challenge."
published_guidance: "Whether you have a project in mind, need a consultation, or just want to learn more about what we do — we'd love to hear from you."
email:
  value: xicteksystems@gmail.com
  status: Previously observed in the official site footer; reconfirm before treating as current
phone: Not found in the reviewed page text
office_address: Not found in the reviewed page text
office_hours: Not found in the reviewed page text
source: https://www.xicteksystems.com/contact
```

**Plain-language block:**  
For a project, product idea, operational challenge, or consultation, contact XICTEK through its [Contact Us page](https://www.xicteksystems.com/contact). The page invites visitors to describe what they need. Confirm the current form fields and response expectations before adding them to published support content.

### 2. Contact-form field inventory

| Item | Cleaned value | Verification status |
|---|---|---|
| Form purpose | Project, product idea, operational challenge, or consultation | Confirmed from Contact page text |
| Form URL | `https://www.xicteksystems.com/contact` | Confirmed |
| Field labels | Not listed here | Not exposed in retrieved page text; verify against rendered form |
| Required/optional indicators | Not listed here | Not verified |
| Submission confirmation | Not listed here | Not verified; do not submit a test form without authorization |
| Privacy notice near form | Not verified on the retrieved Contact page text | Check the rendered page; link the Privacy Policy where appropriate |

Do not turn assumed fields (for example, name, email, phone, company, or message) into a confirmed inventory simply because they are common form fields. The Privacy Policy lists categories collected through contact form submissions, but that does not prove the form's current visible field labels or required status.

### 3. Office and location details

```yaml
block_id: xictek_office_location
organization: XICTEK Systems
street_address: Not published in the reviewed official page text
city: Not verified
country: Not verified
map_url: Not verified
visitor_access: Not stated
office_hours: Not published in the reviewed official page text
source_checked:
  - https://www.xicteksystems.com/contact
  - https://www.xicteksystems.com/about
publication_rule: Do not infer an office location from the company's market, domain, blog, or social presence.
```

**Plain-language block:**  
The reviewed official pages do not provide a verifiable office address or public office hours. Please use the [Contact Us page](https://www.xicteksystems.com/contact) for inquiries; confirm any address or visiting arrangements directly with XICTEK before publishing them.

### 4. Project timeline, process, and customer-fit support

```yaml
block_id: xictek_contact_faq_project
organization: XICTEK Systems
project_timeline: "A simple web app may take 4–8 weeks; complex enterprise systems may take 3–6 months. Timelines vary by scope and are detailed during discovery."
customer_fit: "Works with startups, SMEs, and enterprises; approach and pricing are tailored to stage and budget."
development_process: "Agile methodology with regular sprints, demos, and feedback loops."
source: https://www.xicteksystems.com/contact
```

Treat timeline figures as examples, not a promise or service-level commitment. Direct visitors to discuss their scope through the Contact page for a project-specific estimate.

### 5. Post-launch support

```yaml
block_id: xictek_post_launch_support
organization: XICTEK Systems
support_summary: "Ongoing maintenance, support, and enhancement packages are offered after launch."
support_channel: https://www.xicteksystems.com/contact
published_support_hours: Not stated
published_response_time_or_sla: Not stated
published_emergency_support_channel: Not stated
source: https://www.xicteksystems.com/contact
```

**Plain-language block:**  
XICTEK says it offers ongoing maintenance, support, and enhancement packages after launch. The reviewed page does not specify support hours, response times, an SLA, or an emergency contact channel. Ask about these details during the project discussion instead of promising them in FAQs.

### 6. Privacy and personal-data requests

```yaml
block_id: xictek_privacy_requests
organization: XICTEK Systems
request_types:
  - Request access to personal data held by the company
  - Request correction or deletion of personal data
  - Withdraw consent for communications
contact_route: https://www.xicteksystems.com/contact
policy_source: https://www.xicteksystems.com/privacy
response_time: Not stated in the reviewed policy text
```

**Plain-language block:**  
For a request to access, correct, or delete personal data, or to withdraw consent for communications, contact XICTEK using the [Contact Us page](https://www.xicteksystems.com/contact) and review the [Privacy Policy](https://www.xicteksystems.com/privacy). The reviewed policy does not state a response deadline.

## Content-cleaning decisions

1. Use one canonical contact URL: `https://www.xicteksystems.com/contact`.
2. Keep project intake, post-launch support, location, and privacy requests as separate blocks so chatbot retrieval cannot confuse their purposes.
3. Preserve website wording that is helpful and specific, but avoid presenting timeline ranges as guarantees.
4. Do not claim an address, office hours, phone number, field list, required fields, response time, SLA, or emergency channel unless confirmed by the current official source or the content owner.
5. Reconfirm the previously observed `xicteksystems@gmail.com` footer address before including it in active support answers.
6. Keep privacy-policy details linked to the Privacy Policy, not repeated as generic project-contact instructions.
7. Add a last-reviewed date and source URL to every maintained block. Recheck when the Contact or Privacy page changes.

## Verification checklist

- [x] Official Contact page reviewed for inquiry purpose and published support FAQ.
- [x] Official Privacy Policy reviewed for personal-data request routes.
- [x] No unsupported office address or office hours added.
- [x] No inferred telephone number or WhatsApp destination added.
- [ ] Rendered Contact form inspected to capture actual field labels and required status.
- [ ] Footer email reconfirmed on the current live site.
- [ ] Content owner confirms any unpublished address, support hours, response-time commitment, or emergency contact details before publication.

**Current disposition:** Structured content is ready for knowledge-base use with the explicit “not published / verify” boundaries retained. Form-field completeness and current email validity remain unverified.
