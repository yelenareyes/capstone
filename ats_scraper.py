import argparse
import json
import re
from html import unescape
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, urlopen

import helpers

INTERNSHIP_TITLE = re.compile(r"\bintern(?:ship)?\b|\bco[\s-]?op\b", re.IGNORECASE)
DEFAULT_BOARDS = [
    ("Greenhouse", "Stripe", "stripe"),
    ("Greenhouse", "Coinbase", "coinbase"),
    ("Lever", "Palantir", "palantir"),
    ("Ashby", "Notion", "Notion"),
]


def fetch_json(url):
    request = Request(
        url,
        headers={
            "Accept": "application/json",
            "User-Agent": "HawaiiInternshipFinder/1.0",
        },
    )
    try:
        with urlopen(request, timeout=30) as response:
            return json.load(response)
    except HTTPError as error:
        raise RuntimeError(f"ATS endpoint returned HTTP {error.code}: {url}") from error
    except URLError as error:
        raise RuntimeError(f"Could not reach ATS endpoint {url}: {error.reason}") from error
    except json.JSONDecodeError as error:
        raise RuntimeError(f"ATS endpoint returned invalid JSON: {url}") from error


def plain_text(value):
    if not isinstance(value, str):
        return ""
    return re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]*>", " ", value))).strip()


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
    if "remote" in text:
        return "Remote"
    return "Unknown"


def guess_major(text):
    text = text.lower()
    rules = {
        "MIS": ("information systems", "data", "software", "technology", "analyst", " it "),
        "Marketing": ("marketing", "social media", "communications"),
        "Finance": ("finance", "financial", "investment"),
        "Accounting": ("accounting", "audit", "tax"),
        "Real Estate": ("real estate", "property"),
        "International Business": ("international", "global", "trade"),
    }
    for major, words in rules.items():
        if any(word in text for word in words):
            return major
    return "Unknown"


def guess_paid(text, compensation):
    if re.search(r"\bunpaid\b", text, re.IGNORECASE):
        return False
    if compensation:
        return True
    if re.search(r"\bpaid internship\b|\bstipend\b|\$\s?\d", text, re.IGNORECASE):
        return True
    return None


def normalized_deadline(value):
    if not isinstance(value, str):
        return ""
    match = re.match(r"\d{4}-\d{2}-\d{2}", value)
    return match.group(0) if match else ""


def _job_fields(provider, job):
    remote = False
    if provider == "Greenhouse":
        location = (job.get("location") or {}).get("name", "")
        description = job.get("content", "")
        compensation = job.get("pay_range") or ""
        url = job.get("absolute_url", "")
    elif provider == "Lever":
        categories = job.get("categories") or {}
        location = categories.get("location") or ", ".join(job.get("allLocations") or [])
        description = job.get("descriptionPlain") or job.get("description", "")
        compensation = job.get("salaryRange") or ""
        url = job.get("hostedUrl", "")
    elif provider == "Ashby":
        location = job.get("location", "")
        description = job.get("descriptionPlain") or job.get("descriptionHtml", "")
        compensation = job.get("compensation") or ""
        url = job.get("jobUrl", "")
        remote = (
            job.get("isRemote") is True
            or str(job.get("workplaceType") or "").casefold() == "remote"
        )
    else:
        raise ValueError(f"Unsupported ATS provider: {provider}")

    if isinstance(location, dict):
        location = location.get("name", "")
    elif isinstance(location, list):
        location = ", ".join(str(part) for part in location if part)

    return (
        plain_text(str(location or "")),
        plain_text(description),
        compensation,
        url,
        remote if provider == "Ashby" else False,
    )


def normalize_job(provider, company, job):
    title_value = job.get("text") if provider == "Lever" else job.get("title")
    title = str(title_value or "").strip()
    if not INTERNSHIP_TITLE.search(title):
        return None

    location, description, compensation, url, remote = _job_fields(provider, job)
    if not url:
        raise ValueError(f"{provider} returned an internship without a posting URL: {title}")

    searchable_text = f"{title} {location} {description}"
    return {
        "title": title,
        "company": company,
        "location": location or "Location not listed",
        "island": guess_island(location),
        "remote": remote or helpers.listing_region({"location": location}) == "remote",
        "major": guess_major(searchable_text),
        "season": guess_season(title),
        "paid": guess_paid(description, compensation),
        "deadline": normalized_deadline(job.get("application_deadline")),
        "source": provider,
        "url": url,
    }


