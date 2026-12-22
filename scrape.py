import csv
import time
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

BASE = "https://quotes.toscrape.com"

def scrape_all():
    session = requests.Session()
    url = BASE
    rows = []
    while url:
        response = session.get(url, timeout=10)
        response.raise_for_status()          # stop on errors such as 404
        soup = BeautifulSoup(response.text, "html.parser")
        for quote in soup.select("div.quote"):
            rows.append({
                "text": quote.select_one("span.text").get_text(),
                "author": quote.select_one("small.author").get_text(),
                "tags": ", ".join(t.get_text() for t in quote.select("a.tag")),
            })
        next_link = soup.select_one("li.next a")
        url = urljoin(BASE, next_link["href"]) if next_link else None
        time.sleep(1)                        # be polite to the site
    return rows

def save_csv(rows, path="quotes.csv"):
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=["text", "author", "tags"])
        writer.writeheader()
        writer.writerows(rows)

if __name__ == "__main__":
    rows = scrape_all()
    save_csv(rows)
    print(f"Saved {len(rows)} quotes to quotes.csv")