
from playwright.sync_api import sync_playwright, Error as PlaywrightError


def open_job_searches():

    searches = [
        ("LinkedIn", "https://www.linkedin.com/jobs/search/?keywords=internship&location=Hawaii"),
        ("Indeed", "https://www.indeed.com/jobs?q=internship&l=Hawaii")
    ]

    with sync_playwright() as p:

        browser = p.chromium.launch(headless=False)

        for name, url in searches:

            page = browser.new_page()

            print(f"\nOpening {name} internship search...")

            try:
                page.goto(
                    url,
                    wait_until="domcontentloaded",
                    timeout=60000
                )

                print(f"{name} is open!")
                input(f"Review {name}. Press Enter when finished...")

            except PlaywrightError as error:
                print(f"Could not fully open {name}: {error}")
                input("Press Enter to continue...")

            finally:
                page.close()

        browser.close()

        print("\nFinished reviewing internship searches!")


if __name__ == "__main__":
    open_job_searches()
