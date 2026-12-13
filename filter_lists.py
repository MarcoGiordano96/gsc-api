#!/usr/bin/env python3
"""Several countries (or devices) in one request with filterLists.

    python filter_lists.py --countries deu aut che
"""
from gsc_client import base_parser, make_session, query_all, query_url


def build_body(start, end, dimension, values):
    return {"startDate": start, "endDate": end, "type": "web", "dimensions": [dimension],
            "dimensionFilterGroups": [{"filterLists": [{"dimension": dimension, "expressions": values}]}]}


def main():
    p = base_parser(__doc__, "2026-11-01", "2026-11-30")
    p.add_argument("--dimension", choices=["country", "device"], default="country")
    p.add_argument("--values", nargs="+", default=["deu", "aut", "che"],
                   help="ISO-3166 alpha-3 lowercase for country, DESKTOP/MOBILE/TABLET for device")
    args = p.parse_args()
    session = make_session(args.key)
    body = build_body(args.start, args.end, args.dimension, args.values)
    for r in query_all(session, query_url(args.site), body):
        print(r["keys"], r["clicks"], r["impressions"])


if __name__ == "__main__":
    main()
