"""helpers.py: small functions shared by the Flask app and the scraper."""
import json
import re
from datetime import date, datetime
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

BASE = Path(__file__).parent
INTERNSHIPS_FILE = BASE / "internships.json"
USERS_FILE = BASE / "users.json"


def load_json(path, default):
    """Read a JSON file. If it doesn't exist yet, return the default."""
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return default
    except json.JSONDecodeError:
        print(f"Warning: {path.name} contains invalid JSON. Using the default value.")
        return default



def save_json(path, data):
    """Save JSON and create the folder first if it is missing."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)

    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

        print(f"Successfully saved: {path}")

    except OSError as error:
        print(f"ERROR saving {path.name}: {error}")
        raise


def canonical_listing_url(url):
    """Remove tracking parameters while preserving identifiers such as Greenhouse gh_jid."""
    parsed = urlsplit(url)
    query = [
        (key, value)
        for key, value in parse_qsl(parsed.query, keep_blank_values=True)
        if not key.lower().startswith("utm_")
        and key.lower() not in {"searchid", "fbclid", "gclid", "mc_cid", "mc_eid"}
    ]
    return urlunsplit((
        parsed.scheme,
        parsed.netloc,
        parsed.path.rstrip("/"),
        urlencode(sorted(query)),
        "",
    ))


def load_internships():
    data = load_json(INTERNSHIPS_FILE, [])
    return data if isinstance(data, list) else []


def deadline_status(days_left):
    """The if/else logic behind the color coding."""
    if days_left < 0:
        return "passed"
    elif days_left <= 14:
        return "urgent"
    elif days_left <= 45:
        return "upcoming"
    return "later"


def add_status(item):
    """Add days_left, status, and a readable date to one internship."""
    deadline_text = item.get("deadline") or ""

    if not deadline_text:
        item["days_left"] = None
        item["status"] = "nodate"
        item["deadline_pretty"] = "No deadline listed"
        return item

    try:
        deadline = datetime.strptime(deadline_text, "%Y-%m-%d").date()
    except (TypeError, ValueError):
        # A bad or unfamiliar date should not make the whole page crash.
        item["days_left"] = None
        item["status"] = "nodate"
        item["deadline_pretty"] = "Deadline needs verification"
        return item

    item["days_left"] = (deadline - date.today()).days
    item["status"] = deadline_status(item["days_left"])
    item["deadline_pretty"] = f"{deadline:%b} {deadline.day}, {deadline.year}"
    return item


def sort_key(item):
    """Soonest open deadline first, then closed ones, then ones with no deadline."""
    days_left = item.get("days_left")
    if days_left is None:
        return (2, "")
    if days_left < 0:
        return (1, item.get("deadline") or "")
    return (0, item.get("deadline") or "")


def matches(item, filters):
    """True if the internship passes every filter the user picked."""
    for field in ["source", "major", "season", "company"]:
        selected = filters.get(field, "")
        if selected and str(item.get(field, "")) != selected:
            return False

    selected_location = filters.get("location", filters.get("island", ""))
    location = item.get("location") or item.get("island", "")
    if selected_location and str(location) != selected_location:
        return False

    selected_region = filters.get("region", "")
    if selected_region and selected_region != "all":
        region = listing_region(item)
        if selected_region == "hawaii_remote":
            if region not in {"hawaii", "remote"}:
                return False
        elif region != selected_region:
            return False

    paid_filter = filters.get("paid", "")
    paid_value = item.get("paid")
    if paid_filter == "yes" and paid_value is not True:
        return False
    if paid_filter == "no" and paid_value is not False:
        return False

    if filters.get("hide_passed") and item.get("status") == "passed":
        return False

    return True


def listing_region(item):
    """Classify a listing by its stated work location without guessing from its employer."""
    location = str(item.get("location") or "").strip()
    island = str(item.get("island") or "").strip()
    combined = f"{location} {island}".casefold()

    if item.get("remote") is True or re.search(
        r"\b(remote|online|virtual|work from home|work-from-home)\b",
        combined,
    ):
        return "remote"

    hawaii_islands = {
        "big island",
        "hawaii",
        "kauai",
        "maui",
        "multiple",
        "oahu",
    }
    if island.casefold() in hawaii_islands or re.search(
        r"\b(hawaii|hawai[ʻ']i|honolulu|kapolei|oahu|maui|kauai|hilo|kona|"
        r"pearl city|waipahu|kailua)\b|\bhi\b",
        combined,
    ):
        return "hawaii"

    if not location or location.casefold() in {"unknown", "location not listed"}:
        return "unverified"

    return "out_of_state"


def filter_internships(internships, filters):
    """Add deadline labels, apply the selected filters, and sort the results."""
    results = []

    for original_item in internships:
        # Copy each record so adding display-only fields does not alter the raw JSON data.
        item = dict(original_item)
        item.setdefault("title", "Internship title not listed")
        item.setdefault("company", "Company not listed")
        item.setdefault("source", "Unknown")
        item.setdefault("major", "Unknown")
        item.setdefault("season", "Unknown")
        item.setdefault("island", "Unknown")
        item.setdefault("location", item.get("island", "Unknown"))
        if not item["location"] or str(item["location"]).strip().casefold() == "unknown":
            item["location"] = item["island"]
        if not item["location"] or str(item["location"]).strip().casefold() == "unknown":
            item["location"] = "Location not listed"
        item.setdefault("paid", None)
        item.setdefault("deadline", "")

        add_status(item)
        if matches(item, filters):
            results.append(item)

    results.sort(key=sort_key)
    return results
