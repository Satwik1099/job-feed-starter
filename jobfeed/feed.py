"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json, re
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}
TRACKING_PARAMS = {"gclid", "fbclid", "ref"}


def load(path="data/jobs.json"):
    with open(path) as f:
        return json.load(f)


def normalize_city(city):
    c = " ".join((city or "").split())          # trim + collapse inner spaces
    return CITY_ALIASES.get(c.lower(), c.title())


def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = (experience or "").lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return min(int(n) for n in nums) if nums else None


def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job.get("experience"))
    return y is not None and y <= 1


def _clean_text(s):
    return " ".join((s or "").split()).lower()


def _clean_url(url):
    """Drop utm_* and other tracking params so the same post matches."""
    if not url:
        return ""
    parts = urlsplit(url.strip())
    query = [(k, v) for k, v in parse_qsl(parts.query)
             if not k.lower().startswith("utm_") and k.lower() not in TRACKING_PARAMS]
    return urlunsplit((parts.scheme.lower(), parts.netloc.lower(),
                       parts.path.rstrip("/"), urlencode(query), ""))


def dedupe(jobs):
    """Remove the same post listed twice (same company + title + city, or same link)."""
    seen_keys, seen_urls, out = set(), set(), []
    for j in jobs:
        k = (_clean_text(j.get("company")), _clean_text(j.get("title")),
             normalize_city(j.get("city")).lower())
        u = _clean_url(j.get("url"))
        if k in seen_keys or (u and u in seen_urls):
            continue
        seen_keys.add(k)
        if u:
            seen_urls.add(u)
        out.append(j)
    return out


def fresher_feed(jobs):
    return [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs) if is_fresher(j)]
def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Filter the feed by city and role text, newest first.

    - city: matched after normalising, so 'bangalore', 'Bangalore' and 'Bengaluru' all work
    - role_contains: case-insensitive substring of the job title
    - fresher_only: keep only posts that accept 0-1 years
    """
    want_city = normalize_city(city).lower() if city and city.strip() else None
    want_role = _clean_text(role_contains) if role_contains and role_contains.strip() else None

    results = []
    for j in dedupe(jobs):
        if fresher_only and not is_fresher(j):
            continue
        job = dict(j, city=normalize_city(j.get("city")))
        if want_city and job["city"].lower() != want_city:
            continue
        if want_role and want_role not in _clean_text(job.get("title")):
            continue
        results.append(job)

    return sorted(results, key=lambda j: j.get("posted_on") or "", reverse=True)