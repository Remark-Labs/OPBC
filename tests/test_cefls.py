import gzip
import tempfile
import unittest
from pathlib import Path

from scripts.identity import (CEF_BASE, CEF_MEMBERS, CEF_PROVIDER,
                              check_identity, load, name_counts, partner_registry)


class RegionalProfiles(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).resolve().parents[1]
        cls.rules = partner_registry(cls.root)
        cls.roster = {r["id"]: r for r in load(cls.root / "data/libraries.json")}
        cls.names = name_counts(cls.roster.values())
        cls.offices = load(cls.root / "data/survey-addresses.json")
        cls.phones = load(cls.root / "data/new-york-phones.json")
        cls.aliases = load(cls.root / "data/identity-aliases.json")

    def use(self, key):
        self.lib = self.roster[key]
        self.record = load(self.root / f"perks/NY/{key}.json")
        self.meta = load(self.root / f"data/identities/NY/{key}.json")
        self.office = dict(self.offices[key], phone=self.phones[key])
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)
        self.files = {}
        for proof in self.meta["proofs"]:
            name = proof["snapshot"]
            path = self.folder / name
            path.write_bytes((self.root / "pages/NY" / key / name).read_bytes())
            self.files[proof["url"]] = path
        self.assertTrue(self.check())

    def check(self):
        return check_identity(self.lib, self.record, self.meta, self.folder,
                              rules=self.rules, aliases=self.aliases, names=self.names, office=self.office)

    def test_reviewed_profiles(self):
        for key in CEF_MEMBERS:
            with self.subTest(key=key):
                self.use(key)

    def test_contact_or_site_swap(self):
        for key, token in [("NY0112", b"9 Church Lane"), ("NY0113", b"12928"),
                           ("NY0117", b"1796 Route 73"), ("NY0122", b"townofticonderoga.gov"),
                           ("NY0127", b"946-7701"), ("NY0129", b"Hogansburg")]:
            with self.subTest(key=key):
                self.use(key)
                path = self.files[CEF_BASE + CEF_MEMBERS[key][0] + "/"]
                body = gzip.decompress(path.read_bytes())
                self.assertIn(token, body)
                path.write_bytes(gzip.compress(body.replace(token, b"other")))
                with self.assertRaises(ValueError):
                    self.check()

    def test_town_page_needs_library_phone(self):
        self.use("NY0122")
        path = self.files["https://townofticonderoga.gov/black-watch-memorial-library/"]
        body = gzip.decompress(path.read_bytes()).replace(b"518-585-7380", b"518-585-6677")
        path.write_bytes(gzip.compress(body))
        with self.assertRaisesRegex(ValueError, "phone mismatch"):
            self.check()

    def test_parent_cannot_cover_another_member(self):
        self.use("NY0113")
        other = CEF_BASE + "chazy/"
        self.record["pages_read"].append(dict(url=other, date_read="2027-01-02", snapshot=None))
        self.meta["proofs"][0]["sources"].append(other)
        with self.assertRaisesRegex(ValueError, "another CEFLS"):
            self.check()

    def test_provider_list_cannot_replace_regional_statement(self):
        self.use("NY0130")
        self.record["perks"][0]["url"] = CEF_PROVIDER
        with self.assertRaisesRegex(ValueError, "only establishes membership"):
            self.check()

    def test_membership_needs_its_own_read_date(self):
        self.use("NY0121")
        self.record["perks"][0]["additional_sources"][0]["date_read"] = "2027-01-01"
        with self.assertRaisesRegex(ValueError, "dated CEFLS"):
            self.check()
