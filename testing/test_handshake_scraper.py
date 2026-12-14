import unittest
from unittest.mock import patch

import scraper


class HandshakeScraperTests(unittest.TestCase):
    def test_parser_keeps_postings_without_deadlines_and_deduplicates_job_ids(self):
        html = """
        <div>
          <a href="/jobs/123?searchId=first">
            <span>Example Company</span>
            <h3>Summer Marketing Intern</h3>
            <p>Honolulu, Oahu</p>
            <p>Paid. Apply by December 30, 2026</p>
          </a>
        </div>
        <div>
          <a href="/jobs/456"><span>Another Company</span><h3>Fall Co-op</h3></a>
        </div>
        <div>
          <a href="/jobs/456?searchId=duplicate">
            <span>Another Company</span><h3>Fall Co-op</h3>
          </a>
        </div>
        """

        postings = scraper.parse_handshake(html)

        self.assertEqual(len(postings), 2)
        self.assertEqual(postings[0]["title"], "Summer Marketing Intern")
        self.assertEqual(postings[0]["company"], "Example Company")
        self.assertEqual(postings[0]["source"], "Handshake")
        self.assertEqual(postings[0]["island"], "Oahu")
        self.assertEqual(postings[0]["major"], "Marketing")
        self.assertEqual(postings[0]["deadline"], "2026-12-30")
        self.assertEqual(postings[1]["title"], "Fall Co-op")
        self.assertEqual(postings[1]["deadline"], "")

    def test_save_scraped_preserves_existing_listings_and_ignores_tracking_queries(self):
        existing = [{"id": 8, "url": "https://app.joinhandshake.com/jobs/123"}]
        postings = [
            {"url": "https://app.joinhandshake.com/jobs/123?searchId=duplicate"},
            {"url": "https://app.joinhandshake.com/jobs/456"},
        ]
        with (
            patch.object(scraper.helpers, "load_internships", return_value=existing.copy()),
            patch.object(scraper.helpers, "save_json") as save_json,
        ):
            added = scraper.save_scraped(postings)

        self.assertEqual(added, 1)
        saved = save_json.call_args.args[1]
        self.assertEqual([item["id"] for item in saved], [8, 9])
        self.assertEqual(saved[0]["url"], "https://app.joinhandshake.com/jobs/123")


if __name__ == "__main__":
    unittest.main()
