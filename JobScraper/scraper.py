"""Beginner-friendly scraper for the Real Python practice job board.

Use only on websites you are permitted to scrape. This demo makes one request
and includes a polite delay before the request plus retry handling.
"""
from __future__ import annotations

import csv
import json
import logging
import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import requests
from bs4 import BeautifulSoup
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

URL = "https://realpython.github.io/fake-jobs/"
OUTPUT_DIR = Path(__file__).resolve().parent
JSON_FILE = OUTPUT_DIR / "jobs.json"
CSV_FILE = OUTPUT_DIR / "jobs.csv"
REPORT_FILE = OUTPUT_DIR / "report.txt"

HEADERS = {
    "User-Agent": "EducationalJobScraper/1.0 (learning project; respectful requests)",
    "Accept": "text/html,application/xhtml+xml",
}

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")


def make_session() -> requests.Session:
    """Create a session with retries for temporary server/network failures."""
    retry = Retry(
        total=3,
        connect=3,
        read=3,
        status=3,
        backoff_factor=1,
        status_forcelist=(429, 500, 502, 503, 504),
        allowed_methods=frozenset(["GET"]),
        respect_retry_after_header=True,
    )
    session = requests.Session()
    session.headers.update(HEADERS)
    adapter = HTTPAdapter(max_retries=retry)
    session.mount("https://", adapter)
    session.mount("http://", adapter)
    return session


def fetch_html(url: str = URL) -> str:
    """Fetch HTML politely; the HTTP adapter handles up to three retries."""
    logging.info("Waiting 2 seconds before requesting the website...")
    time.sleep(2)
    with make_session() as session:
        response = session.get(url, timeout=20)
        response.raise_for_status()
        return response.text


def parse_jobs(html: str) -> list[dict[str, str]]:
    """Extract job title, company, location, and posting date from HTML."""
    soup = BeautifulSoup(html, "html.parser")
    jobs: list[dict[str, str]] = []

    for card in soup.select("div.card-content"):
        title_tag = card.select_one("h2.title")
        company_tag = card.select_one("h3.company")
        location_tag = card.select_one("p.location")
        date_tag = card.select_one("time")

        title = title_tag.get_text(" ", strip=True) if title_tag else ""
        company = company_tag.get_text(" ", strip=True) if company_tag else ""
        location = location_tag.get_text(" ", strip=True) if location_tag else ""
        posted = date_tag.get("datetime", "") if date_tag else ""

        if title or company or location:
            jobs.append({
                "title": title,
                "company": company,
                "location": location,
                "date_posted": str(posted),
            })
    return jobs


def save_json(jobs: list[dict[str, str]]) -> None:
    with JSON_FILE.open("w", encoding="utf-8") as file:
        json.dump(jobs, file, indent=4, ensure_ascii=False)


def save_csv(jobs: list[dict[str, str]]) -> None:
    fields = ["title", "company", "location", "date_posted"]
    with CSV_FILE.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        writer.writerows(jobs)


def create_report(jobs: list[dict[str, str]]) -> None:
    locations = Counter(job["location"] or "Not specified" for job in jobs)
    companies = {job["company"] for job in jobs if job["company"]}
    lines = [
        "WEB SCRAPING SUMMARY REPORT",
        "=" * 32,
        f"Generated (UTC): {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S')}",
        f"Total jobs scraped: {len(jobs)}",
        f"Unique companies: {len(companies)}",
        "",
        "Top 10 job locations:",
    ]
    if locations:
        lines.extend(f"- {place}: {count}" for place, count in locations.most_common(10))
    else:
        lines.append("- No location data available")
    lines += ["", "Export status:", f"- {JSON_FILE.name}: successful", f"- {CSV_FILE.name}: successful"]
    REPORT_FILE.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    try:
        logging.info("Downloading practice job listings from %s", URL)
        html = fetch_html()
        jobs = parse_jobs(html)
        if not jobs:
            raise RuntimeError("No job listings were found. The website structure may have changed.")
        save_json(jobs)
        save_csv(jobs)
        create_report(jobs)
        logging.info("Successfully scraped %d jobs.", len(jobs))
        logging.info("Created: %s, %s, %s", JSON_FILE.name, CSV_FILE.name, REPORT_FILE.name)
    except requests.RequestException as error:
        logging.error("Network/request error: %s", error)
        raise SystemExit(1)
    except (OSError, RuntimeError) as error:
        logging.error("Project error: %s", error)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
