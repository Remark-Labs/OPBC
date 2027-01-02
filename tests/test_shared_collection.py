import gzip
import tempfile
import unittest
from pathlib import Path

from scripts.identity import check_identity, name_counts
from scripts.progress import generic_evidence, OVERDRIVE_PROMPT


class SharedCollectionTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.lib = dict(state="IL", id="IL0001", name="EXAMPLE LIBRARY", city="EXAMPLE", county="LAKE")
        self.office = dict(address="123 MAIN STREET", zip="60000", phone="8475551234")
        self.directory = "https://directory.example/illinois"
        self.member = "https://collection.example/members"
        self.program = "https://collection.example/"
        self.label = "Example Library"
        self.day = "2025-01-01"
        self.quote = "The shared collection provides ebooks to its member libraries."
        self.kind = "ebooks_and_audiobooks"
        self.row = ("Illinois Public Libraries\nLibraryAddressZIPCountyPhone\n"
                    "Example Library123 Main St, Example60000Lake(847) 555-1234")
        self.perk = dict(type=self.kind, name="Shared books", url=self.program, quote=self.quote,
                         date_read=self.day, additional_sources=[
                             dict(url=self.member, date_read=self.day, quote=self.label)])
        self.record = dict(status="done", card={}, perks=[self.perk], pages_read=[])
        self.meta = dict(proofs=[], attempted=None, unresolved=[])
        self.rules = {
            self.directory: dict(state="IL", role="directory", match="office_row",
                                 heading="Illinois Public Libraries", vendor_urls=[self.member]),
            self.member: dict(state="IL", role="vendor", match="name", heading="Participating libraries"),
            self.program: dict(state="IL", role="vendor", match="collection", service="Shared books",
                               quote=self.quote, types=[self.kind], membership_urls=[self.member],
                               heading="Our collection")}
        self.add(self.directory, self.row, name=self.label, location="Example")
        self.add(self.member, "Participating libraries\nExample Library", linked_to=self.directory)
        self.add(self.program, "Our collection\n" + self.quote, linked_to=self.member)

    def add(self, url, text, **fields):
        page = dict(url=url, date_read=self.day, snapshot=f"{len(self.meta['proofs'])}.txt.gz")
        self.record["pages_read"].append(page)
        self.meta["proofs"].append(dict(page, role=self.rules[url]["role"], sources=[url], **fields))
        (self.folder / page["snapshot"]).write_bytes(gzip.compress(text.encode()))

    def check(self):
        return check_identity(self.lib, self.record, self.meta, self.folder,
                              names=name_counts([self.lib]), rules=self.rules, office=self.office)

    def test_directory_row(self):
        self.assertTrue(self.check())
        for old, new in (("Illinois", "Indiana"), ("123 Main", "124 Main"), ("60000", "60001"),
                         ("Lake", "Cook"), ("555-1234", "555-1235"), ("Example60000", "Other60000"),
                         ("123 Main", " Branch123 Main"), ("123 Main", "\n123 Main")):
            (self.folder / "0.txt.gz").write_bytes(gzip.compress(self.row.replace(old, new).encode()))
            with self.subTest(change=new), self.assertRaises(ValueError):
                self.check()

    def test_county_spacing_preserves_name(self):
        self.lib["county"] = "DE WITT"
        page = self.folder / "0.txt.gz"
        page.write_bytes(gzip.compress(self.row.replace("Lake", "Dewitt").encode()))
        self.assertTrue(self.check())
        for county in ("De Wit", "Witt", "Dewitt County", "Dewitt2"):
            page.write_bytes(gzip.compress(self.row.replace("Lake", county).encode()))
            with self.assertRaisesRegex(ValueError, "county"):
                self.check()

    def test_roster_requires_exact_member(self):
        (self.folder / "1.txt.gz").write_bytes(gzip.compress(b"Participating libraries\nExample Library North"))
        with self.assertRaisesRegex(ValueError, "exact member"):
            self.check()

    def test_collection_needs_member_citation(self):
        self.perk["additional_sources"][0]["quote"] = "Other Library"
        with self.assertRaisesRegex(ValueError, "naming the member"):
            self.check()
        self.perk["additional_sources"].clear()
        with self.assertRaisesRegex(ValueError, "naming the member"):
            self.check()

    def test_collection_needs_correct_program(self):
        for key, wrong in (("quote", OVERDRIVE_PROMPT), ("name", "Other service"),
                           ("date_read", "2025-01-02"), ("type", "newspapers_and_magazines")):
            before = self.perk[key]
            self.perk[key] = wrong
            with self.subTest(field=key), self.assertRaisesRegex(ValueError, "collection statement"):
                self.check()
            self.perk[key] = before
        self.meta["proofs"][2]["linked_to"] = self.directory
        with self.assertRaisesRegex(ValueError, "registered membership"):
            self.check()

    def test_directory_cannot_supply_benefit(self):
        self.perk["additional_sources"].append(dict(url=self.directory, date_read=self.day, quote=self.label))
        with self.assertRaisesRegex(ValueError, "directories cannot"):
            self.check()

    def test_count_prompt_once_per_perk(self):
        prompt = {"quote": OVERDRIVE_PROMPT.replace(" ", "\n")}
        self.perk["additional_sources"].extend([prompt, prompt])
        perks = [self.perk, dict(self.perk, quote=OVERDRIVE_PROMPT)]
        self.assertEqual(generic_evidence(perks), {self.kind: 2})
        self.assertEqual(generic_evidence(perks, primary_only=True), {self.kind: 1})

    def test_share_township_needs_complete_office_contact(self):
        self.lib["name"] = "EXAMPLE TOWNSHIP LIBRARY"
        url = "https://share.illinoisheartland.org/connect/member-libraries"
        row = "TEST Example Twp Library ZCH 123 Main St PO Box 11, Example, IL 60000 847-555-1234"
        self.record.update(perks=[], pages_read=[], status="nothing_found")
        self.meta["proofs"].clear()
        self.rules[url] = {"role": "parent"}
        self.add(url, row, name="Example Twp Library", location="Example, IL")
        self.assertTrue(self.check())
        for changed in (row.replace("123 Main", "124 Main"), row.replace("1234", "1235"),
                        row.replace("Example, IL", "Other, IL"), row.replace("60000 ", "60000\n")):
            (self.folder / "0.txt.gz").write_bytes(gzip.compress(changed.encode()))
            with self.assertRaises(ValueError):
                self.check()

    def test_alias_cannot_stand_alone(self):
        self.lib["name"] = "EXAMPLE LIBRARY DISTRICT"
        aliases = {"IL0001": dict(url=self.directory, name=self.label, address="123 MAIN STREET", zip="60000")}
        with self.assertRaisesRegex(ValueError, "independent roster-name"):
            check_identity(self.lib, self.record, self.meta, self.folder, aliases=aliases,
                           names=name_counts([self.lib]), rules=self.rules, office=self.office)
