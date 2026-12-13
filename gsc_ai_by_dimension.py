#!/usr/bin/env python3
"""AI share split by page, device or country for one date range.

    python gsc_ai_by_dimension.py --dimension page --start 2026-11-01 --end 2026-11-30
"""
from gsc_client import base_parser, check_dates, make_session, query_all, query_url


def pull(session, url, start, end, scope, dim):
    body = {"startDate": start, "endDate": end, "type": "web", "scope": scope, "dimensions": [dim]}
    return {r["keys"][0]: r for r in query_all(session, url, body)}


def ranked_shares(ai, overall, top=10):
    """(key, ai impressions, all impressions, share) for the top rows by AI impressions."""
    out = []
    for key, row in sorted(ai.items(), key=lambda kv: -kv[1]["impressions"])[:top]:
        all_impr = overall.get(key, {}).get("impressions")
        if all_impr:  # skip keys with no overall impressions instead of dividing by zero
            out.append((key, int(row["impressions"]), int(all_impr), row["impressions"] / all_impr))
    return out


def main():
    p = base_parser(__doc__, "2026-11-01", "2026-11-30")
    p.add_argument("--dimension", choices=["page", "device", "country"], default="page")
    p.add_argument("--top", type=int, default=10)
    args = p.parse_args()
    check_dates(args.start)
    session = make_session(args.key)
    url = query_url(args.site)
    ai = pull(session, url, args.start, args.end, "generativeAi", args.dimension)
    overall = pull(session, url, args.start, args.end, "overall", args.dimension)
    for key, a, o, share in ranked_shares(ai, overall, args.top):
        print(f"{key}\t{a}\t{o}\t{share:.1%}")


if __name__ == "__main__":
    main()
