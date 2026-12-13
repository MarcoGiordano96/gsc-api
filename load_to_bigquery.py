#!/usr/bin/env python3
"""TEMPLATE, UNTESTED WRITE. Loads one month of generativeAi page rows into a BigQuery table.

The row shape and the LoadJobConfig arguments were checked offline against the installed
google-cloud-bigquery library with the upload mocked. The real load into BigQuery was never run.
It APPENDS, so delete the month first if you rerun it. Read it before you point it at a real dataset.

    pip install google-cloud-bigquery
    python load_to_bigquery.py --table your-project.gsc_api.ai_page_monthly --month 2026-11
"""
import calendar

from gsc_client import base_parser, make_session, query_all, query_url


def build_rows(api_rows, month):
    return [{"month": month, "page": r["keys"][0],
             "ai_impressions": int(r["impressions"]), "ai_clicks": int(r["clicks"])}
            for r in api_rows]


def main():
    p = base_parser(__doc__)
    p.add_argument("--table", required=True, help="project.dataset.table to append to")
    p.add_argument("--month", required=True, help="YYYY-MM")
    args = p.parse_args()
    from google.cloud import bigquery  # imported here so the rest of the repo needs no BigQuery library
    y, m = map(int, args.month.split("-"))
    start, end = f"{args.month}-01", f"{args.month}-{calendar.monthrange(y, m)[1]:02d}"
    session = make_session(args.key)
    body = {"startDate": start, "endDate": end, "type": "web", "scope": "generativeAi", "dimensions": ["page"]}
    rows = build_rows(query_all(session, query_url(args.site), body), args.month)
    job = bigquery.Client().load_table_from_json(
        rows, args.table,
        job_config=bigquery.LoadJobConfig(write_disposition="WRITE_APPEND", autodetect=True))
    job.result()
    print(f"loaded {len(rows)} rows into {args.table}")


if __name__ == "__main__":
    main()
