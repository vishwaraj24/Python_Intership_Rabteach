# Job Listings Web Scraper

A beginner-friendly Python project that collects practice job listings from the [Real Python Fake Jobs](https://realpython.github.io/fake-jobs/) website and exports structured JSON, CSV, and a text summary report.

## Features
- Custom HTTP request headers
- Two-second polite delay before the request
- Up to three retries for temporary network/server failures, with backoff
- HTML parsing with BeautifulSoup
- JSON and CSV export
- Automatic summary statistics report
- Basic error handling and logging

## Setup (Windows / VS Code)

1. Extract the ZIP and open the `JobScraper` folder in VS Code.
2. Open Terminal in VS Code.
3. Create and activate a virtual environment (optional but recommended):

   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

4. Install dependencies:

   ```powershell
   py -m pip install -r requirements.txt
   ```

5. Run the scraper:

   ```powershell
   py scraper.py
   ```

The program creates `jobs.json`, `jobs.csv`, and `report.txt` in the project folder.

## Notes
- This is an educational scraper for a site intended for scraping practice.
- For other websites, check their Terms of Service, robots.txt, and applicable rules before collecting data.
- Do not bypass logins, CAPTCHAs, paywalls, or access controls. Keep request rates low and stop if the site asks you to.
- The sample site or its HTML structure may change; if that happens, update the CSS selectors in `parse_jobs()`.
