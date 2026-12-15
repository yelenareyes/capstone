Hawaiʻi Internship Tracker

This is a Flask web application that helps students find internships in Hawaiʻi and beyond. It collects listings from different platforms and allows users to filter opportunities, save liked internships, and create an application list.

Run the site:

In a terminal, from the capstone folder:

bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m flask --app app run --debug --port 5001

Open http://127.0.0.1:5001. Keep the terminal open while you use the site, and press Ctrl+C to stop it. If the port is already in use, try 5002 or another available port.

How to use the site:

1. Create an account with a valid email and a password of at least 6 characters, or log in to an existing account.

2. Browse and filter internships.

Location scope: Hawaiʻi + Remote/Online, Hawaiʻi only, Remote/Online only, Out of state, Location not listed, or All locations  
Source: the platform where the posting came from  
Major: MIS, Marketing, Finance, Accounting, Real Estate, International Business, or another listed major  
Season: Summer, Fall, Spring, or a recorded season  
Location and Company: narrow the results to a specific location or employer  
Pay: paid only, unpaid only, or paid and unpaid listings  
Hide closed: removes listings with passed deadlines

Click Apply filters to update the results or Clear filters to start over.

3. Check deadlines.

- Red: closes within 2 weeks
- Yellow: closes within 6 weeks
- Green: closes later
- Closed: the deadline has passed
- No deadline listed: a deadline has not been verified

Listings are sorted with the earliest upcoming deadlines first.

4. Save internships.

View posting opens the original listing. Like saves the internship to the user's Liked page. Add to cart saves it to the user's Cart, which can be used as an application list.

5. Email the internship list.

Open Cart in the top menu. Choose Email my internship list to open a Gmail draft, or Use default email app to open the system email application. Review the draft and press Send.

How it works:

1. The Flask app reads internship records from internships.json.

2. The app adds deadline status, filters the listings, and displays matching results in the browser.

3. Users create accounts with an email and password. User accounts and saved internship IDs are stored in users.json.

4. The Handshake scraper opens a browser and allows the user to sign in, search, and scroll through listings. The script gathers postings and adds only new listings to internships.json.

5. The ATS scraper imports public internship listings from supported Greenhouse, Lever, and Ashby boards.

6. Each listing is linked directly to its original posting so that users can review and apply themselves.

Team

This is a group project for the Hawaiʻi Internship Tracker.

Project files:

- app.py: Flask website, filters, account pages, liked list, and cart
- helpers.py: JSON reading/writing, deadline labels, sorting, location classification, and filters
- scraper.py: Handshake browser-assisted listing collection
- ats_scraper.py: Greenhouse, Lever, and Ashby listing collection
- internships.json: internship records
- users.json: registered users and saved cart/liked IDs
- templates/: page templates
- static/style.css: website styles
- testing/: unit and Flask tests
- requirements.txt: Python packages

Setup:

Open the project folder in VS Code's terminal and run:

pip install -r requirements.txt

If you plan to use the Handshake scraper, install the Playwright browser once:

playwright install chromium

Run the website:

python app.py

Run the Handshake scraper:

python scraper.py

A browser opens and the user logs in themselves, searches for internships, and scrolls to load the results. Return to the terminal and press Enter to save the listings.

Import from Greenhouse, Lever, or Ashby:

python ats_scraper.py

The default ATS command imports listings from configured public boards. To use specific boards:

python ats_scraper.py --greenhouse "Example Company=example" --lever "Another Company=anothercompany" --ashby "Third Company=thirdcompany"

Configuration:

The app loads environment variables from a .env file. Add a long, random Flask secret key:

SECRET_KEY=replace-this-with-a-long-random-secret

The built-in development secret is not suitable for a public deployment.

Testing:

python -m unittest discover -s testing

Important:

- Keep internships.json and users.json in the same folder as app.py and helpers.py.
- Back up both JSON files before replacing or changing data.
- Scrapers append new listings instead of replacing existing listings.
- Posting details should be verified before applying.
