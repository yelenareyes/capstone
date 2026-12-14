import unittest
from copy import deepcopy
from datetime import date
from unittest.mock import patch

import app as app_module


SAMPLE_INTERNSHIPS = [
    {
        "title": "Hawaii MIS Internship",
        "company": "Example Company",
        "island": "Oahu",
        "major": "MIS",
        "season": "Summer",
        "paid": True,
        "deadline": "2026-12-01",
        "source": "Handshake",
        "url": "https://example.com/mis",
        "id": 1,
    },
    {
        "title": "Finance Internship",
        "company": "Finance Company",
        "island": "Maui",
        "major": "Finance",
        "season": "Spring",
        "paid": False,
        "deadline": "2027-01-20",
        "source": "Handshake",
        "url": "https://example.com/finance",
        "id": 2,
    },
    {
        "title": "Past MIS Internship",
        "company": "Past Company",
        "island": "Oahu",
        "major": "MIS",
        "season": "Fall",
        "paid": True,
        "deadline": "2026-11-20",
        "source": "Handshake",
        "url": "https://example.com/past",
        "id": 3,
    },
]


class HomepageTests(unittest.TestCase):
    def setUp(self):
        # Give each request fresh data because filtering adds deadline details to records.
        self.data_patch = patch.object(
            app_module.helpers,
            "load_internships",
            side_effect=lambda: deepcopy(SAMPLE_INTERNSHIPS),
        )
        self.date_patch = patch.object(app_module.helpers, "date")
        self.data_patch.start()
        mocked_date = self.date_patch.start()
        # A fixed date makes which cards are urgent or passed predictable.
        mocked_date.today.return_value = date(2026, 11, 25)
        self.client = app_module.app.test_client()

    def tearDown(self):
        self.data_patch.stop()
        self.date_patch.stop()

    def test_homepage_displays_internship_cards(self):
        response = self.client.get("/")
        html = response.get_data(as_text=True)

        self.assertEqual(response.status_code, 200)
        self.assertIn("Find your next internship", html)
        self.assertIn("Hawaii MIS Internship", html)
        self.assertEqual(html.count('class="listing '), 3)

    def test_homepage_omits_search_promo_but_keeps_handshake_source_labels(self):
        response = self.client.get("/")
        html = response.get_data(as_text=True)

        self.assertEqual(response.status_code, 200)
        self.assertNotIn('class="site-links"', html)
        self.assertNotIn('href="https://uh.joinhandshake.com/"', html)
        self.assertIn('class="source handshake">Handshake</span>', html)

    def test_homepage_has_clean_document_start_and_updated_title(self):
        response = self.client.get("/")
        html = response.get_data(as_text=True)

        self.assertEqual(response.status_code, 200)
        self.assertTrue(html.startswith("<!DOCTYPE html>"))
        self.assertNotIn("can we run", html)
        self.assertIn("<h1>Find your next internship</h1>", html)

    def test_homepage_does_not_show_outdated_sample_data_notice(self):
        response = self.client.get("/")
        html = response.get_data(as_text=True)

        self.assertEqual(response.status_code, 200)
        self.assertNotIn("Listings shown are sample data", html)

    def test_filters_submit_only_when_apply_button_is_pressed(self):
        response = self.client.get("/")
        html = response.get_data(as_text=True)

        self.assertEqual(response.status_code, 200)
        self.assertIn('<form class="filters" method="get">', html)
        self.assertNotIn("onchange=\"this.form.submit()\"", html)
        self.assertIn(
            '<button type="submit" class="btn primary">Apply filters</button>',
            html,
        )

    def test_major_filter_only_shows_matching_internships(self):
        response = self.client.get("/?major=MIS")
        html = response.get_data(as_text=True)

        self.assertEqual(response.status_code, 200)
        self.assertIn("Hawaii MIS Internship", html)
        self.assertNotIn("<h3>Finance Internship</h3>", html)
        self.assertEqual(html.count('class="listing '), 2)

    def test_location_filter_matches_existing_island_records(self):
        response = self.client.get("/?location=Oahu")
        html = response.get_data(as_text=True)

        self.assertEqual(response.status_code, 200)
        self.assertIn("Hawaii MIS Internship", html)
        self.assertNotIn("<h3>Finance Internship</h3>", html)

    def test_homepage_displays_full_ats_location(self):
        with patch.object(
            app_module.helpers,
            "load_internships",
            return_value=[
                {
                    **SAMPLE_INTERNSHIPS[0],
                    "location": "San Francisco, California",
                    "island": "Unknown",
                    "source": "Ashby",
                    "title": "Product Design Intern",
                }
            ],
        ):
            response = self.client.get("/?region=all")

        html = response.get_data(as_text=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn("San Francisco, California", html)

    def test_unknown_tags_are_hidden_and_location_is_descriptive(self):
        unknown_item = {
            **SAMPLE_INTERNSHIPS[0],
            "location": "Unknown",
            "island": "Unknown",
            "season": "Unknown",
            "major": "Unknown",
            "paid": None,
            "deadline": "",
        }
        with patch.object(
            app_module.helpers,
            "load_internships",
            return_value=[unknown_item],
        ):
            response = self.client.get("/?region=unverified")

        html = response.get_data(as_text=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn("Location not listed", html)
        self.assertIn("Pay not listed", html)
        self.assertIn("No deadline listed", html)
        self.assertNotIn(">Unknown<", html)
        self.assertNotIn('<option value="Unknown"', html)

    def test_location_scope_defaults_to_hawaii_and_can_show_out_of_state(self):
        out_of_state_item = {
            **SAMPLE_INTERNSHIPS[0],
            "id": 4,
            "title": "New York Software Intern",
            "location": "New York, NY",
            "island": "Unknown",
            "source": "Greenhouse",
        }
        remote_item = {
            **SAMPLE_INTERNSHIPS[0],
            "id": 5,
            "title": "Remote Data Intern",
            "location": "United States",
            "island": "Unknown",
            "remote": True,
            "source": "Ashby",
        }
        unverified_item = {
            **SAMPLE_INTERNSHIPS[0],
            "id": 6,
            "title": "Unverified Location Intern",
            "location": "Location not listed",
            "island": "Unknown",
        }
        with patch.object(
            app_module.helpers,
            "load_internships",
            return_value=[
                SAMPLE_INTERNSHIPS[0],
                remote_item,
                out_of_state_item,
                unverified_item,
            ],
        ):
            hawaii_response = self.client.get("/")
            out_of_state_response = self.client.get("/?region=out_of_state")
            remote_response = self.client.get("/?region=remote")

        hawaii_html = hawaii_response.get_data(as_text=True)
        out_of_state_html = out_of_state_response.get_data(as_text=True)
        remote_html = remote_response.get_data(as_text=True)
        self.assertIn("Hawaii MIS Internship", hawaii_html)
        self.assertIn("Remote Data Intern", hawaii_html)
        self.assertNotIn("New York Software Intern", hawaii_html)
        self.assertNotIn("Unverified Location Intern", hawaii_html)
        self.assertIn("New York Software Intern", out_of_state_html)
        self.assertNotIn("Remote Data Intern", out_of_state_html)
        self.assertIn("Remote Data Intern", remote_html)
        self.assertNotIn("Hawaii MIS Internship", remote_html)

    def test_hide_passed_filter_hides_past_internships(self):
        response = self.client.get("/?hide_passed=on")
        html = response.get_data(as_text=True)

        self.assertEqual(response.status_code, 200)
        self.assertNotIn("Past MIS Internship", html)
        self.assertEqual(html.count('class="listing '), 2)

    def test_paid_filter_shows_unpaid_internships(self):
        response = self.client.get("/?paid=no")
        html = response.get_data(as_text=True)

        self.assertEqual(response.status_code, 200)
        self.assertIn("Finance Internship", html)
        self.assertEqual(html.count('class="listing '), 1)

    def test_stylesheet_is_available(self):
        response = self.client.get("/static/style.css")
        stylesheet = response.get_data(as_text=True)
        response.close()

        self.assertEqual(response.status_code, 200)
        self.assertIn(".listing.urgent", stylesheet)


if __name__ == "__main__":
    unittest.main()
