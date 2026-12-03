# GOJEP Watch

Checks the GOJEP tender mirror on bidsfactory.com once a day and emails
Devin whenever a new tender matches a ShoreTalents service (staffing,
recruitment, virtual assistants, BPO, data work, HR support, and
related terms — see `src/keywords.py`).

No GOJEP login is used or needed. The source is a public mirror of
GOJEP tenders.

## One-time setup

1. Turn on 2-Step Verification on the shoretalents@gmail.com account,
   if it is not on already (Google Account > Security).
2. Create an App Password: Google Account > Security > 2-Step
   Verification > App passwords. Name it "gojep-watch" and copy the
   16 character password it gives you.
3. In this repo on GitHub: Settings > Secrets and variables > Actions,
   add:
   - `GMAIL_USER` = shoretalents@gmail.com
   - `GMAIL_APP_PASSWORD` = the 16 character password from step 2
   - `ALERT_TO` = the email address alerts should go to (defaults to
     devinmcintoshja@gmail.com if you skip this one)

That's it. The workflow runs every morning at 7am Jamaica time, and
can also be run manually from the Actions tab ("Run workflow").

## Editing what counts as a match

Edit the `KEYWORDS` list in `src/keywords.py` and push. No other code
needs to change.

## If a run finds zero tenders

bidsfactory.com may have changed its page layout. The workflow
uploads the raw page as a `last-page-html` artifact on every run so
the parser in `src/fetch.py` can be fixed against the real markup.
