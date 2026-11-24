"""Refresh a short, importable digest from a public internship feed."""

from datetime import UTC, datetime
from html import escape
from http.client import HTTPSConnection
import json
from pathlib import Path
import re
from urllib.parse import urlsplit


FEED_HOST = "raw.githubusercontent.com"
FEED_PATH = "/SimplifyJobs/Summer2027-Internships/dev/.github/scripts/listings.json"
SOURCE = "https://github.com/SimplifyJobs/Summer2027-Internships"
MAX_BYTES = 25 * 1024 * 1024
MAX_JOBS = 30


def fetch():
    conn = HTTPSConnection(FEED_HOST, timeout=25)
    try:
        conn.request("GET", FEED_PATH)
        response = conn.getresponse()
        if response.status != 200:
            raise ValueError(f"Public feed returned HTTP {response.status}.")
        body = response.read(MAX_BYTES + 1)
        if len(body) > MAX_BYTES:
            raise ValueError("Public feed exceeded 25 MiB.")
        return json.loads(body)
    finally:
        conn.close()


def text(value):
    if not isinstance(value, str):
        return ""
    plain = escape(" ".join(value.split())[:140], quote=False)
    return re.sub(r"([\\`*_[\]~])", r"\\\1", plain)


def application_url(value):
    if not isinstance(value, str) or len(value) > 1000 or re.search(r"[\s\x00-\x1f<>\\]", value):
        return None
    try:
        parsed = urlsplit(value)
        host = parsed.hostname or ""
    except ValueError:
        return None
    if parsed.scheme != "https" or parsed.netloc.lower() != host:
        return None
    return value if re.fullmatch(r"(?:[a-z\d][a-z\d-]*\.)+[a-z]{2,63}", host) else None


def shortlist(rows, now):
    if not isinstance(rows, list) or not rows:
        raise ValueError("Public feed did not contain a nonempty listings array.")
    if not any(isinstance(row, dict) and {"active", "is_visible", "date_posted", "url"} <= row.keys() for row in rows):
        raise ValueError("The public feed schema changed.")
    jobs = []
    for row in rows:
        if not isinstance(row, dict) or row.get("active") is not True or row.get("is_visible") is not True:
            continue
        posted, url = row.get("date_posted"), application_url(row.get("url"))
        title, company = text(row.get("title")), text(row.get("company_name"))
        if type(posted) is int and 0 < posted <= now and url and title and company:
            jobs.append((posted, url, company, title))

    selected = {}
    for posted, url, company, title in sorted(jobs, key=lambda item: (-item[0], item[1], item[2], item[3])):
        selected.setdefault(url, (posted, company, title))
        if len(selected) == MAX_JOBS:
            break
    return selected


def render(jobs):
    lines = [
        "# Recent public internship listings",
        "",
        f"Up to {MAX_JOBS} of the newest active, visible listings from [Simplify and Pitt CSC]({SOURCE}).",
        "Posting dates are UTC. Check the employer page for current availability.",
        "",
    ]
    for url, (posted, company, title) in jobs.items():
        date = datetime.fromtimestamp(posted, UTC).date()
        lines.extend((f"- **{company}** · {title} · {date}", f"  <{url}>"))
    if not jobs:
        lines.append("The source has no eligible listings.")
    return "\n".join(lines) + "\n", "".join(f"{url}\n" for url in jobs)


if __name__ == "__main__":
    try:
        jobs = shortlist(fetch(), int(datetime.now(UTC).timestamp()))
        report, urls = render(jobs)
        Path("latest.md").write_text(report, encoding="utf-8", newline="\n")
        Path("careerops-import.txt").write_text(urls, encoding="utf-8", newline="\n")
        print(f"Prepared {len(jobs)} public listing links.")
    except (OSError, ValueError) as error:
        raise SystemExit(f"Refresh failed: {error}") from None
