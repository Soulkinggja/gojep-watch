"""
Sends one email listing newly matched tenders, using Gmail SMTP.

Needs two environment variables, set as GitHub Actions secrets:
    GMAIL_USER          e.g. shoretalents@gmail.com
    GMAIL_APP_PASSWORD  a 16 character Gmail App Password (not your
                         normal Gmail password; see README.md)
"""
import os
import smtplib
from email.mime.text import MIMEText

TO_ADDRESS = os.environ.get("ALERT_TO", "devinmcintoshja@gmail.com")


def send_alert(matches: list[dict]) -> None:
    user = os.environ["GMAIL_USER"]
    password = os.environ["GMAIL_APP_PASSWORD"]

    lines = [
        f"{len(matches)} new GOJEP tender(s) match ShoreTalents services:\n",
    ]
    for m in matches:
        kw = ", ".join(m.get("matched_keywords", []))
        lines.append(f"- {m['title']}")
        if m.get("type"):
            lines.append(f"  Type: {m['type']}")
        if kw:
            lines.append(f"  Matched on: {kw}")
        lines.append(f"  {m['url']}\n")

    body = "\n".join(lines)
    msg = MIMEText(body)
    msg["Subject"] = f"GOJEP watch: {len(matches)} new tender(s) for ShoreTalents"
    msg["From"] = user
    msg["To"] = TO_ADDRESS

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(user, password)
        server.sendmail(user, [TO_ADDRESS], msg.as_string())
