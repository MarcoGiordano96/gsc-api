# gsc-ai-api-tutorial

Small Python scripts for the Google Search Console API features released in late 2026:
the `generativeAi` scope (AI Overviews / AI Mode clicks and impressions), AI share by page, device and country,
`brandedClassification`, and `filterLists`. Companion code for the article
[The GSC API In 2026](https://seotistics.com/search-console-api-2026/) <!-- TO BE CONFIRMED: final article URL, update before publishing -->.

Read-only: every script uses the `webmasters.readonly` scope. Nothing writes to Search Console.

## Setup (4 steps)

1. **Enable the API.** In the Google Cloud console create or pick a project, then APIs & Services, Library, search "Google Search Console API" and click Enable.
2. **Create a service account.** IAM & Admin, Service Accounts, Create service account (skip the optional roles), then Keys, Add key, JSON. Save the file as `service-account.json` next to the scripts. It is git-ignored, never commit it.
3. **Add it to your property.** Search Console, Settings, Users and permissions, Add user, paste the service account email and choose *Restricted*.
4. **Install and run.**

```bash
python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
python gsc_ai_share.py --site sc-domain:example.com --key service-account.json --start 2026-09-01 --end 2026-11-30
```

`--site` must be the exact `siteUrl` from `sites.list` (`sc-domain:example.com` for a Domain property, `https://example.com/` for a URL-prefix one). Env vars `GSC_SITE`, `GSC_KEY_FILE`, `GSC_START`, `GSC_END` work too. If the property is not found the script prints the ones your service account can see.

## Scripts

| File | What it does |
|---|---|
| `gsc_ai_share.py` | AI share of web impressions and clicks per month (AI divided by overall) |
| `gsc_ai_by_dimension.py` | Same share split by `--dimension page`, `device` or `country` |
| `branded_queries.py` | Queries labelled `BRANDED` / `NON_BRANDED` by Google, plus totals |
| `filter_lists.py` | Several countries or devices in one request (`--values deu aut che`) |
| `load_to_bigquery.py` | **Template, untested write.** Appends one month of AI page rows to a BigQuery table |
| `join_ai_export.sql` | Joins that table to the Search Console bulk export (`searchdata_url_impression`) |
| `gsc_client.py` | Shared helpers (auth, paging, argument parsing) |

## Expected output shape

```
Found sc-domain:example.com with permission siteRestrictedUser
month      AI share of impressions    AI share of clicks
2026-09                      x.x%                 x.x%
2026-10                      x.x%                 x.x%
2026-11                      x.x%                 x.x%
```

`gsc_ai_by_dimension.py` prints tab-separated `key, AI impressions, all impressions, share`. `branded_queries.py` prints `LABEL query clicks impressions` per row and a totals dict. `filter_lists.py` prints one `['deu'] clicks impressions` line per country.

## Things to know

- Generative AI data starts on 2026-05-18. The scripts refuse an earlier `--start`, because the API answers HTTP 200 with no rows and the share would silently read 0%.
- The `generativeAi` scope has no `query` dimension and no position.
- A share is AI divided by overall for the same period and dimension, never the sum of the two.
- `brandedClassification` returns rows only for eligible top-level properties.
- Page-grouped totals can differ slightly from property totals, keep one aggregation from month to month.

## Tests

```bash
python -m unittest discover -s tests -v
```

The tests run offline against recorded fake API responses (`tests/fixtures/`). They need no credentials and no network.

## What was verified, and what was not

- The four API scripts were run against a live Domain property with a read-only service account and matched the numbers in the article.
- `join_ai_export.sql` was checked as a BigQuery dry run against a real bulk export table and executed on real and synthetic rows.
- `load_to_bigquery.py` was checked offline only: syntax, row shape and `LoadJobConfig` arguments against the installed `google-cloud-bigquery` library, with the upload mocked. **The real write to BigQuery was never run.** Test it on a scratch dataset first.

## License

MIT, see `LICENSE`.
