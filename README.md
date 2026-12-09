"""scraper.py: collect Handshake internships and add them to internships.json.

Run it on its own (not through Flask):   python scraper.py

How it works:
1. A browser window opens. YOU log in with your school account (including Duo),
   search for internships, scroll to load more, then press Enter in the terminal.
   Playwright remembers the login in the "browser_profile" folder (no passwords in code).
2. The script reads the page, finds every posting link, and pulls out the details.
3. Postings with no deadline on the list page get their own page opened to find it.
4. New postings are saved into internships.json.
"""

"""helpers.py: small functions shared by the Flask app and the scraper."""

"""app.py: the Flask backend. Run with:  python app.py"""

How it works:
1. A browser window opens. YOU log in with your school account (including Duo),
   search for internships, scroll to load more, then press Enter in the terminal.
   Playwright remembers the login in the "browser_profile" folder (no passwords in code).
2. The script reads the page, finds every posting link, and pulls out the details.
3. Postings with no deadline on the list page get their own page opened to find it.
4. New postings are saved into internships.json.



[
  {
    "title": "Summer Intern - Financial Reporting & Compliance",
    "company": "Hawaiian Electric Company",
    "island": "Unknown",
    "major": "Finance",
    "season": "Summer",
    "paid": true,
    "deadline": "2026-12-04",
    "source": "Handshake",
    "url": "https://app.joinhandshake.com/jobs/11866945?searchId=dff06e52-514b-44f4-a096-0ae85fa82caa",
    "id": 1
  },
  {
    "title": "Northwestern Mutual - Honolulu",
    "company": "Financial Services",
    "island": "Oahu",
    "major": "Finance",
    "season": "Summer",
    "paid": true,
    "deadline": "2026-12-16",
    "source": "Handshake",
    "url": "https://app.joinhandshake.com/jobs/11984411",
    "id": 2
  },
  {
    "title": "Northwestern Mutual - Honolulu",
    "company": "Financial Services",
    "island": "Oahu",
    "major": "Finance",
    "season": "Summer",
    "paid": true,
    "deadline": "2026-12-19",
    "source": "Handshake",
    "url": "https://app.joinhandshake.com/jobs/12017103",
    "id": 3
  },
  {
    "title": "KMH LLP",
    "company": "Accounting",
    "island": "Oahu",
    "major": "MIS",
    "season": "Summer",
    "paid": true,
    "deadline": "2026-12-04",
    "source": "Handshake",
    "url": "https://app.joinhandshake.com/jobs/10742264",
    "id": 4
  },
  {
    "title": "Watts Water Technologies",
    "company": "Manufacturing",
    "island": "Unknown",
    "major": "MIS",
    "season": "Summer",
    "paid": true,
    "deadline": "2026-12-23",
    "source": "Handshake",
    "url": "https://app.joinhandshake.com/jobs/11491345",
    "id": 5
  },
  {
    "title": "Edward Jones",
    "company": "Investment / Portfolio Management",
    "island": "Unknown",
    "major": "Finance",
    "season": "Unknown",
    "paid": true,
    "deadline": "2027-11-14",
    "source": "Handshake",
    "url": "https://app.joinhandshake.com/jobs/11661800",
    "id": 6
  },
  {
    "title": "Garden Island Federal Credit Union",
    "company": "Financial Services",
    "island": "Unknown",
    "major": "MIS",
    "season": "Unknown",
    "paid": true,
    "deadline": "2026-12-31",
    "source": "Handshake",
    "url": "https://app.joinhandshake.com/jobs/11088818",
    "id": 7
  },
  {
    "title": "Summer Intern - Financial Reporting & Compliance",
    "company": "Hawaiian Electric Company",
    "island": "Unknown",
    "major": "Finance",
    "season": "Summer",
    "paid": true,
    "deadline": "2026-12-04",
    "source": "Handshake",
    "url": "https://app.joinhandshake.com/jobs/11866945?searchId=927a6706-d56b-4503-8d8a-80460af54b3b",
    "id": 8
  },
  {
    "title": "HawaiiUSA Federal Credit Union",
    "company": "Commercial Banking & Credit",
    "island": "Unknown",
    "major": "MIS",
    "season": "Unknown",
    "paid": true,
    "deadline": "2026-12-24",
    "source": "Handshake",
    "url": "https://app.joinhandshake.com/jobs/12049915",
    "id": 9
  },
  {
    "title": "HawaiiUSA Federal Credit Union",
    "company": "Commercial Banking & Credit",
    "island": "Unknown",
    "major": "MIS",
    "season": "Unknown",
    "paid": true,
    "deadline": "2026-12-24",
    "source": "Handshake",
    "url": "https://app.joinhandshake.com/jobs/12049907",
    "id": 10
  },
  {
    "title": "Equitable Advisors",
    "company": "Investment / Portfolio Management",
    "island": "Oahu",
    "major": "Finance",
    "season": "Unknown",
    "paid": true,
    "deadline": "2026-12-30",
    "source": "Handshake",
    "url": "https://app.joinhandshake.com/jobs/10615547",
    "id": 11
  },
  {
    "title": "AI & Business Strategy Intern (Summer 2027)",
    "company": "Uno Wallet",
    "island": "Unknown",
    "major": "Finance",
    "season": "Summer",
    "paid": true,
    "deadline": "2026-12-24",
    "source": "Handshake",
    "url": "https://app.joinhandshake.com/jobs/12051252?searchId=41be2303-0726-4088-bda8-210618c20303",
    "id": 12
  },
  {
    "title": "New York Life Insurance Company",
    "company": "Insurance",
    "island": "Unknown",
    "major": "Management",
    "season": "Summer",
    "paid": true,
    "deadline": "2026-12-31",
    "source": "Handshake",
    "url": "https://app.joinhandshake.com/jobs/11654157",
    "id": 13
  },
  {
    "title": "TikTok Inc.",
    "company": "Internet & Software",
    "island": "Unknown",
    "major": "Management",
    "season": "Summer",
    "paid": true,
    "deadline": "2026-12-02",
    "source": "Handshake",
    "url": "https://app.joinhandshake.com/jobs/11385699",
    "id": 14
  },
  {
    "title": "Addepar",
    "company": "Internet & Software",
    "island": "Unknown",
    "major": "Management",
    "season": "Summer",
    "paid": true,
    "deadline": "2026-12-18",
    "source": "Handshake",
    "url": "https://app.joinhandshake.com/jobs/12001643",
    "id": 15
  },
  {
    "title": "Royal Caribbean Group",
    "company": "Tourism",
    "island": "Unknown",
    "major": "Management",
    "season": "Summer",
    "paid": true,
    "deadline": "2027-04-01",
    "source": "Handshake",
    "url": "https://app.joinhandshake.com/jobs/12063767",
    "id": 16
  },
  {
    "title": "Amazon",
    "company": "Internet & Software",
    "island": "Unknown",
    "major": "Management",
    "season": "Summer",
    "paid": true,
    "deadline": "2026-12-09",
    "source": "Handshake",
    "url": "https://app.joinhandshake.com/jobs/11410069",
    "id": 17
  },
  {
    "title": "New York Life Insurance Company",
    "company": "Insurance",
    "island": "Unknown",
    "major": "Management",
    "season": "Summer",
    "paid": true,
    "deadline": "2026-12-31",
    "source": "Handshake",
    "url": "https://app.joinhandshake.com/jobs/11653910",
    "id": 18
  },
  {
    "title": "2027 Tradewind Group Summer Internship",
    "company": "Tradewind Group, Inc.",
    "island": "Unknown",
    "major": "International Business",
    "season": "Summer",
    "paid": true,
    "deadline": "2027-01-02",
    "source": "Handshake",
    "url": "https://app.joinhandshake.com/jobs/12124503?searchId=",
    "id": 19
  },
  {
    "title": "OSHIRO & CHUN CPAS INC",
    "company": "Accounting",
    "island": "Unknown",
    "major": "Accounting",
    "season": "Unknown",
    "paid": true,
    "deadline": "2027-01-01",
    "source": "Handshake",
    "url": "https://app.joinhandshake.com/jobs/12110750",
    "id": 20
  },
  {
    "title": "BerryDunn",
    "company": "Accounting",
    "island": "Oahu",
    "major": "Accounting",
    "season": "Summer",
    "paid": true,
    "deadline": "2027-01-08",
    "source": "Handshake",
    "url": "https://app.joinhandshake.com/jobs/11394917",
    "id": 21
  },
  {
    "title": "First Insurance Company of Hawaii",
    "company": "Insurance",
    "island": "Oahu",
    "major": "Management",
    "season": "Unknown",
    "paid": true,
    "deadline": "2026-12-30",
    "source": "Handshake",
    "url": "https://app.joinhandshake.com/jobs/11834873",
    "id": 22
  },
  {
    "title": "KBR Mission Technology Solutions (MTS) - Defense & Intel Internship Program",
    "company": "Trinzic",
    "island": "Unknown",
    "major": "Management",
    "season": "Unknown",
    "paid": true,
    "deadline": "",
    "source": "LinkedIn",
    "url": "https://www.linkedin.com/jobs/view/4469233019/",
    "id": 23
  }
]
Perfect! This is File 3: internships.json. I can now see how your actual internship database is structured.

