Hawaiʻi Internship Tracker that collects internships from up to five different platforms that stretch across the different islands, mainland, and international scope.

Run the site:

In a terminal, from the capstone folder:

bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m flask --app app run --debug --port 5001
"""using MacOS, I had to change from 5001 """Ex. 5003+""" port counting up when it says it is in-use""""

Open http://127.0.0.1:5001. Keep the terminal open while you use the site, and press Ctrl+C to stop it. If the port is in use, try 5002.

How to use the site
1. Sign in

Create an account with your email and a password of at least 6 characters, or log in. You need an account to like or save internships.

2. Browse and filter

Choose your filters, then click Apply filters.

Location scope: Hawaiʻi + Remote/Online, or All locations
Source: where the posting came from, such as Handshake or Indeed
Major, Season, Location, Company and Pay: narrow the results
Hide closed: removes internships that are past their deadline

Click Clear filters to start over.

3. Check deadlines
- Color	Meaning
- Red	Closes within 2 weeks
- Yellow	Closes within 6 weeks
- Green	Closes later
- Closed label	Deadline has passed
4. Save internships
View posting opens the original listing, where you apply.
Like saves it to your Liked page. Click Unlike to remove it.
Add to cart saves it to your Cart, the list you plan to apply to. Click Remove from my list to take it out.
5. Email your list
Open Cart in the top menu.
Click Email my internship list for Gmail, or Use default email app.
Check the draft, then press Send.
Team

This is a group project, with the work split evenly among team members.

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

5. The user can then scroll through the different 54 internships scraped from up to five differnet platforms.
6. The user may explore through sorting and filtering features as well to go based on paid, unpaid, location, type of internships, season, and company.
7. The user adds internships to their liked list for those they are curious about and can then add to cart if they believe they want to see it through further and apply through the link directly on the website.




HAWAIʻI INTERNSHIP TRACKER — ADDITIONAL INFO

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
