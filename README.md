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