A few issues stand out:

Duplicate listings: Hawaiian Electric appears twice because the same job has different searchId URL parameters.

Location gaps: Several opportunities have "island": "Unknown", even though some may be Hawaii-based.

Missing deadlines: LinkedIn listings can have blank deadlines, and these should remain in your database.

Classification issues: Some company names and industry descriptions appear to have been mixed up in the scraper.

I plan to address these with better URL deduplication, more accurate field extraction, and less restrictive filtering.

3 of 4 files received
One last file needed: helpers.py.

After that, I'll deliver the complete revised files separately:

scraper.py

app.py

helpers.py

I'll also provide any necessary internships.json cleanup instructions and exact commands to run everything in VS Code.

My priority is to expand your internship discovery coverage without breaking your existing website, accounts, saved internships, or dashboard.

For internship discovery, here's one web search API option.



{% extends "base.html" %}
{% from "_card.html" import card with context %}

{% block content %}
<section class="hero">
  <h1>Hawaiʻi internships, sorted by what closes first.</h1>
  <p>Deadlines for Shidler business majors from Handshake, LinkedIn, and Indeed.</p>

  <ul class="legend">
    <li class="urgent">Closes within 2 weeks</li>
    <li class="upcoming">Within 6 weeks</li>
    <li class="later">Later</li>
    <li class="passed">Closed</li>
  </ul>

  <p class="site-links">
    Search on
    {% for link in search_links %}
      <a href="{{ link.url }}" target="_blank" rel="noopener">{{ link.name }}</a>{{ ',' if not loop.last }}
    {% endfor %}
  </p>
