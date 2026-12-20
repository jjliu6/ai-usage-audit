import json
import subprocess
import sys
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from audit import private_report, share_cards
from metrics import classified, corrections, quota_days, validate


def fixture(name):
    return json.loads((ROOT / "examples" / name).read_text(encoding="utf-8"))


class OutputCheck(HTMLParser):
    def __init__(self):
        super().__init__()
        self.stack, self.refs, self.ids = [], [], []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag in ("script", "img", "iframe", "form", "link") or "src" in attrs:
            raise AssertionError("Unexpected active or linked content")
        if "href" in attrs:
            self.refs.append(attrs["href"])
        if "id" in attrs:
            self.ids.append(attrs["id"])
        if tag not in ("meta", "br"):
            self.stack.append(tag)

    def handle_endtag(self, tag):
        if self.stack.pop() != tag:
            raise AssertionError(tag)


class AuditTest(unittest.TestCase):
    def setUp(self):
        self.d = fixture("workshop.json")
        self.q = fixture("quota.json")
        self.rows = self.d["tasks"]

    def test_distinct_bases(self):
        validate(self.d)
        self.assertEqual((len(self.rows), len(classified(self.rows))), (13, 12))
        self.assertEqual(corrections([r for r in self.rows if r["mode"] == "L4"]), (2, 3, 2))
        html = private_report(self.d)
        self.assertIn("2/5 – 4/5", html)
        self.assertIn("No domain and window", html)

    def test_overlap_requires_visible_response(self):
        self.rows[1]["domain"] = "publishing"
        self.assertIn("No domain and window", private_report(self.d))
        self.rows[1].update(correction="no", response="User confirmed")
        self.assertIn("Only cells", private_report(validate(self.d)))

    def test_no_observed_followup(self):
        for row in self.rows:
            row["correction"] = "?"
        self.assertEqual(corrections(self.rows), (0, 0, 13))
        self.assertIn("0/5 – 5/5", private_report(self.d))
        self.assertNotIn("0/0", private_report(self.d))

    def test_missing_proof(self):
        for field, idx in [("receipt", 3), ("queue", 4), ("response", 0)]:
            with self.subTest(field=field):
                doc = fixture("workshop.json")
                del doc["tasks"][idx][field]
                with self.assertRaises(ValueError):
                    validate(doc)

    def test_bad_rows(self):
        for update in ({"id":"T02"}, {"stages":["frame","frame"]}, {"mode":"L5"},
                       {"date":"2026-02-30"}, {"correction":True}, {"window":"absent"}):
            with self.subTest(update=update):
                doc = fixture("workshop.json")
                doc["tasks"][0].update(update)
                with self.assertRaises(ValueError):
                    validate(doc)

    def test_findings_must_link(self):
        self.d["findings"][0]["ids"] = ["not-a-task"]
        with self.assertRaises(ValueError):
            validate(self.d)

    def test_small_and_convenience(self):
        self.d["sample"] = "convenience"
        self.assertIn("Case reading", private_report(self.d))
        with self.assertRaises(ValueError):
            share_cards(self.d)
        self.d.update(sample="census", tasks=self.rows[:5], findings=[])
        with self.assertRaises(ValueError):
            share_cards(self.d)
        self.assertIn("Case reading", private_report(validate(self.d)))

    def test_cards_are_independent_of_private_text(self):
        original = share_cards(self.d)
        self.assertEqual(original.count("<section>"), 4)
        self.d.update(coverage="PRIVATE", scope="PRIVATE", timezone="PRIVATE")
        self.rows[0].update(domain="PRIVATE", evidence="PRIVATE", agents=["PRIVATE"])
        self.d["findings"][0]["observation"] = "PRIVATE"
        self.assertEqual(original, share_cards(validate(self.d)))
        self.assertNotIn("T01", original)
        self.assertNotIn("2026", original)

    def test_small_cell_suppression_and_recode(self):
        self.rows[3]["mode"] = "L3"
        self.assertNotIn("4/12", share_cards(self.d))
        self.assertEqual(share_cards(self.d).count("<section>"), 3)

    def test_html_and_anchors(self):
        self.rows[0]["evidence"] = '<script>alert("X")</script>'
        for lang in ("en", "zh"):
            self.d["language"] = lang
            for html in (private_report(self.d, quota_days(self.d,self.q)), share_cards(self.d)):
                parser = OutputCheck()
                parser.feed(html)
                parser.close()
                self.assertFalse(parser.stack)
                self.assertTrue(all(h in ["#" + i for i in parser.ids] for h in parser.refs))
                self.assertNotIn("https://", html)
            self.assertIn("&lt;script&gt;", private_report(self.d))

    def test_quota_is_context_only(self):
        self.assertEqual(quota_days(self.d, self.q), [("2026-01-04","demo","weekly",8,2,5,1)])
        self.q["summary"][0]["daily"][0]["date"] = "2026-01-28"
        self.assertEqual(quota_days(self.d, self.q), [])

    def test_quota_rejections(self):
        for update in ({"time_zone":"Europe/Paris"}, {"schema_version":1}, {"format":"logs"},
                       {"summary":self.q["summary"] * 2}):
            with self.assertRaises(ValueError):
                quota_days(self.d, dict(self.q, **update))
        self.q["summary"][0]["daily"][0]["confirmed_pp"] = float("nan")
        with self.assertRaises(ValueError):
            quota_days(self.d, self.q)

    def test_cli_separates_outputs_and_refuses_overwrite(self):
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder) / "private.html"
            cmd = [sys.executable, str(ROOT/"scripts/audit.py"),
                   str(ROOT/"examples/workshop.json"), str(output)]
            subprocess.run(cmd, check=True)
            before = output.read_bytes()
            for extra in [["--cards"], ["--cards","--quota",str(ROOT/"examples/quota.json")]]:
                self.assertNotEqual(subprocess.run(cmd+extra, capture_output=True).returncode, 0)
                self.assertEqual(output.read_bytes(), before)