def board_url(provider, board):
    encoded_board = quote(board, safe="")
    if provider == "Greenhouse":
        return f"https://boards-api.greenhouse.io/v1/boards/{encoded_board}/jobs?content=true"
    if provider == "Lever":
        return f"https://api.lever.co/v0/postings/{encoded_board}?mode=json"
    if provider == "Ashby":
        return (
            "https://api.ashbyhq.com/posting-api/job-board/"
            f"{encoded_board}?includeCompensation=true"
        )
    raise ValueError(f"Unsupported ATS provider: {provider}")


def fetch_board(provider, company, board):
    if provider == "Lever":
        jobs = []
        skip = 0
        limit = 100
        while True:
            payload = fetch_json(
                f"{board_url(provider, board)}&skip={skip}&limit={limit}"
            )
            if not isinstance(payload, list):
                raise RuntimeError(f"Lever returned an unexpected job-list response for {company}.")
            jobs.extend(payload)
            if len(payload) < limit:
                break
            skip += len(payload)
    else:
        payload = fetch_json(board_url(provider, board))
        if provider == "Greenhouse":
            jobs = payload.get("jobs") if isinstance(payload, dict) else None
        else:
            jobs = payload.get("jobs") if isinstance(payload, dict) else None

    if not isinstance(jobs, list):
        raise RuntimeError(f"{provider} returned an unexpected job-list response for {company}.")

    return [
        normalized
        for job in jobs
        if isinstance(job, dict)
        if (normalized := normalize_job(provider, company, job)) is not None
    ]


def parse_board_spec(spec):
    company, separator, board = spec.partition("=")
    company = company.strip()
    board = board.strip()
    if not separator or not company or not board:
        raise ValueError("Board values must use COMPANY=BOARD_NAME format.")
    return company, board


def save_listings(new_items):
    existing = helpers.load_internships()
    known_urls = {
        helpers.canonical_listing_url(item["url"])
        for item in existing
        if isinstance(item.get("url"), str) and item["url"]
    }
    next_id = max(
        (int(item.get("id", 0)) for item in existing),
        default=0,
    ) + 1
    added = 0

    for item in new_items:
        url_key = helpers.canonical_listing_url(item["url"])
        if url_key in known_urls:
            continue
        item["id"] = next_id
        next_id += 1
        existing.append(item)
        known_urls.add(url_key)
        added += 1

    if added:
        helpers.save_json(helpers.INTERNSHIPS_FILE, existing)
    print(f"Added {added} new ATS listings.")
    return added


def main(argv=None):
    parser = argparse.ArgumentParser(
        description=(
            "Import public internship postings from Greenhouse, Lever, and Ashby. "
            "With no board options, imports Stripe, Coinbase, Palantir, and Notion."
        ),
        epilog=(
            "To use different boards: python ats_scraper.py "
            "--greenhouse 'Example Company=example' "
            "--lever 'Another Company=anothercompany' "
            "--ashby 'Third Company=thirdcompany'"
        ),
    )
    parser.add_argument(
        "--greenhouse",
        action="append",
        default=[],
        metavar="COMPANY=BOARD_TOKEN",
        help="Greenhouse board to import; may be supplied more than once.",
    )
    parser.add_argument(
        "--lever",
        action="append",
        default=[],
        metavar="COMPANY=SITE",
        help="Lever site to import; may be supplied more than once.",
    )
    parser.add_argument(
        "--ashby",
        action="append",
        default=[],
        metavar="COMPANY=JOB_BOARD_NAME",
        help="Ashby job board to import; may be supplied more than once.",
    )
    args = parser.parse_args(argv)

    requested_boards = [
        ("Greenhouse", spec)
        for spec in args.greenhouse
    ] + [
        ("Lever", spec)
        for spec in args.lever
    ] + [
        ("Ashby", spec)
        for spec in args.ashby
    ]
    if requested_boards:
        configured_boards = []
        for provider, spec in requested_boards:
            try:
                company, board = parse_board_spec(spec)
            except ValueError as error:
                parser.error(f"--{provider.lower()}: {error}")
            configured_boards.append((provider, company, board))
    else:
        configured_boards = DEFAULT_BOARDS

    listings = []
    for provider, company, board in configured_boards:
        listings.extend(fetch_board(provider, company, board))

    save_listings(listings)


if __name__ == "__main__":
    main()
