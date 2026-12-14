import re
from datetime import datetime
from pathlib import Path
from urllib.parse import urljoin, urlsplit, urlunsplit

from bs4 import BeautifulSoup

import helpers

HANDSHAKE_URL = "https://app.joinhandshake.com/stu/postings"
PROFILE_DIR = Path(__file__).parent / "browser_profile"
MAX_DETAIL_PAGES = 30

JOB_LINK = re.compile(r"/jobs/(\d+)")
DEADLINE_RE = re.compile(
    r"(?:apply by|deadline)[:\s]+"
    r"([A-Za-z]+ \d{1,2}, \d{4}|\d{1,2}/\d{1,2}/\d{4})",
    re.IGNORECASE,
)


def guess_season(text):
    text = text.lower()
    for season in ("summer", "fall", "spring"):
        if season in text:
            return season.title()
    return "Unknown"


def guess_island(text):
    text = text.lower()
    places = {
        "Oahu": ("oahu", "honolulu", "kapolei"),
        "Maui": ("maui",),
        "Big Island": ("big island", "hilo", "kona"),
        "Kauai": ("kauai",),
    }
    for island, words in places.items():
        if any(word in text for word in words):
            return island
    return "Unknown"


def guess_major(text):
    text = text.lower()
    rules = {
        "MIS": ("information systems", "data", "analyst", "it "),
        "Marketing": ("marketing", "social media"),
        "Finance": ("finance", "financial"),
        "Accounting": ("accounting", "audit", "tax"),
        "Real Estate": ("real estate", "property"),
        "International Business": ("international", "global", "trade"),
    }
    for major, words in rules.items():
        if any(word in text for word in words):
            return major
    return "Unknown"


def guess_paid(text):
    if re.search(r"\bunpaid\b", text, re.IGNORECASE):
        return False
    if re.search(r"\bpaid\b|\bsalary\b|\bstipend\b|\$\s?\d", text, re.IGNORECASE):
        return True
    return None


def to_iso(date_text):
    for date_format in ("%B %d, %Y", "%b %d, %Y", "%m/%d/%Y"):
        try:
            return datetime.strptime(date_text.strip(), date_format).strftime("%Y-%m-%d")
        except ValueError:
            continue
    return ""


def find_deadline(text):
    match = DEADLINE_RE.search(text)
    return to_iso(match.group(1)) if match else ""


def parse_handshake(html):
    soup = BeautifulSoup(html, "html.parser")
    found = []
    seen = set()

    for link in soup.find_all("a", href=JOB_LINK):
        href = link.get("href", "")
        match = JOB_LINK.search(href)
        if not match:
            continue

        job_id = match.group(1)
        title_lines = link.get_text("\n", strip=True).split("\n")
        title_heading = link.find(["h2", "h3"])
        title = (
            title_heading.get_text(" ", strip=True)
            if title_heading
            else title_lines[0] if title_lines else ""
        )
        if job_id in seen or not title:
            continue
        seen.add(job_id)

        card = link
        for _ in range(4):
            if card.parent is None:
                break
            card = card.parent
            if len(card.get_text(" ", strip=True)) > len(title) + 10:
                break

        lines = card.get_text("\n", strip=True).split("\n")
        other_lines = [line for line in lines if line != title]
        text = card.get_text(" ", strip=True)
        found.append({
            "title": title,
            "company": other_lines[0] if other_lines else "See posting",
            "island": guess_island(text),
            "major": guess_major(text),
            "season": guess_season(text),
            "paid": guess_paid(text),
            "deadline": find_deadline(text),
            "source": "Handshake",
            "url": urljoin("https://app.joinhandshake.com", href),
        })

    return found


def scrape_handshake():
    from playwright.sync_api import sync_playwright

    with sync_playwright() as playwright:
        context = playwright.chromium.launch_persistent_context(
            str(PROFILE_DIR),
            headless=False,
        )
        try:
            page = context.new_page()
            page.goto(HANDSHAKE_URL, wait_until="domcontentloaded")
            input(
                "Log in if needed, search for internships, scroll to load more, "
                "then press Enter here..."
            )

            found = parse_handshake(page.content())
            print(f"Found {len(found)} postings on the page.")

            missing_deadlines = [
                item for item in found if not item["deadline"]
            ][:MAX_DETAIL_PAGES]
            for item in missing_deadlines:
                page.goto(item["url"], wait_until="domcontentloaded")
                page.wait_for_timeout(1500)
                item["deadline"] = find_deadline(page.locator("body").inner_text())

            return found
        finally:
            context.close()


def canonical_url(url):
    parsed = urlsplit(url)
    return urlunsplit((parsed.scheme, parsed.netloc, parsed.path.rstrip("/"), "", ""))


def save_scraped(new_items):
    existing = helpers.load_internships()
    known_urls = {
        canonical_url(item["url"])
        for item in existing
        if item.get("url")
    }
    next_id = max(
        (int(item.get("id", 0)) for item in existing),
        default=0,
    ) + 1
    added = 0

    for item in new_items:
        url_key = canonical_url(item["url"])
        if url_key in known_urls:
            continue
        item["id"] = next_id
        next_id += 1
        existing.append(item)
        known_urls.add(url_key)
        added += 1

    if added:
        helpers.save_json(helpers.INTERNSHIPS_FILE, existing)
    print(f"Added {added} new Handshake listings.")
    return added


if __name__ == "__main__":
    save_scraped(scrape_handshake())