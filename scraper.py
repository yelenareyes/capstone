from playwright.sync_api import sync_playwright

def open_job_searches():
    searches = [
        "https://www.linkedin.com/jobs/search/?keywords=internship&location=Hawaii",
        "https://www.indeed.com/jobs?q=internship&l=Hawaii"
    ]

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()

        for url in searches:
            page.goto(url)
            input("Review this search, then press Enter for the next one...")

        browser.close()


if __name__ == "__main__":
    open_job_searches()