"""Fetch internship and entry-level analyst jobs from a free public jobs API.

Improved features:
- Searches multiple targeted analyst internship terms
- Attempts pagination when supported by the API
- Removes HTML tags from job descriptions
- Saves: title, company, location, description, url, tags, search_term
- Prints jobs fetched per search term and total jobs saved

Notes:
- Uses the Remotive public jobs API because it is free and requires no API key.
"""

import csv
import html
import os
import re
from typing import Any, Dict, List

import requests

API_URL = "https://remotive.com/api/remote-jobs"
OUTPUT_PATH = os.path.join("data", "raw", "internships.csv")
# 1) The search terms requested by the user
SEARCH_TERMS = [
    "data analyst intern",
    "business analyst intern",
    "product analyst intern",
    "business intelligence intern",
    "operations analyst intern",
    "analytics intern",
    "data science intern",
]
CSV_FIELDS = ["title", "company", "location", "description", "url", "tags", "search_term"]

# Titles must contain one of these phrases to be kept.
TITLE_FILTER_TERMS = [
    "data analyst",
    "business analyst",
    "product analyst",
    "business intelligence",
    "operations analyst",
    "analytics intern",
    "data science intern",
    "data analyst intern",
    "business analyst intern",
    "product analyst intern",
]

# Regex to remove HTML tags
TAG_RE = re.compile(r"<[^>]+>")


def fetch_jobs(search_term: str, page: int = 1, timeout: int = 15) -> List[Dict[str, Any]]:
    """Fetch a single page of jobs for `search_term` from Remotive.

    Many public APIs use a `page` parameter to return paginated results. The Remotive
    API does not officially document page parameters for all endpoints, but including
    a `page` parameter is harmless and lets us attempt pagination when supported.
    """
    params = {"search": search_term, "page": page}
    resp = requests.get(API_URL, params=params, timeout=timeout)
    resp.raise_for_status()
    data = resp.json()
    # The API returns a top-level 'jobs' array containing job records
    return data.get("jobs", [])


def clean_description(raw_html: str) -> str:
    """Remove HTML tags and unescape HTML entities from the description."""
    if not raw_html:
        return ""
    # Unescape HTML entities first (e.g. &amp; -> &)
    text = html.unescape(raw_html)
    # Remove HTML tags
    text = TAG_RE.sub("", text)
    # Collapse whitespace
    text = re.sub(r"\s+", " ", text).strip()
    return text


def normalize_job(job: Dict[str, Any], search_term: str) -> Dict[str, Any]:
    """Convert a raw Remotive job object into our CSV-ready schema.

    Also attach the `search_term` that discovered this job.
    """
    return {
        "title": (job.get("title") or "").strip(),
        "company": (job.get("company_name") or "").strip(),
        "location": (job.get("candidate_required_location") or "").strip(),
        "description": clean_description(job.get("description") or ""),
        "url": (job.get("url") or "").strip(),
        # tags come as a list from Remotive; join with | to keep CSV simple
        "tags": "|".join(job.get("tags") or []),
        "search_term": search_term,
    }


def save_to_csv(jobs: List[Dict[str, Any]], path: str) -> None:
    """Write job dictionaries to a CSV file, creating directories as needed."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_FIELDS)
        writer.writeheader()
        for j in jobs:
            # Ensure only the CSV_FIELDS are written in the specified order
            row = {k: j.get(k, "") for k in CSV_FIELDS}
            writer.writerow(row)


def title_matches(title: str) -> bool:
    """Return True if the job title contains one of the required analyst terms."""
    if not title:
        return False
    lowercase_title = title.lower()
    return any(term in lowercase_title for term in TITLE_FILTER_TERMS)


def main() -> None:
    """Main pipeline:

    - For each search term: page through results (if available)
    - Filter by title only using the required title terms
    - Deduplicate using job `id`
    - Keep track of which search term(s) found each job
    - Save final deduplicated set to CSV
    - Print counts for fetched and filtered jobs
    """
    unique_jobs: Dict[int, Dict[str, Any]] = {}
    per_term_counts: Dict[str, int] = {term: 0 for term in SEARCH_TERMS}
    total_fetched = 0

    for term in SEARCH_TERMS:
        fetched_for_term = 0
        page = 1
        while True:
            try:
                raw_jobs = fetch_jobs(term, page=page)
            except requests.RequestException as exc:
                print(f"Request failed for term '{term}' page {page}: {exc}")
                break

            if not raw_jobs:
                break

            fetched_for_term += len(raw_jobs)
            total_fetched += len(raw_jobs)

            for raw in raw_jobs:
                job_id = raw.get("id")
                if job_id is None:
                    continue

                title = (raw.get("title") or "").strip()
                if not title_matches(title):
                    continue

                if job_id not in unique_jobs:
                    unique_jobs[job_id] = normalize_job(raw, term)
                else:
                    existing = unique_jobs[job_id]
                    existing_terms = set(existing.get("search_term", "").split("|"))
                    if term not in existing_terms:
                        existing_terms.add(term)
                        existing["search_term"] = "|".join(sorted(existing_terms))

            page += 1
            if page > 10:
                print(f"Stopping pagination for term '{term}' after 10 pages (safety cap)")
                break

        per_term_counts[term] = fetched_for_term
        print(f"Jobs fetched for '{term}': {fetched_for_term}")

    results = list(unique_jobs.values())
    save_to_csv(results, OUTPUT_PATH)
    print(f"Total jobs fetched: {total_fetched}")
    print(f"Jobs remaining after filtering: {len(results)}")
    print(f"Saved job data to {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
