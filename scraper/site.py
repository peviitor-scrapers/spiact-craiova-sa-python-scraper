"""SPIACT CRAIOVA S.A. (CIF 14452049), Craiova: https://spiact.ro/angajari/

The careers page is a WordPress page, read through the REST API
(https://spiact.ro/wp-json/wp/v2/pages?slug=angajari). Every <h1> of the content is one open
position; the first one ("Angajari") is the page heading and is skipped. Positions have no
page of their own, so each gets a stable fragment on the careers page:
https://spiact.ro/angajari/#<slug of the title>. (The previous scraper gave every job the same
URL, so only the last one was kept in the index.)

Location: the Romanian cities named in the position's own text (e.g. the work sites of a
railway project), else the seat, Craiova. The e-mail address for CVs is never read.
robots.txt (checked 2027-01-01): only /wp-admin/ is disallowed.

Contract: see scraper/sources.py. No position at all -> SourceError (nothing is deleted).
"""

from __future__ import annotations

import html
import re

from . import fetch
from .parse import ROMANIAN_CITIES, slugify
from .sources import SourceError

PAGE_API_URL = "https://spiact.ro/wp-json/wp/v2/pages?slug=angajari"
H1_RE = re.compile(r"<h1\b[^>]*>(.*?)</h1>", re.S | re.I)
SKIP = ("angajari", "angajări")
CITIES = sorted(set(ROMANIAN_CITIES), key=len, reverse=True)


def clean(fragment: str) -> str:
    return html.unescape(" ".join(re.sub(r"<[^>]+>", " ", fragment or "").split())).strip()


def cities_in(text: str) -> list[str]:
    """Known cities named in the text, in the order they appear, each once."""
    found = []
    for city in CITIES:
        m = re.search(rf"(?<!\w){re.escape(city)}(?!\w)", text, re.I)
        if m:
            found.append((m.start(), city))
    out: list[str] = []
    for _, city in sorted(found):
        name = "București" if city.lower() in ("bucharest", "bucuresti") else city
        if name not in out and not any(name in o or o in name for o in out):
            out.append(name)
    return out


def find_jobs(content: str, careers_url: str) -> list[dict]:
    heads = list(H1_RE.finditer(content))
    jobs, seen = [], set()
    for i, head in enumerate(heads):
        title = clean(head.group(1))
        if not title or title.lower() in SKIP:
            continue
        url = f"{careers_url}#{slugify(title) or 'job'}"
        if url in seen:
            continue
        seen.add(url)
        end = heads[i + 1].start() if i + 1 < len(heads) else len(content)
        job = {"url": url, "title": title, "workmode": "on-site"}
        cities = cities_in(clean(content[head.end():end]))
        if cities:
            job["location"] = cities
        jobs.append(job)
    return jobs


def fetch_jobs(spec: dict) -> list[dict]:
    resp = fetch.get(PAGE_API_URL, label="site")
    if resp.status_code != 200:
        raise SourceError(f"site: HTTP {resp.status_code} for {PAGE_API_URL}")
    try:
        content = resp.json()[0]["content"]["rendered"]
    except (ValueError, IndexError, KeyError, TypeError) as exc:
        raise SourceError(f"site: the WordPress API answer changed ({exc})") from exc
    jobs = find_jobs(content, spec["url"])
    if not jobs:
        raise SourceError("site: no position (<h1>) on the SPIACT careers page -- the page changed")
    return jobs
