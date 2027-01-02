"""Offline checks for the optional, unsigned research brief."""
import json
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest import mock

import update_news as news
from test_news_archive import mk_candidates, mk_feed_stats, mk_item, utc

MONDAY = "2027-01-03T21:50:00Z"
NOTE = dict(id="c0", headline="擴充設備之前，誰願意先承諾用量？",
            body="若新客戶只想短期試用，業者應觀察實際使用時間和續約的差距。" * 7,
            watch="觀察公開的續約條件，確認客戶是否願意承諾更長的使用期間。")


class BriefTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.path = self.root / "assets/news_archive.json"
        self.path.parent.mkdir()
        self.path.write_text('{"schema_version":1,"days":[]}', encoding="utf-8")

    def publish(self, at=MONDAY, note=NOTE, empty=False, snippet="public facts " * 9,
                category="ai_infra", expect_brief=True):
        candidates = mk_candidates(6)
        candidates[0]["snippet"] = snippet
        item = dict(mk_item(0, category), id="c0", research_ids=["r0"], follows=[])
        response = json.dumps(dict(items=[] if empty else [item], reading=note))
        api = mock.MagicMock()
        stream = api.Anthropic.return_value.messages.stream
        stream.return_value.__enter__.return_value.get_final_message.return_value = SimpleNamespace(
            stop_reason="end_turn", content=[SimpleNamespace(type="text", text=response)], usage=None)
        with mock.patch.dict(sys.modules, anthropic=api):
            self.assertEqual(0, news.run([], repo_root=self.root, now_fn=lambda: utc(at),
                                         collect_fn=lambda: (candidates, mk_feed_stats(6), [])))
        stream.assert_called_once()
        schema = stream.call_args.kwargs["output_config"]["format"]["schema"]
        self.assertEqual(expect_brief, "reading" in schema["required"])
        return news.load_archive(self.path)

    def test_taipei_week_and_single_request(self):
        self.assertEqual([1, 3, 5], [i for i in range(1, 8)
                          if news.brief_day(f"2027-01-{i+3:02}")])
        data = self.publish()
        entry, = data["readings"]
        self.assertEqual(entry["date"], "2027-01-04")
        row = data["days"][0]["categories"][0]["items"][0]
        for field in ("url", "source", "research"):
            self.assertEqual(entry[field], row[field])
        self.assertEqual(entry["fact"], row["summary_zh"])
        self.assertNotIn("reading", row)

    def test_no_overwrite_on_retry_and_retained_past_digest(self):
        data = self.publish()
        for run in [self.publish(expect_brief=False),
                    self.publish("2027-01-04T21:50:00Z", expect_brief=False),
                    self.publish("2027-01-10T21:50:00Z", empty=True),
                    self.publish("2027-01-12T21:50:00Z")]:
            self.assertEqual(run["readings"], data["readings"])
        self.assertNotIn("2027-01-04", [day["date"] for day in run["days"]])

    def test_skip_invalid_brief_keep_digest(self):
        for change in [dict(id="c1"), dict(id=""), dict(body="不足"),
                       dict(headline="Sinclair 認為該如何分配資本？"),
                       dict(body=NOTE["body"] + "https://example.org"),
                       dict(watch=NOTE["watch"] + "建議買進")]:
            data = self.publish(note=dict(NOTE, **change))
            self.assertNotIn("readings", data)
            self.assertEqual("published", data["days"][0]["status"])
        for opt in [dict(snippet="short"), dict(category="macro"), dict(category="bio_ai"),
                    dict(snippet="rumours " * 10), dict(empty=True)]:
            self.assertNotIn("readings", self.publish(**opt))

    def test_reject_malformed_history(self):
        data = self.publish()
        brief, = data["readings"]
        for rows in [[brief, brief], [dict(brief, url="https://bad.example.org")],
                     [dict(brief, url="javascript:void(0)")], [dict(brief, source="unknown")]]:
            with self.assertRaises(news.ArchiveError):
                news.validate_archive(dict(data, readings=rows))


if __name__ == "__main__":
    unittest.main()
