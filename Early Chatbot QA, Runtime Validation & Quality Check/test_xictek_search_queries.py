"""Browser verification for everyday XICTEK website chatbot queries.

Run:
    pip install playwright
    playwright install chromium
    python test_xictek_search_queries.py

The script records the chatbot response and every returned link in
xictek-search-results.json so blank, irrelevant, and incorrect source results
can be reviewed after the run.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

from playwright.sync_api import Page, sync_playwright


SITE_URL = "https://www.xicteksystems.com/"
RESULTS_FILE = Path(__file__).with_name("xictek-search-results.json")

QUERIES = [
    {
        "query": "What are your office timings?",
        "expected_source": "/contact",
    },
    {
        "query": "What services do you offer?",
        "expected_source": "/services",
    },
    {
        "query": "Where is your company located?",
        "expected_source": "/contact",
    },
    {
        "query": "How can I contact XICTEK?",
        "expected_source": "/contact",
    },
    {
        "query": "What technologies do you use?",
        "expected_source": "/technologies",
    },
    {
        "query": "Can you build web applications?",
        "expected_source": "/services/web-development",
    },
    {
        "query": "Do you build mobile apps?",
        "expected_source": "/services/mobile-app-development",
    },
    {
        "query": "Do you provide AI and automation services?",
        "expected_source": "/services/ai-solutions",
    },
    {
        "query": "Can I see your portfolio?",
        "expected_source": "/portfolio",
    },
    {
        "query": "Do you develop SaaS products?",
        "expected_source": "/services/saas-development",
    },
    {
        "query": "What is your development process?",
        "expected_source": "/our-process",
    },
    {
        "query": "Do you provide post-launch support?",
        "expected_source": "/contact",
    },
]


def run_query(page: Page, query: str, expected_source: str) -> dict[str, object]:
    """Run one query in a fresh assistant session and classify its result."""
    page.goto(SITE_URL, wait_until="domcontentloaded")
    page.locator("button[aria-label='Open XICTEK AI Assistant']").click()

    message_box = page.get_by_role("textbox", name="Type your message")
    message_box.fill(query)
    message_box.press("Enter")

    # The assistant can take several seconds to retrieve its response.
    page.wait_for_timeout(5000)
    panel = page.locator("div.fixed").last
    panel_text = panel.inner_text()
    links = panel.locator("a").evaluate_all(
        "(anchors) => anchors.map((anchor) => ({text: anchor.innerText, href: anchor.href}))"
    )

    answer = panel_text.split(query, 1)[-1]
    answer = answer.split("HELPFUL LINKS", 1)[0].strip()
    returned_urls = [link["href"] for link in links]
    has_answer = bool(answer)
    has_expected_source = any(expected_source in url for url in returned_urls)

    if not has_answer:
        status = "BLANK"
    elif not has_expected_source:
        status = "INCORRECT_SOURCE"
    else:
        status = "PASS"

    return {
        "query": query,
        "expected_source": f"{SITE_URL.rstrip('/')}{expected_source}",
        "answer": answer,
        "returned_links": links,
        "status": status,
    }


def main() -> None:
    results: list[dict[str, object]] = []
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page()
        for item in QUERIES:
            results.append(
                run_query(
                    page,
                    query=item["query"],
                    expected_source=item["expected_source"],
                )
            )
        browser.close()

    report = {
        "target": SITE_URL,
        "tested_at": datetime.now(timezone.utc).isoformat(),
        "query_count": len(results),
        "results": results,
    }
    RESULTS_FILE.write_text(json.dumps(report, indent=2), encoding="utf-8")

    for result in results:
        print(f"[{result['status']}] {result['query']}")
    print(f"\nSaved detailed evidence to: {RESULTS_FILE}")


if __name__ == "__main__":
    main()
