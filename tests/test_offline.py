"""Offline tests against recorded fake responses. No network, no credentials: python -m unittest"""
import json
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import branded_queries  # noqa: E402
import filter_lists  # noqa: E402
import gsc_ai_by_dimension  # noqa: E402
import gsc_ai_share  # noqa: E402
import load_to_bigquery  # noqa: E402

FAKE = json.loads((pathlib.Path(__file__).parent / "fixtures" / "fake_responses.json").read_text())


class FakeSession:
    """Answers by request body, the way the real API would (scope + dimensions)."""
    def request(self, method, url, **kw):
        body = kw["json"]
        scope = body.get("scope", "overall")
        dims = body["dimensions"]
        key = ("branded" if "brandedClassification" in dims
               else f"{'ai' if scope == 'generativeAi' else 'overall'}_{dims[0]}")
        data = FAKE[key]

        class Resp:
            ok = True
            status_code = 200
            text = ""
            def json(self_inner): return data
        return Resp()


class Tests(unittest.TestCase):
    def test_monthly_share(self):
        s = FakeSession()
        overall = gsc_ai_share.by_month(s, "u", "2026-10-01", "2026-11-30", "overall")
        ai = gsc_ai_share.by_month(s, "u", "2026-10-01", "2026-11-30", "generativeAi")
        lines = gsc_ai_share.share_table(overall, ai)
        self.assertEqual(overall["2026-11"]["impressions"], 1500)
        self.assertIn("10.0%", lines[2])      # Nov: 150 / 1500 impressions
        self.assertIn("6.7%", lines[2])       # Nov: 1 / 15 clicks
        self.assertIn("0.0%", lines[1])       # Oct has no AI rows, so zero, not a crash

    def test_dimension_split(self):
        s = FakeSession()
        ai = gsc_ai_by_dimension.pull(s, "u", "2026-11-01", "2026-11-30", "generativeAi", "page")
        ov = gsc_ai_by_dimension.pull(s, "u", "2026-11-01", "2026-11-30", "overall", "page")
        out = gsc_ai_by_dimension.ranked_shares(ai, ov)
        self.assertEqual([o[0] for o in out], ["https://example.com/a/", "https://example.com/b/"])
        self.assertAlmostEqual(out[0][3], 0.1)
        self.assertAlmostEqual(out[1][3], 0.25)

    def test_branded_totals(self):
        rows = branded_queries.branded_rows(FakeSession(), "u", "2026-11-01", "2026-11-30")
        t = branded_queries.label_totals(rows)
        self.assertEqual(t["BRANDED"], {"clicks": 3, "impressions": 10})
        self.assertEqual(t["NON_BRANDED"]["clicks"], 7)

    def test_filter_lists_body(self):
        b = filter_lists.build_body("2026-11-01", "2026-11-30", "country", ["deu", "aut", "che"])
        fl = b["dimensionFilterGroups"][0]["filterLists"][0]
        self.assertEqual(fl, {"dimension": "country", "expressions": ["deu", "aut", "che"]})

    def test_loader_rows_shape(self):
        rows = load_to_bigquery.build_rows(FAKE["ai_page"]["rows"], "2026-11")
        self.assertEqual(rows[0], {"month": "2026-11", "page": "https://example.com/a/",
                                   "ai_impressions": 150, "ai_clicks": 1})


if __name__ == "__main__":
    unittest.main()
