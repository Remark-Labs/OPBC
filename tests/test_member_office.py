import gzip
import tempfile
import unittest
from pathlib import Path

from scripts.identity import check_identity, load, partner_registry


class MemberOfficeTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(__file__).resolve().parents[1]
        self.rules = partner_registry(self.root)
        self.aliases = load(self.root / "data/identity-aliases.json")
        self.offices = load(self.root / "data/survey-addresses.json")
        self.phones = load(self.root / "data/illinois-phones.json")
        self.roster = {lib["id"]: lib for lib in load(self.root / "data/libraries.json")}

    def use(self, key):
        self.lib = self.roster[key]
        self.office = dict(self.offices[key], phone=self.phones[key])
        self.record = load(self.root / f"perks/IL/{key}.json")
        self.meta = load(self.root / f"data/identities/IL/{key}.json")
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        for proof in self.meta["proofs"]:
            file = self.folder / proof["snapshot"]
            file.write_bytes((self.root / "pages/IL" / key / file.name).read_bytes())
            kind = self.rules.get(proof["url"], {}).get("match")
            if kind == "member_office":
                self.member = proof
                self.page = file
            if kind == "office_row":
                self.directory = file
        self.assertTrue(self.check())

    def check(self):
        return check_identity(self.lib, self.record, self.meta, self.folder,
                              rules=self.rules, aliases=self.aliases, office=self.office)

    def reject(self, file, *edits):
        body = gzip.decompress(file.read_bytes()).decode()
        for old, new in edits:
            self.assertIn(old, body)
            file.write_bytes(gzip.compress(body.replace(old, new).encode()))
            with self.subTest(change=new), self.assertRaises(ValueError):
                self.check()

    def test_pass_office(self):
        self.use("IL0037")
        self.reject(self.page, ("Bedford Park Public Library", "Bedford Public Library"),
                    ("7816 W", "7816 E"), ("65th Pl", "65th St"), ("60501", "60502"),
                    ("Illinois", "Indiana"), ("458-6826", "458-6827"),
                    ("7816 W", "Another Library\n7816 W"))

    def test_only_reviewed_partner_pages(self):
        self.use("IL0037")
        extra = "https://www.museumadventure.org/other/"
        self.member["sources"].append(extra)
        self.record["pages_read"].append(dict(url=extra, date_read=self.member["date_read"], snapshot=None))
        with self.assertRaisesRegex(ValueError, "unregistered partner"):
            self.check()

    def test_spelling_requires_full_directory_address(self):
        self.use("IL0329")
        self.reject(self.directory, ("801 S School", "801 School"))
        self.use("IL0146")
        self.reject(self.directory, ("East Dundee", "Dundee"))

    def test_branch_and_help_center(self):
        self.use("IL0217")
        self.reject(self.page, ("SMRP", "SMRX"), ("2001 Delmar Avenue", "2145 Johnson Road"))
        self.use("IL0121")
        self.reject(self.page, ("618.982.2141", "618.982.2142"), ("62959", "62958"))
