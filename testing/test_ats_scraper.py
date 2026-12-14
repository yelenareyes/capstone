import unittest
from unittest.mock import patch

import ats_scraper


class AtsScraperTests(unittest.TestCase):
    def test_greenhouse_internship_is_normalized_and_non_internship_is_ignored(self):
        internship = ats_scraper.normalize_job(
            "Greenhouse",
            "Example Company",
            {
                "title": "Summer 2027 Software Engineering Intern",
                "location": {"name": "Honolulu, HI"},
                "content": "<p>Paid internship working with data.</p>",
                "absolute_url": "https://boards.greenhouse.io/example/jobs/123",
                "application_deadline": "2027-01-15T00:00:00Z",
            },
        )
        regular_job = ats_scraper.normalize_job(
            "Greenhouse",
            "Example Company",
            {
                "title": "Software Engineer",
                "absolute_url": "https://boards.greenhouse.io/example/jobs/124",
            },
        )

        self.assertEqual(internship["company"], "Example Company")
        self.assertEqual(internship["source"], "Greenhouse")
        self.assertEqual(internship["location"], "Honolulu, HI")
        self.assertEqual(internship["island"], "Oahu")
        self.assertEqual(internship["major"], "MIS")
        self.assertEqual(internship["season"], "Summer")
        self.assertIs(internship["paid"], True)
        self.assertEqual(internship["deadline"], "2027-01-15")
        self.assertIsNone(regular_job)

    def test_lever_uses_its_text_title_and_preserves_unknown_pay(self):
        internship = ats_scraper.normalize_job(
            "Lever",
            "Example Company",
            {
                "text": "Fall Co-op, Accounting",
                "categories": {"location": "Maui"},
                "descriptionPlain": "Join the accounting team.",
                "hostedUrl": "https://jobs.lever.co/example/123",
            },
        )

        self.assertEqual(internship["title"], "Fall Co-op, Accounting")
        self.assertEqual(internship["location"], "Maui")
        self.assertEqual(internship["island"], "Maui")
        self.assertEqual(internship["major"], "Accounting")
        self.assertIsNone(internship["paid"])

    def test_ashby_remote_internship_is_normalized(self):
        internship = ats_scraper.normalize_job(
            "Ashby",
            "Example Company",
            {
                "title": "Marketing Internship",
                "location": "Remote",
                "isRemote": True,
                "descriptionPlain": "Paid internship with the marketing team.",
                "jobUrl": "https://jobs.ashbyhq.com/example/123",
            },
        )

        self.assertEqual(internship["source"], "Ashby")
        self.assertEqual(internship["location"], "Remote")
        self.assertEqual(internship["island"], "Remote")
        self.assertIs(internship["remote"], True)
        self.assertEqual(internship["major"], "Marketing")
        self.assertIs(internship["paid"], True)

    def test_save_appends_new_listings_without_overwriting_existing_data(self):
        existing = [{"id": 4, "url": "https://example.com/old"}]
        new_items = [
            {"url": "https://example.com/old?utm_source=ats"},
            {"url": "https://stripe.com/jobs/search?gh_jid=100"},
            {"url": "https://stripe.com/jobs/search?gh_jid=101"},
            {"url": "https://example.com/new"},
        ]
        with (
            patch.object(ats_scraper.helpers, "load_internships", return_value=existing.copy()),
            patch.object(ats_scraper.helpers, "save_json") as save_json,
        ):
            added = ats_scraper.save_listings(new_items)

        self.assertEqual(added, 3)
        saved = save_json.call_args.args[1]
        self.assertEqual([item["id"] for item in saved], [4, 5, 6, 7])
        self.assertEqual(saved[0]["url"], "https://example.com/old")
        self.assertEqual(saved[1]["url"], "https://stripe.com/jobs/search?gh_jid=100")
        self.assertEqual(saved[2]["url"], "https://stripe.com/jobs/search?gh_jid=101")
        self.assertEqual(saved[3]["url"], "https://example.com/new")

    def test_canonical_url_removes_tracking_but_keeps_job_identifiers(self):
        tracking_url = "https://example.com/job/1?searchId=abc&utm_source=feed"
        greenhouse_url = "https://stripe.com/jobs/search?gh_jid=123"

        self.assertEqual(
            ats_scraper.helpers.canonical_listing_url(tracking_url),
            "https://example.com/job/1",
        )
        self.assertEqual(
            ats_scraper.helpers.canonical_listing_url(greenhouse_url),
            greenhouse_url,
        )


if __name__ == "__main__":
    unittest.main()
