# Hawaiʻi Internship Tracker

A Flask web application for discovering internship opportunities in Hawaiʻi and beyond. It combines listings in `internships.json`, supports location and career filters, and lets users save opportunities to liked and application lists.

## Features

- Browse internship listings with source, company, major, season, location, and pay filters
- Choose Hawaiʻi + remote, Hawaiʻi only, remote only, out-of-state, unverified, or all locations
- Hide listings with passed deadlines
- See deadline urgency with red, yellow, green, and closed labels
- Create an account and log in with an email address
- Save internships to a liked list and a cart/application list
- Open each listing's original application page
- Email an internship list through Gmail or a default mail application
- Import listings with Handshake, Greenhouse, Lever, and Ashby tools

## Technology

- Python 3
- Flask
- Jinja templates
- JSON-based storage
- Python standard library
- Beautiful Soup and Playwright for Handshake collection

## Setup

From the project folder:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

On macOS, activate the environment with:

```bash
source .venv/bin/activate
```

For the Handshake browser scraper, install Chromium once:

```bash
playwright install chromium
```

## Configuration

The app loads environment variables from a `.env` file. Set a strong Flask secret key before using it publicly:

```dotenv
SECRET_KEY=replace-this-with-a-long-random-secret
```

The app has a development fallback secret, but it should not be used in production. Login and saved-list data are stored in `users.json`; internship records are stored in `internships.json`.

## Run the Website

```bash
python app.py
```

Or use the Flask CLI:

```bash
python -m flask --app app run --debug --port 5001
```

Open <http://127.0.0.1:5001>. If that port is already in use, choose another port, such as `5002`:

```bash
python -m flask --app app run --debug --port 5002
```

Press `Ctrl+C` to stop the server.

## Using the Site

1. Register or log in with a valid email address and a password of at least six characters.
2. Apply filters and use **Clear filters** to reset the search.
3. Open an original posting to review and apply.
4. Use **Like** to save an opportunity to the liked page.
5. Use **Add to cart** to add it to the application list.
6. Open **Cart** to email the saved list through Gmail or the system mail application.

Deadline labels mean:

- **Red:** closes within 14 days
- **Yellow:** closes within 45 days
- **Green:** closes later
- **Closed:** the deadline has passed
- **No deadline listed:** no verified deadline is available

## Import Internship Listings

### Handshake

Run the browser-assisted scraper:

```bash
python scraper.py
```

A browser will open on Handshake. Sign in and search yourself, then scroll to load the listings. Return to the terminal and press Enter. The scraper saves only postings that are not already in `internships.json`.

### Greenhouse, Lever, and Ashby

The default ATS import retrieves internships from configured Stripe, Coinbase, Palantir, and Notion boards:

```bash
python ats_scraper.py
```

Import specific boards instead:

```bash
python ats_scraper.py \
  --greenhouse "Example Company=example" \
  --lever "Another Company=anothercompany" \
  --ashby "Third Company=thirdcompany"
```

The ATS scraper also removes duplicate listings by canonical posting URL and appends new records to `internships.json`.

## Tests

Run the test suite from the project folder:

```bash
python -m unittest discover -s testing
```

## Project Files

- `app.py` - Flask routes, account handling, filtering, liked items, and cart
- `helpers.py` - JSON loading, deadline labels, sorting, location classification, and filters
- `scraper.py` - browser-assisted Handshake listing collection
- `ats_scraper.py` - public Greenhouse, Lever, and Ashby API collection
- `internships.json` - internship listing data
- `users.json` - registered users and saved cart/liked IDs
- `templates/` - Jinja HTML templates
- `static/style.css` - site styles
- `testing/` - unit and Flask test coverage
- `requirements.txt` - Python dependencies

## Data and Backup Notes

- Keep `internships.json` and `users.json` in the project folder.
- Back up both JSON files before changing or replacing data.
- Scrapers append new records and do not overwrite existing listings.
- Posting data should be verified before relying on it for applications.
