import gzip
import tempfile
import unittest
from pathlib import Path

from scripts.identity import NH_DOWNLOADS, check_identity, load, name_counts, partner_registry


class NewHampshire(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).resolve().parents[1]
        cls.rules = partner_registry(cls.root)
        cls.roster = {r["id"]: r for r in load(cls.root / "data/libraries.json")}
        cls.offices = load(cls.root / "data/survey-addresses.json")
        cls.phones = load(cls.root / "data/new-hampshire-phones.json")
        cls.aliases = load(cls.root / "data/identity-aliases.json")

    def use(self, key):
        self.lib = self.roster[key]
        self.names = name_counts(self.roster.values())
        self.record = load(self.root / f"perks/NH/{key}.json")
        self.meta = load(self.root / f"data/identities/NH/{key}.json")
        self.office = dict(self.offices[key], phone=self.phones[key])
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)
        for proof in self.meta["proofs"]:
            name = proof["snapshot"]
            path = self.folder / name
            path.write_bytes((self.root / "pages/NH" / key / name).read_bytes())
            if proof["role"] in {"library", "directory"}:
                self.local = path
            if proof["url"] == NH_DOWNLOADS:
                self.member = path
        self.assertTrue(self.check())

    def check(self):
        return check_identity(self.lib, self.record, self.meta, self.folder,
                              rules=self.rules, aliases=self.aliases, names=self.names, office=self.office)

    def test_patten_requires_unique_name_and_office_match(self):
        self.use("NH0221")
        self.names[("NH", ("patten", "free", "library"))] += 1
        with self.assertRaisesRegex(ValueError, "unique name"):
            self.check()
        self.use("NH0221")
        self.office["zip"] = "03765"
        with self.assertRaisesRegex(ValueError, "office row"):
            self.check()

    def test_hill_and_hill_public_are_distinct(self):
        self.use("NH0107")
        body = gzip.decompress(self.member.read_bytes())
        self.member.write_bytes(gzip.compress(body.replace(b"Hill Library", b"Hill Public Library")))
        with self.assertRaisesRegex(ValueError, "member entry"):
            self.check()

    def test_local_phone_must_follow_the_correct_zip(self):
        self.use("NH0163")
        self.office["phone"] = "6037985614"
        with self.assertRaisesRegex(ValueError, "Chichester"):
            self.check()

    def test_magazine_needs_statement_and_dated_membership(self):
        self.use("NH0032")
        magazine = next(p for p in self.record["perks"] if p["type"] == "newspapers_and_magazines")
        magazine["additional_sources"][0]["date_read"] = "2027-01-01"
        with self.assertRaisesRegex(ValueError, "naming the member"):
            self.check()
        magazine["quote"] = "You need a library card to borrow digital titles."
        with self.assertRaisesRegex(ValueError, "collection statement"):
            self.check()
