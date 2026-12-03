"""
Daily entry point:
1. Fetch current tenders.
2. Filter to the ones whose title matches a ShoreTalents keyword.
3. Compare against data/seen.json (tenders already alerted on).
4. Email only the new matches, then record them as seen.
"""
import json
import pathlib
import sys

from fetch import fetch_tenders
from keywords import matches
from notify import send_alert

DATA_DIR = pathlib.Path(__file__).resolve().parent.parent / "data"
SEEN_FILE = DATA_DIR / "seen.json"


def load_seen() -> set[str]:
    if SEEN_FILE.exists():
        return set(json.loads(SEEN_FILE.read_text()))
    return set()


def save_seen(seen: set[str]) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    SEEN_FILE.write_text(json.dumps(sorted(seen), indent=2))


def main() -> None:
    tenders = fetch_tenders()
    print(f"Fetched {len(tenders)} tender(s) from the source.", file=sys.stderr)

    relevant = []
    for t in tenders:
        kw = matches(t["title"])
        if kw:
            t["matched_keywords"] = kw
            relevant.append(t)

    print(f"{len(relevant)} tender(s) match ShoreTalents keywords.", file=sys.stderr)

    seen = load_seen()
    new_matches = [t for t in relevant if t["id"] not in seen]

    if new_matches:
        print(f"Emailing {len(new_matches)} new match(es).", file=sys.stderr)
        send_alert(new_matches)
    else:
        print("No new matches since last run.", file=sys.stderr)

    # Record everything relevant we've now seen, new or not, so a tender
    # that briefly disappears and reappears does not trigger a repeat email.
    seen.update(t["id"] for t in relevant)
    save_seen(seen)


if __name__ == "__main__":
    main()
