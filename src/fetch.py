"""
Fetches current GOJEP tenders from the public bidsfactory.com mirror
(no GOJEP login needed) and returns a list of tender dicts:
    {"id": str, "title": str, "url": str, "type": str, "sectors": [str]}

The page structure was inspected once by hand. If GOJEP or bidsfactory
change their markup, the parser below may return zero tenders. When
that happens this script writes the raw HTML to data/last_page.html
so it can be inspected and the selectors fixed.
"""
import hashlib
import json
import pathlib
import sys

import requests
from bs4 import BeautifulSoup

SOURCE_URL = "https://bidsfactory.com/en/tenders/source/gojep"
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/120.0 Safari/537.36"
    )
}

DATA_DIR = pathlib.Path(__file__).resolve().parent.parent / "data"


def _tender_id(title: str, url: str) -> str:
    return hashlib.sha1(f"{title}|{url}".encode("utf-8")).hexdigest()[:16]


def fetch_tenders() -> list[dict]:
    resp = requests.get(SOURCE_URL, headers=HEADERS, timeout=30)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "lxml")

    tenders = []
    # Each tender is rendered as a block containing a linked title.
    # We look broadly for anchor tags that sit inside a listing card,
    # rather than depending on one exact class name.
    candidates = soup.select("a[href*='/tenders/']") or soup.select("a")

    seen_urls = set()
    for a in candidates:
        title = a.get_text(strip=True)
        href = a.get("href", "")
        if not title or len(title) < 8:
            continue
        if href in seen_urls:
            continue
        # Skip obvious navigation/filter links, keep tender-looking ones
        if "/tenders/source/" in href and href.rstrip("/").endswith("gojep"):
            continue
        url = href if href.startswith("http") else f"https://bidsfactory.com{href}"
        seen_urls.add(href)

        # Try to find a type label (Supplies / Services / Works) and
        # sector tags near the title, by walking up to the containing card.
        card = a.find_parent(["div", "li", "article"])
        type_label = ""
        sectors: list[str] = []
        if card is not None:
            text_blocks = [t.get_text(strip=True) for t in card.find_all(["span", "small"])]
            for block in text_blocks:
                if block in ("Supplies", "Services", "Works"):
                    type_label = block
                elif block and block != title and len(block) < 60:
                    sectors.append(block)

        tenders.append(
            {
                "id": _tender_id(title, url),
                "title": title,
                "url": url,
                "type": type_label,
                "sectors": sectors,
            }
        )

    if not tenders:
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        (DATA_DIR / "last_page.html").write_text(resp.text, encoding="utf-8")
        print(
            "No tenders parsed from the page. Saved raw HTML to "
            "data/last_page.html for inspection.",
            file=sys.stderr,
        )

    return tenders


if __name__ == "__main__":
    found = fetch_tenders()
    print(json.dumps(found, indent=2))
    print(f"\n{len(found)} tender(s) parsed.", file=sys.stderr)
