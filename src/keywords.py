# Keywords that mark a tender as relevant to ShoreTalents.
# Edit this list any time; it is read fresh on every run.

KEYWORDS = [
    "staffing",
    "recruitment",
    "recruiting",
    "virtual assistant",
    "outsourc",          # catches outsourcing / outsourced
    "bpo",
    "business process outsourcing",
    "data entry",
    "data analysis",
    "data analytics",
    "data management",
    "human resource",
    "hr services",
    "hr support",
    "customer service",
    "call centre",
    "call center",
    "back office",
    "temporary employment",
    "employment agency",
    "manpower",
    "administrative support",
    "payroll",
    "talent acquisition",
    "it support",
    "helpdesk",
    "help desk",
]


def matches(title: str) -> list[str]:
    """Return the keywords found in a tender title (case-insensitive)."""
    t = title.lower()
    return [k for k in KEYWORDS if k in t]
