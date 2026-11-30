#!/usr/bin/env python3
"""Scraper pentru SPIACT CRAIOVA S.A. (CIF 14452049) - peviitor.ro.

Sursa: https://spiact.ro/angajari/ (WordPress). Titlurile posturilor sunt
heading-urile H1 din continutul paginii; primul H1 este textul introactiv
si se ignora. Pagina nu are URL separat per job, deci folosim ancora paginii.
"""

import argparse
import html
import json
import re
import urllib.request
from datetime import datetime, timezone

CIF = "14452049"
COMPANY = "SPIACT CRAIOVA S.A."
PAGE = "https://spiact.ro/angajari/"
API = "https://spiact.ro/wp-json/wp/v2/pages?slug=angajari"
UPLOAD_URL = "https://api.peviitor.ro/v1/scraper/jobs/upload/"
USER_AGENT = "spiact-craiova-sa-python-scraper"
H1_RE = re.compile(r"<h1\b[^>]*>(.*?)</h1>", re.S | re.I)
SKIP = ("vrem", "echip", "angajari")


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return resp.read().decode("utf-8", "replace")


def clean(fragment):
    return html.unescape(" ".join(re.sub(r"<[^>]+>", " ", fragment).split())).strip()


def page_modified():
    try:
        pages = json.loads(fetch(API))
        return pages[0].get("modified") if pages else None
    except (ValueError, IndexError, OSError):
        return None


def find_jobs(content):
    jobs, seen = [], set()
    for raw in H1_RE.findall(content):
        title = clean(raw)
        if not title or any(word in title.lower() for word in SKIP) or title in seen:
            continue
        seen.add(title)
        jobs.append({"title": title, "url": PAGE})
    return jobs


def build_job(job, scraped_at):
    return {
        "url": job["url"],
        "title": job["title"],
        "company": COMPANY,
        "cif": CIF,
        "location": ["Craiova"],
        "workmode": "on-site",
        "date": scraped_at,
        "status": "scraped",
    }

def upload(jobs):
    body = json.dumps(jobs, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(
        UPLOAD_URL, data=body, method="POST",
        headers={"Content-Type": "application/json", "User-Agent": USER_AGENT},
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        return resp.read().decode("utf-8", "replace")


def emit(jobs):
    print(json.dumps(jobs, indent=2, ensure_ascii=False))
    if args_upload:
        if jobs:
            print("Uploading...")
            print(upload(jobs))
        else:
            print("No jobs found - nothing to upload.")
    else:
        print("DRY RUN - nothing was sent. Run with --upload to send the jobs.")

def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--upload", action="store_true")
    global args_upload
    args_upload = parser.parse_args().upload
    scraped_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    modified = page_modified()
    print(f"Sursa: {PAGE} (modificata: {modified})")
    content = json.loads(fetch(API))[0]["content"]["rendered"]
    jobs = find_jobs(content)
    print(f"Posturi gasite: {len(jobs)}")
    for job in jobs:
        print(f"  - {job['title']} | {job['url']}")
    emit([build_job(j, scraped_at) for j in jobs])


if __name__ == "__main__":
    main()
