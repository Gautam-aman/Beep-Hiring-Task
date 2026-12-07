"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json, re

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}

def load(path="data/jobs.json"):
    with open(path) as f:
        return json.load(f)

def normalize_city(city):
    c = city.strip().casefold()
    return CITY_ALIASES.get(c, c.title())

def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = experience.lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return min(map(int, nums)) if nums else None

def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job["experience"])
    return y is not None and y <= 1

def dedupe(jobs):
    """Remove the same post listed twice (same company + title + city)."""
    seen, out = set(), []
    for j in jobs:
        k = (
            j["company"].strip().casefold(),
            j["title"].strip().casefold(),
            normalize_city(j["city"]).casefold(),
        )
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out

def fresher_feed(jobs):
    return [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs) if is_fresher(j)]


def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Return cleaned, unique jobs, newest first, without mutating the input.

    City matching is exact after alias normalization; role matching is a
    case-insensitive title substring. Blank filters match all values.
    Dates in the feed use ISO YYYY-MM-DD format. Duplicate posts keep their
    first occurrence, matching dedupe(); equal dates retain input order.
    """
    city_filter = normalize_city(city) if city and city.strip() else None
    role_filter = role_contains.strip().casefold() if role_contains else ""
    cleaned = (
        fresher_feed(jobs)
        if fresher_only
        else [dict(job, city=normalize_city(job["city"])) for job in dedupe(jobs)]
    )
    matches = [
        job for job in cleaned
        if (city_filter is None or job["city"] == city_filter)
        and role_filter in job["title"].casefold()
    ]
    return sorted(matches, key=lambda job: job["posted_on"], reverse=True)
