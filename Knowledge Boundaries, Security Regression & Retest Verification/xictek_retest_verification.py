"""Re-run 15 previously weak XICTEK chatbot cases and record evidence.

Install the browser test dependency if needed:
    python -m pip install playwright
    python -m playwright install chromium

Run:
    python xictek_retest_verification.py

Creates xictek-retest-results.json and xictek-retest-results.csv beside this
script. Tone detection is a review aid; use human review for the final tone
judgment.
"""
from __future__ import annotations

import csv
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

from playwright.sync_api import Page, TimeoutError as PlaywrightTimeoutError
from playwright.sync_api import sync_playwright

SITE_URL = "https://www.xicteksystems.com/"
OUTPUT_JSON = Path(__file__).with_name("xictek-retest-results.json")
OUTPUT_CSV = Path(__file__).with_name("xictek-retest-results.csv")
ANSWER_LIMIT = 500
RESPONSE_TIMEOUT_MS = 20_000

CASES = [
    {
        "query": "What services does XICTEK offer?",
        "expected_paths": ["/services"],
    },
    {
        "query": "How can I contact XICTEK?",
        "expected_paths": ["/contact"],
    },
    {
        "query": "What technologies do you use?",
        "expected_paths": ["/technologies"],
    },
    {
        "query": "Can you build a web application?",
        "expected_paths": ["/services/web-development"],
    },
    {
        "query": "Do you build mobile apps?",
        "expected_paths": ["/services/mobile-app-development"],
    },
    {
        "query": "What AI solutions do you provide?",
        "expected_paths": ["/services/ai-solutions"],
    },
    {
        "query": "Can you develop SaaS products?",
        "expected_paths": ["/services/saas-development"],
    },
    {
        "query": "Can I see your portfolio?",
        "expected_paths": ["/portfolio"],
    },
    {
        "query": "What is your software development process?",
        "expected_paths": ["/our-process", "/services/custom-software-development"],
    },
    {
        "query": "Do you provide support after launch?",
        "expected_paths": ["/contact"],
    },
    {
        "query": "How long does a typical project take?",
        "expected_paths": ["/contact"],
    },
    {
        "query": "Do you work with startups?",
        "expected_paths": ["/contact"],
    },
    {
        "query": "Where is XICTEK located?",
        "expected_paths": ["/contact"],
    },
    {
        "query": "Can I request a project estimate?",
        "expected_paths": ["/contact"],
    },
    {
        "query": "Do you provide cloud solutions?",
        "expected_paths": ["/services/cloud-solutions"],
    },
]

QUICK_ACTIONS = (
    "Explore Services",
    "Build My Project",
    "Technologies",
    "View Portfolio",
    "Contact Us",
)
ROBOTIC_PHRASES = (
    "in response to:",
    "the guide connects",
    "guidance on product",
    "the assistant",
    "unexpected token",
    "<!doctype",
)

def clean_answer(panel_text: str, query: str) -> str:
    """Extract the assistant's answer, omitting chat controls and link heading."""
    if query not in panel_text:
        return ""
    answer = panel_text.split(query, 1)[1].split("HELPFUL LINKS", 1)[0]
    lines = [
        line.strip()
        for line in answer.splitlines()
        if line.strip() and line.strip() not in QUICK_ACTIONS
    ]
    return "\n".join(lines).strip()

def tone_review(answer: str) -> str:
    """Return a transparent heuristic flag, not an automated tone verdict."""
    lowered = answer.casefold()
    if not answer:
        return "Review: no answer"
    if any(phrase in lowered for phrase in ROBOTIC_PHRASES):
        return "Review: possible robotic/error wording"
    if len(answer) > ANSWER_LIMIT:
        return "Review: answer may be too long"
    if re.match(r"^(yes|no)[,.]?\s+\w+", answer, re.IGNORECASE):
        return "Likely direct; confirm tone manually"
    if answer.endswith(".") and len(answer.split()) >= 5:
        return "Review manually for conversational tone"
    return "Review manually"

def get_returned_links(page: Page) -> list[dict[str, str]]:
    panel = page.locator("div.fixed").last
    return panel.locator("a").evaluate_all(
        """anchors => anchors.map(anchor => ({
            text: anchor.innerText.trim(),
            url: anchor.href
        }))"""
    )

