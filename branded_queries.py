#!/usr/bin/env python3
"""Query rows labelled BRANDED / NON_BRANDED by Google's brandedClassification dimension.

Only eligible top-level properties return rows. Do not combine with a query filter.
"""
from gsc_client import base_parser, make_session, query_all, query_url


def branded_rows(session, url, start, end):
    body = {"startDate": start, "endDate": end, "type": "web",
            "dimensions": ["query", "brandedClassification"]}
    return query_all(session, url, body)  # paged: the API default is only 1,000 rows


def label_totals(rows):
    tot = {}
    for r in rows:
        label = r["keys"][1]
        t = tot.setdefault(label, {"clicks": 0, "impressions": 0})
        t["clicks"] += r["clicks"]
        t["impressions"] += r["impressions"]
    return tot


def main():
    args = base_parser(__doc__, "2026-11-01", "2026-11-30").parse_args()
    session = make_session(args.key)
    rows = branded_rows(session, query_url(args.site), args.start, args.end)
    if not rows:
        raise SystemExit("no rows: the property may not be eligible for brandedClassification")
    for r in rows:
        query, label = r["keys"]
        print(label, query, r["clicks"], r["impressions"])
    print("totals:", label_totals(rows))


if __name__ == "__main__":
    main()
