"""helpers.py: small functions shared by the Flask app and the scraper."""
import json
from datetime import date, datetime
from pathlib import Path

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
    for field in ["source", "major", "season", "island", "company"]:
        selected = filters.get(field, "")
        if selected and str(item.get(field, "")) != selected:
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
        item.setdefault("paid", None)
        item.setdefault("deadline", "")

        add_status(item)
        if matches(item, filters):
            results.append(item)

    results.sort(key=sort_key)
    return results
