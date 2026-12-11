"""Daily email digest of new crypto-relevant regulatory actions.

Run by GitHub Actions every morning (see .github/workflows/daily-digest.yml).
It gathers what's new from the SEC, the Federal Register and EDGAR, and emails
a short summary with a link to every item. No AI is used, so it can't make
anything up: every line comes straight from an official source.
"""

import argparse
import html
import smtplib
import ssl
from datetime import datetime, timedelta, timezone
from email.message import EmailMessage

from regintel.config import secret
from regintel.sources.edgar import search_edgar_filings
from regintel.sources.federal_register import search_federal_register
from regintel.sources.sec_press import load_announcements

CRYPTO_TERMS = ["crypto", "digital asset", "stablecoin", "blockchain", "tokenization"]


def new_press_releases(announcements, since: datetime) -> list[dict]:
    """SEC press releases published since `since` that touch crypto directly or indirectly."""
    return [
        {"title": a["title"], "date": a["date_text"], "kind": a["action_type"],
         "why": f"{a['crypto_relevance']} crypto relevance ({', '.join(a['keywords'][:4]) or 'keywords'})",
         "link": a["link"]}
        for a in announcements
        if a["date"] and a["date"] >= since and a["crypto_relevance"] in ("Direct", "Indirect")
    ]


def new_rules(since_date: str, search=search_federal_register) -> list[dict]:
    """SEC/CFTC proposed or final rules published since `since_date` that mention crypto terms."""
    found, errors = {}, []
    for term in CRYPTO_TERMS:
        result = search(term, rule_type="any", agency="both", published_since=since_date)
        if "error" in result:
            errors.append(result["error"])
        for d in result.get("results", []):
            if d.get("link") and d["link"] not in found:
                kind = "Proposed rule" if d.get("type") == "Proposed Rule" else (d.get("type") or "Rule")
                extra = f" · comments close {d['comments_close_on']}" if d.get("comments_close_on") else ""
                found[d["link"]] = {"title": d.get("title"), "date": d.get("published"),
                                    "kind": kind, "why": f"Mentions “{term}”{extra}", "link": d["link"]}
    if errors and not found:
        return [{"error": errors[0]}]
    return list(found.values())


def new_filings(since_date: str, today: str, search=search_edgar_filings) -> list[dict]:
    """Company 8-K filings (major events) since `since_date` that mention digital assets or stablecoins."""
    data = search('"digital asset" OR stablecoin', forms="8-K", start_date=since_date, end_date=today)
    if "error" in data:
        return [{"error": data["error"]}]
    return [{"title": f"{f['company']}: {f['form']}", "date": f["filed"], "kind": "Company filing",
             "why": "8-K mentions digital assets or stablecoins", "link": f["link"] or f["filing_index"]}
            for f in data.get("results", [])[:10]]


def build_digest(days: int = 1, now: datetime | None = None) -> dict:
    now = now or datetime.now(timezone.utc)
    since = now - timedelta(days=days)
    since_date, today = since.strftime("%Y-%m-%d"), now.strftime("%Y-%m-%d")
    sections = {}
    try:
        announcements, _ = load_announcements()
        sections["SEC press releases"] = new_press_releases(announcements, since)
    except Exception as e:
        sections["SEC press releases"] = [{"error": str(e)}]
    sections["SEC & CFTC rules (Federal Register)"] = new_rules(since_date)
    sections["Company filings (EDGAR)"] = new_filings(since_date, today)
    return {"since": since_date, "today": today, "sections": sections}


def item_count(digest: dict) -> int:
    return sum(1 for items in digest["sections"].values() for i in items if "error" not in i)


def render_text(digest: dict) -> str:
    lines = [f"RegIntel AI daily digest: crypto-relevant actions since {digest['since']}", ""]
    for name, items in digest["sections"].items():
        lines.append(f"== {name} ==")
        if not items:
            lines.append("Nothing new.")
        for i in items:
            if "error" in i:
                lines.append(f"(Couldn't check this source: {i['error']})")
            else:
                lines.append(f"- [{i['kind']}] {i['title']} ({i['date']})\n  {i['why']}\n  {i['link']}")
        lines.append("")
    lines.append("For research and informational purposes only. Not legal advice.")
    return "\n".join(lines)


def render_html(digest: dict) -> str:
    e = html.escape
    parts = [f"<h2>RegIntel AI daily digest</h2><p>Crypto-relevant actions since {e(digest['since'])}</p>"]
    for name, items in digest["sections"].items():
        parts.append(f"<h3>{e(name)}</h3>")
        if not items:
            parts.append("<p><i>Nothing new.</i></p>")
            continue
        parts.append("<ul>")
        for i in items:
            if "error" in i:
                parts.append(f"<li><i>Couldn't check this source: {e(i['error'])}</i></li>")
            else:
                parts.append(f"<li><b>[{e(i['kind'])}]</b> <a href=\"{e(i['link'])}\">{e(i['title'] or '')}</a> "
                             f"({e(str(i['date']))})<br><small>{e(i['why'])}</small></li>")
        parts.append("</ul>")
    parts.append("<p><small>For research and informational purposes only. Not legal advice.</small></p>")
    return "".join(parts)


def send_email(digest: dict) -> None:
    """Send through Gmail. Needs DIGEST_GMAIL_ADDRESS, DIGEST_GMAIL_APP_PASSWORD and DIGEST_TO."""
    sender, password = secret("DIGEST_GMAIL_ADDRESS"), secret("DIGEST_GMAIL_APP_PASSWORD")
    to = secret("DIGEST_TO", sender)
    if not (sender and password):
        raise SystemExit("Missing DIGEST_GMAIL_ADDRESS or DIGEST_GMAIL_APP_PASSWORD.")
    msg = EmailMessage()
    msg["Subject"] = f"RegIntel AI digest: {item_count(digest)} new crypto-relevant actions ({digest['today']})"
    msg["From"], msg["To"] = sender, to
    msg.set_content(render_text(digest))
    msg.add_alternative(render_html(digest), subtype="html")
    with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=ssl.create_default_context()) as server:
        server.login(sender, password)
        server.send_message(msg)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Email a digest of new crypto-relevant regulatory actions.")
    parser.add_argument("--days", type=int, default=1, help="How many days back to look (default 1).")
    parser.add_argument("--dry-run", action="store_true", help="Print the digest instead of emailing it.")
    parser.add_argument("--skip-empty", action="store_true", help="Don't send an email when nothing is new.")
    args = parser.parse_args(argv)

    digest = build_digest(args.days)
    print(render_text(digest))
    if args.dry_run:
        return
    if args.skip_empty and item_count(digest) == 0:
        print("Nothing new; no email sent.")
        return
    send_email(digest)
    print("Digest emailed.")


if __name__ == "__main__":
    main()