</section>

{# Picking any option reloads the page with ?major=...&season=... in the URL #}
<form class="filters" method="get" onchange="this.form.submit()">
  {% for field, label in [("source", "Source"), ("major", "Major"), ("season", "Season"),
                          ("island", "Island"), ("company", "Company")] %}
    <label>{{ label }}
      <select name="{{ field }}">
        <option value="">All</option>
        {% for option in options[field] %}
          <option value="{{ option }}" {{ 'selected' if filters[field] == option else '' }}>{{ option }}</option>
        {% endfor %}
      </select>
    </label>
  {% endfor %}

  <label>Pay
    <select name="paid">
      <option value="">Paid and unpaid</option>
      <option value="yes" {{ 'selected' if filters.paid == 'yes' else '' }}>Paid only</option>
      <option value="no" {{ 'selected' if filters.paid == 'no' else '' }}>Unpaid only</option>
    </select>
  </label>

  <label class="check">
    <input type="checkbox" name="hide_passed" {{ 'checked' if filters.hide_passed else '' }}>
    Hide closed
  </label>

  <a class="reset" href="{{ url_for('home') }}">Clear filters</a>
</form>

<p class="count">{{ internships|length }} internship{{ '' if internships|length == 1 else 's' }}</p>

<section class="list">
  {% for i in internships %}
    {{ card(i) }}
  {% else %}
    <p class="empty">No internships match those filters. Clear a filter to see more.</p>
  {% endfor %}
</section>
{% endblock %}
Received — this is your index.html template (the main internships listing page).

I now have four of the five project files:

app.py

scraper.py

internships.json

index.html (just received)

Please send helpers.py next. Once I have it, I can check how all five files work together and send you the updated official code as separate files, while preserving your current design and beginner-friendly structure.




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


def save_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def load_internships():
    return load_json(INTERNSHIPS_FILE, [])


def deadline_status(days_left):
    """The if/else logic behind the color coding."""
    if days_left < 0:
        return "passed"      # gray
    elif days_left <= 14:
        return "urgent"      # red
    elif days_left <= 45:
        return "upcoming"    # yellow
    else:
        return "later"       # green


def add_status(item):
    """Add days_left, status, and a readable date to one internship."""
    if not item.get("deadline"):
        # some postings (like most LinkedIn ones) have no deadline
        item["days_left"] = None
        item["status"] = "nodate"
        item["deadline_pretty"] = "No deadline listed"
        return item
    deadline = datetime.strptime(item["deadline"], "%Y-%m-%d").date()
    item["days_left"] = (deadline - date.today()).days
    item["status"] = deadline_status(item["days_left"])
    item["deadline_pretty"] = f"{deadline:%b} {deadline.day}, {deadline.year}"
    return item


def sort_key(item):
    """Soonest open deadline first, then closed ones, then ones with no deadline."""
    if item["days_left"] is None:
        return (2, "")
    if item["days_left"] < 0:
        return (1, item["deadline"])
    return (0, item["deadline"])


def matches(item, filters):
    """True if the internship passes every filter the user picked."""
    for field in ["source", "major", "season", "island", "company"]:
        if filters[field] and item[field] != filters[field]:
            return False
    if filters["paid"] == "yes" and not item["paid"]:
        return False
    if filters["paid"] == "no" and item["paid"]:
        return False
    if filters["hide_passed"] and item["status"] == "passed":
        return False
    return True


def filter_internships(internships, filters):
    results = []
    for item in internships:
        add_status(item)
        if matches(item, filters):
            results.append(item)
    results.sort(key=sort_key)
    return results

Worked for 21s


I have all five files now. I’ve also identified a few important fixes to make before you use the project again:

Keep internships without deadlines. Your current Handshake scraper accidentally deletes those from its results, even though helpers.py already supports showing “No deadline listed.”

Prevent duplicate listings. Your current scraper checks exact URLs, so the same Handshake job can be added twice when its URL has different tracking parameters.

Keep closed listings visible by default. The existing filter should control whether they’re hidden, rather than deleting them.

Handle missing fields safely. A listing with an incomplete field shouldn’t crash the app’s filters or sorting.

I’ll preserve the existing deadline colors, filters, saved/liked functionality, and page structure. I’ll also keep LinkedIn and Indeed as search sources rather than build an automated scraper for sites that restrict scraping.

Files created and Python syntax-checked
Here are your updated files individually:

File

Purpose

app.py⁠

Main Flask website, accounts, saved internships, and likes

helpers.py⁠

Deadline logic, sorting, filtering, and JSON functions

scraper.py⁠

Handshake collection and duplicate prevention

index.html⁠

Main internship listing page

requirements.txt⁠

Required Python packages

README.txt⁠

Setup and run instructions

Before replacing your files
Make a backup of your current project folder.

Keep your existing internships.json — I did not overwrite your 23 internship records.

Put index.html inside your existing templates folder.

Keep your other templates (base.html, _card.html, cart.html, liked.html, login.html, and register.html).

One important distinction: I rebuilt app.py around the functionality and routes in your project description. Because I couldn't retrieve the complete original inline file for a line-by-line comparison, check that its template names and form actions match your existing HTML before replacing it.

First test
In your VS Code terminal, run:

pip install -r requirements.txt
python app.py

Then open the local Flask address shown in your terminal.

The next thing I would test is whether the internship cards, save buttons, like buttons, and login/register pages all work together.


app.py
Code

helpers.py
Code

scraper.py
Code

index.html
HTML

requirements.txt
Document

README.txt
Document
Show less







HAWAIʻI INTERNSHIP FINDER — UPDATED FILES

FILES
- app.py: Flask website, filters, account pages, saved list, and liked list.
- helpers.py: JSON reading/writing, deadline labels, sorting, and filters.
- scraper.py: Handshake browser-assisted collection and duplicate checking.
- templates/index.html: main internship listing page.
- requirements.txt: Python packages.

IMPORTANT
1. Keep your existing internships.json in the same folder as app.py and helpers.py.
   Do not replace it with an empty file; it contains your internship records.
2. Keep your existing templates/base.html, templates/_card.html, templates/cart.html,
   templates/liked.html, templates/login.html, and templates/register.html.
3. The new index.html belongs inside the templates folder.
4. The app uses SECRET_KEY from your .env file. Add a long random value:
   SECRET_KEY=replace-this-with-a-long-random-secret
   The built-in development fallback is not suitable for a public deployment.

INSTALL
Open the project folder in VS Code's terminal and run:

    pip install -r requirements.txt

If you plan to use the Handshake helper, install the Playwright browser once:

    playwright install chromium

RUN THE WEBSITE

    python app.py

RUN THE HANDSHAKE HELPER

    python scraper.py handshake

A browser opens. Log in yourself, search for internships, scroll to load the results,
then return to the terminal and press Enter. The script keeps listings even when
it cannot find a deadline.

LINKEDIN AND INDEED
The website keeps search links for LinkedIn and Indeed. This scraper does not
automate those sites. Add verified listings manually to internships.json or use
an authorized source.

BACKUP
Before replacing any files, make a copy of your current project folder and especially
internships.json and users.json.