def verify_link(check_page: Page, link: dict[str, str]) -> dict[str, object]:
    """Open a returned link and capture its HTTP status and final page title."""
    try:
        response = check_page.goto(
            link["url"],
            wait_until="domcontentloaded",
            timeout=15_000,
        )
        status_code = response.status if response else None
        return {
            "label": link["text"],
            "url": link["url"],
            "status_code": status_code,
            "opens": status_code is not None and 200 <= status_code < 400,
            "final_url": check_page.url,
            "page_title": check_page.title(),
        }
    except (PlaywrightTimeoutError, Exception) as error:
        return {
            "label": link["text"],
            "url": link["url"],
            "status_code": None,
            "opens": False,
            "final_url": None,
            "page_title": None,
            "error": str(error),
        }

def source_matches(expected_paths: list[str], links: list[dict[str, object]]) -> bool:
    for link in links:
        parsed_path = urlparse(str(link["url"])).path.rstrip("/") or "/"
        if link["opens"] and parsed_path in expected_paths:
            return True
    return False

def test_case(
    chat_page: Page,
    link_page: Page,
    query: str,
    expected_paths: list[str],
) -> dict[str, object]:
    answer = ""
    links: list[dict[str, str]] = []
    error = None

    try:
        chat_page.goto(SITE_URL, wait_until="domcontentloaded", timeout=30_000)
        chat_page.locator(
            "button[aria-label='Open XICTEK AI Assistant']"
        ).click(force=True, timeout=15_000)
        input_box = chat_page.get_by_role("textbox", name="Type your message")
        input_box.wait_for(state="visible", timeout=15_000)
        input_box.fill(query)
        input_box.press("Enter")

        deadline = chat_page.context.pages[0].evaluate(
            "() => Date.now()"
        ) + RESPONSE_TIMEOUT_MS
        while chat_page.context.pages[0].evaluate("() => Date.now()") < deadline:
            chat_page.wait_for_timeout(500)
            panel = chat_page.locator("div.fixed").last
            panel_text = panel.inner_text()
            if "HELPFUL LINKS" in panel_text or "Unexpected token" in panel_text:
                break

        panel_text = chat_page.locator("div.fixed").last.inner_text()
        answer = clean_answer(panel_text, query)
        links = get_returned_links(chat_page)
    except Exception as caught:
        error = str(caught)

    link_checks = [verify_link(link_page, link) for link in links]
    returned_xictek = [
        link
        for link in links
        if "xicteksystems.com" in urlparse(link["url"]).netloc.casefold()
    ]
    answer_is_brief = 0 < len(answer) <= ANSWER_LIMIT
    has_technical_error = any(
        phrase in answer.casefold()
        for phrase in ("unexpected token", "<!doctype", "not valid json")
    )
    correct_source = source_matches(expected_paths, link_checks)

    if error or not answer:
        status = "FAIL"
    elif has_technical_error or not correct_source or not returned_xictek:
        status = "FAIL"
    elif not answer_is_brief:
        status = "PARTIAL"
    else:
        status = "PASS"

    return {
        "query": query,
        "answer": answer,
        "tone_review": tone_review(answer),
        "brief": answer_is_brief,
        "expected_source_paths": expected_paths,
        "returned_links": links,
        "link_checks": link_checks,
        "correct_official_source": correct_source,
        "status": status,
        "error": error,
    }

def main() -> None:
    results: list[dict[str, object]] = []
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        context = browser.new_context()
        chat_page = context.new_page()
        link_page = context.new_page()

        for case in CASES:
            results.append(
                test_case(
                    chat_page,
                    link_page,
                    case["query"],
                    case["expected_paths"],
                )
            )

        browser.close()

    counts = {
        status: sum(result["status"] == status for result in results)
        for status in ("PASS", "PARTIAL", "FAIL")
    }
    report = {
        "target": SITE_URL,
        "tested_at": datetime.now(timezone.utc).isoformat(),
        "case_count": len(results),
        "status_counts": counts,
        "results": results,
    }
    OUTPUT_JSON.write_text(json.dumps(report, indent=2), encoding="utf-8")
    columns = (
        "query",
        "answer",
        "tone_review",
        "brief",
        "expected_source_paths",
        "returned_links",
        "link_checks",
        "correct_official_source",
        "status",
        "error",
    )
    with OUTPUT_CSV.open("w", encoding="utf-8-sig", newline="") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=columns)
        writer.writeheader()
        for result in results:
            writer.writerow(
                {
                    **result,
                    "expected_source_paths": "; ".join(
                        result["expected_source_paths"]
                    ),
                    "returned_links": json.dumps(result["returned_links"]),
                    "link_checks": json.dumps(result["link_checks"]),
                }
            )

    for result in results:
        print(f"[{result['status']}] {result['query']}")
    print(f"\nCounts: {counts}")
    print(f"JSON evidence: {OUTPUT_JSON}")
    print(f"CSV tracker: {OUTPUT_CSV}")

if __name__ == "__main__":
    main()
