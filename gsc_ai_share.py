#!/usr/bin/env python3
"""Print the generative AI share of web impressions and clicks per month.

    python gsc_ai_share.py --site sc-domain:example.com --key service-account.json \
        --start 2026-09-01 --end 2026-11-30
"""
from collections import defaultdict

from gsc_client import base_parser, call, check_dates, check_site, make_session, query_all, query_url


def by_month(session, url, start, end, scope):
    """Sum clicks and impressions per month for one scope (overall or generativeAi)."""
    body = {"startDate": start, "endDate": end, "type": "web",
            "scope": scope, "dimensions": ["date"]}
    totals = defaultdict(lambda: {"clicks": 0, "impressions": 0})
    for row in query_all(session, url, body):
        month = totals[row["keys"][0][:7]]  # keys[0] is 2026-11-04, so [:7] is 2026-11
        month["clicks"] += row["clicks"]
        month["impressions"] += row["impressions"]
    return totals


def share_table(overall, ai):
    """AI share = AI divided by overall for the same month. Returns printable lines."""
    lines = [f"{'month':<9}{'AI share of impressions':>25}{'AI share of clicks':>22}"]
    for month in sorted(overall):
        a = ai.get(month, {"clicks": 0, "impressions": 0})  # no AI rows means zero
        o = overall[month]
        impr = a["impressions"] / o["impressions"] if o["impressions"] else 0
        clicks = a["clicks"] / o["clicks"] if o["clicks"] else 0
        lines.append(f"{month:<9}{impr:>25.1%}{clicks:>22.1%}")
    return lines


def main():
    args = base_parser(__doc__).parse_args()
    check_dates(args.start)
    session = make_session(args.key)
    print("Found", args.site, "with permission", check_site(session, args.site))
    url = query_url(args.site)
    overall = by_month(session, url, args.start, args.end, "overall")
    ai = by_month(session, url, args.start, args.end, "generativeAi")
    print("\n".join(share_table(overall, ai)))


if __name__ == "__main__":
    main()
