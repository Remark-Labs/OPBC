import gzip
import tempfile
import unittest
from pathlib import Path

from scripts.validate import CARD, check_record


class RecordTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        source = dict(url="https://library.example/perks", date_read="2026-01-31")
        quote = "Borrow a drill for seven days."
        (self.folder / "things.txt.gz").write_bytes(gzip.compress(quote.encode()))
        self.perk = dict(type="library_of_things", name="Drill", details="Tool loan",
                         limits="Seven days", restrictions="unknown", quote=quote, **source)
        self.record = dict(status="done", card=dict.fromkeys(CARD, "unknown"),
                           perks=[self.perk], pages_read=[dict(snapshot="things.txt.gz", **source)])

    def test_valid(self):
        check_record(self.record, self.folder)
        self.record.update(status="nothing_found", perks=[])
        check_record(self.record, self.folder)
        self.record.update(status="no_website", pages_read=[])
        check_record(self.record, self.folder)

    def test_retired_service_name_but_not_historical_mention(self):
        quote = "Libby replaced Boundless for digital books."
        (self.folder / "things.txt.gz").write_bytes(gzip.compress(quote.encode()))
        self.perk.update(name="Libby", type="ebooks_and_audiobooks", quote=quote)
        check_record(self.record, self.folder)
        for name in ["Boundless", "AXIS 360", "Axis360"]:
            with self.subTest(name=name), self.assertRaisesRegex(ValueError, "retired digital service"):
                self.perk["name"] = name
                check_record(self.record, self.folder)
        self.perk.update(type="streaming_video_and_music", name=" boundless ")
        with self.assertRaisesRegex(ValueError, "retired digital service"):
            check_record(self.record, self.folder)

    def test_card_quotes_match_when_archived(self):
        claim = dict(details="Free for residents", quote="Town residents pay no fee.",
                     url=self.perk["url"], date_read=self.perk["date_read"])
        self.record["card"]["residents"] = claim
        with self.assertRaisesRegex(ValueError, "residents card quote missing"):
            check_record(self.record, self.folder)
        (self.folder / "things.txt.gz").write_bytes(
            gzip.compress(b"Town residents\npay no fee. Borrow a drill for seven days."))
        check_record(self.record, self.folder)
        # A card-only citation can have a page entry without a snapshot.
        self.record.update(status="nothing_found", perks=[])
        self.record["pages_read"][0]["snapshot"] = None
        check_record(self.record, self.folder)
        claim["url"] = "https://library.example/other"
        with self.assertRaisesRegex(ValueError, "source missing"):
            check_record(self.record, self.folder)

    def test_additional_perk_sources(self):
        fee = dict(url="https://library.example/fees", date_read=self.perk["date_read"],
                   quote="Replacement blades cost $5.")
        (self.folder / "fees.txt.gz").write_bytes(gzip.compress(fee["quote"].encode()))
        page = dict(url=fee["url"], date_read=fee["date_read"], snapshot="fees.txt.gz")
        self.record["pages_read"].append(page)
        self.perk["additional_sources"] = [fee]
        check_record(self.record, self.folder)
        original = {k: self.perk[k] for k in fee}
        for invalid in [None, [], fee, [fee, fee], [original], [dict(fee, quote=" ")],
                        [dict(fee, quote="Free blades.")], [dict(fee, url=self.perk["url"])],
                        [dict(fee, date_read="2025-01-01")], [{"quote": fee["quote"]}]]:
            with self.subTest(extra=invalid), self.assertRaises(ValueError):
                check_record({**self.record, "perks": [
                    {**self.perk, "additional_sources": invalid}]}, self.folder)
        page["snapshot"] = None
        with self.assertRaisesRegex(ValueError, "snapshot"):
            check_record(self.record, self.folder)

    def test_delivery_and_accessibility_require_saved_evidence(self):
        for kind, quote in [
            ("delivery_and_pickup", "Patrons may pick up holds at the curb."),
            ("accessible_reading_and_technology", "We lend braille books."),
        ]:
            with self.subTest(kind=kind):
                perk = dict(self.perk, type=kind, name=kind, details=quote, quote=quote)
                record = dict(self.record, perks=[perk])
                with self.assertRaisesRegex(ValueError, "quote missing"):
                    check_record(record, self.folder)
                (self.folder / "things.txt.gz").write_bytes(gzip.compress(quote.encode()))
                check_record(record, self.folder)

    def test_bad_perk(self):
        for field, value in [("type", "tools"), ("url", ""), ("url", "not a link"),
                             ("quote", " "), ("quote", "Invented."), ("limits", None),
                             ("date_read", "2026-02-30")]:
            with self.subTest(field=field), self.assertRaises(ValueError):
                check_record({**self.record, "perks": [{**self.perk, field: value}]}, self.folder)

    def test_bad_record(self):
        for change in [dict(status="pending"), dict(card={}), dict(pages_read=[]),
                       dict(perks=[]), dict(extra=True),
                       dict(card={**self.record["card"], "residents": "yes"})]:
            with self.subTest(change=change), self.assertRaises(ValueError):
                check_record({**self.record, **change}, self.folder)

    def test_missing_snapshot(self):
        self.record["pages_read"][0]["snapshot"] = None
        with self.assertRaises(ValueError):
            check_record(self.record, self.folder)
