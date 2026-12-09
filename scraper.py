"""
Web Data Extraction Tool (Python, requests, BeautifulSoup, pandas).

Extracts book title, price and rating from https://books.toscrape.com,
a practice site built for scraping.

Adaptive logic: each field has a list of fallback CSS selectors. If the
first one finds nothing (because the page layout changed), the next is
tried automatically and the event is written to the log. Rows that still
fail validation are dropped and logged, not silently kept.

Run:   python scraper.py            (scrapes 3 pages)
       python scraper.py 5          (scrapes 5 pages)
"""
import logging
import re
import sys
import time

import pandas as pd
import requests
from bs4 import BeautifulSoup

BASE = "https://books.toscrape.com/catalogue/page-{}.html"
HEADERS = {"User-Agent": "learning-project-scraper/1.0"}

# Fallback selectors, tried in order. Add new ones when a layout changes.
SELECTORS = {
    "container": ["article.product_pod", "li.product", "div.book"],
    "title": ["h3 a", "h2 a", ".title"],
    "price": ["p.price_color", ".price", "span.cost"],
    "rating": ["p.star-rating", ".rating"],
}

logging.basicConfig(
    filename="scraper.log",
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)
log = logging.getLogger("scraper")


def pick(node, field):
    """Try each selector for a field; log whenever a fallback is used."""
    for i, css in enumerate(SELECTORS[field]):
        found = node.select_one(css)
        if found is not None:
            if i > 0:
                log.warning("Layout change: '%s' found via fallback selector '%s'", field, css)
            return found
    return None


def parse_page(html):
    soup = BeautifulSoup(html, "html.parser")
    containers = []
    for css in SELECTORS["container"]:
        containers = soup.select(css)
        if containers:
            break
    if not containers:
        log.error("No product containers found; page structure may have changed")
        return []

    rows = []
    for item in containers:
        title_el, price_el, rating_el = pick(item, "title"), pick(item, "price"), pick(item, "rating")
        title = (title_el.get("title") or title_el.get_text(strip=True)) if title_el else None
        price = re.sub(r"[^\d.]", "", price_el.get_text()) if price_el else None
        rating = None
        if rating_el:
            words = {"One", "Two", "Three", "Four", "Five"}
            classes = [c for c in rating_el.get("class", []) if c in words]
            rating = classes[0] if classes else rating_el.get_text(strip=True)
        rows.append({"title": title, "price": price, "rating": rating})
    return rows


def validate(df):
    """Data-quality checks: missing values, bad prices, duplicates."""
    before = len(df)
    df = df.copy()
    df["price"] = pd.to_numeric(df["price"], errors="coerce")
    bad = df[df[["title", "price"]].isna().any(axis=1)]
    for _, r in bad.iterrows():
        log.warning("Dropped invalid row: %s", r.to_dict())
    df = df.dropna(subset=["title", "price"])
    dupes = df.duplicated(subset=["title"]).sum()
    if dupes:
        log.warning("Removed %d duplicate titles", dupes)
    df = df.drop_duplicates(subset=["title"])
    log.info("Validation: kept %d of %d rows", len(df), before)
    return df


def scrape(pages=3):
    all_rows = []
    for n in range(1, pages + 1):
        url = BASE.format(n)
        try:
            resp = requests.get(url, headers=HEADERS, timeout=15)
            resp.raise_for_status()
        except requests.RequestException as exc:
            log.error("Failed to fetch %s: %s", url, exc)
            continue
        rows = parse_page(resp.text)
        log.info("Page %d: %d rows", n, len(rows))
        all_rows.extend(rows)
        time.sleep(1)  # be polite to the server
    return validate(pd.DataFrame(all_rows, columns=["title", "price", "rating"]))


if __name__ == "__main__":
    pages = int(sys.argv[1]) if len(sys.argv) > 1 else 3
    data = scrape(pages)
    data.to_csv("books.csv", index=False)
    print(f"Saved {len(data)} rows to books.csv (see scraper.log for issues)")
