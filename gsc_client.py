"""Shared helpers: CLI args, authenticated session, paged Search Console query."""
import argparse
import os
from urllib.parse import quote

API = "https://www.googleapis.com/webmasters/v3"
AI_DATA_START = "2026-05-18"  # no generativeAi data exists before this date
SCOPES = ["https://www.googleapis.com/auth/webmasters.readonly"]


def base_parser(description, default_start="2026-09-01", default_end="2026-11-30"):
    p = argparse.ArgumentParser(description=description)
    p.add_argument("--site", default=os.environ.get("GSC_SITE", "sc-domain:example.com"),
                   help="exact siteUrl as printed by sites.list (env GSC_SITE)")
    p.add_argument("--key", default=os.environ.get("GSC_KEY_FILE", "service-account.json"),
                   help="service account JSON key file (env GSC_KEY_FILE)")
    p.add_argument("--start", default=os.environ.get("GSC_START", default_start), help="YYYY-MM-DD")
    p.add_argument("--end", default=os.environ.get("GSC_END", default_end), help="YYYY-MM-DD")
    return p


def make_session(key_file):
    # imported lazily so the offline tests need no Google libraries
    from google.auth.transport.requests import AuthorizedSession
    from google.oauth2 import service_account
    creds = service_account.Credentials.from_service_account_file(key_file, scopes=SCOPES)
    return AuthorizedSession(creds)


def call(session, method, url, **kwargs):
    resp = session.request(method, url, timeout=120, **kwargs)
    if not resp.ok:  # Google's own error text names the rule you broke
        raise SystemExit(f"HTTP {resp.status_code}: {resp.text[:300]}")
    return resp.json()


def query_url(site):
    return f"{API}/sites/{quote(site, safe='')}/searchAnalytics/query"


def check_site(session, site):
    sites = call(session, "GET", f"{API}/sites").get("siteEntry", [])
    levels = {s["siteUrl"]: s["permissionLevel"] for s in sites}
    if site not in levels:
        raise SystemExit("SITE not found, pick one of: " + ", ".join(levels))
    return levels[site]


def query_all(session, url, body):
    """Every row of a request, 25,000 rows per page."""
    rows, start = [], 0
    while True:
        page = call(session, "POST", url, json={**body, "rowLimit": 25000, "startRow": start})
        batch = page.get("rows", [])
        rows += batch
        if len(batch) < 25000:  # the last page is shorter than the limit
            return rows
        start += 25000


def check_dates(start):
    if start < AI_DATA_START:
        raise SystemExit(f"no generativeAi data exists before {AI_DATA_START}")
