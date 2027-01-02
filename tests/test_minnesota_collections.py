import gzip
import tempfile
import unittest
from pathlib import Path

from scripts.identity import check_identity, load, name_counts, partner_registry


class MinnesotaCollections(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).resolve().parents[1]
        cls.rules = partner_registry(cls.root)
        cls.roster = {r["id"]: r for r in load(cls.root / "data/libraries.json")}
        cls.names = name_counts(list(cls.roster.values()))
        cls.offices = load(cls.root / "data/survey-addresses.json")
        cls.phones = load(cls.root / "data/minnesota-phones.json")
        cls.aliases = load(cls.root / "data/identity-aliases.json")

    def use(self, key):
        self.lib = self.roster[key]
        self.record = load(self.root / f"perks/MN/{key}.json")
        self.meta = load(self.root / f"data/identities/MN/{key}.json")
        self.office = dict(self.offices[key], phone=self.phones[key])
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        for proof in self.meta["proofs"]:
            sn = proof["snapshot"]
            (self.folder / sn).write_bytes((self.root / "pages/MN" / key / sn).read_bytes())
            if proof["role"] == "library":
                self.local = self.folder / sn
            if ".overdrive.com/" in proof["url"]:
                self.member = proof
        self.assertTrue(self.check())

    def check(self):
        return check_identity(self.lib, self.record, self.meta, self.folder, rules=self.rules,
                              aliases=self.aliases, office=self.office, names=self.names)

    def test_wrong_direction_or_phone(self):
        for key, old, new in (("MN0086", "3rd Street SE", "3rd Street SW"),
                              ("MN9024", "567-9951", "567-9915"), ("MN0099", "877-6600", "877-6601")):
            self.use(key)
            body = gzip.decompress(self.local.read_bytes()).decode()
            self.assertIn(old, body)
            self.local.write_bytes(gzip.compress(body.replace(old, new).encode()))
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, "phone"):
                self.check()

    def test_service_area_requires_state_and_independent_directory(self):
        self.use("MN0081")
        body = gzip.decompress(self.local.read_bytes()).replace(b"Southeastern Minnesota", b"our area")
        self.local.write_bytes(gzip.compress(body))
        with self.assertRaisesRegex(ValueError, "service statement"):
            self.check()
        self.use("MN0081")
        self.member["linked_to"] = "https://lakecity.lib.mn.us/about/"
        with self.assertRaisesRegex(ValueError, "corroborating"):
            self.check()

    def test_provider_alias_bound_to_local_identity(self):
        self.use("MN0080")
        self.member["linked_to"] = "https://example.com/"
        with self.assertRaises(ValueError):
            self.check()
        self.use("MN0102")
        self.lib = dict(self.lib, county="Other")
        with self.assertRaisesRegex(ValueError, "wrong county"):
            self.check()

    def test_no_substitution_of_a_different_member(self):
        self.use("MN0085")
        p = next(p for p in self.record["perks"] if p["name"] == "SELCO OverDrive Digital Collection")
        p["additional_sources"][0]["quote"] = "Owatonna Public Library"
        with self.assertRaisesRegex(ValueError, "naming the member"):
            self.check()

    def test_arrowhead_directory_and_local_link(self):
        self.use("MN0021")
        parent = next(p for p in self.meta["proofs"] if p["role"] == "parent")
        path = self.folder / parent["snapshot"]
        original = gzip.decompress(path.read_bytes())
        for value in [b"750", b"8051", b"56649", b"www.internationalfallslibrary.us"]:
            with self.subTest(value=value):
                self.assertIn(value, original)
                path.write_bytes(gzip.compress(original.replace(value, b"other")))
                with self.assertRaisesRegex(ValueError, "Arrowhead"):
                    self.check()
        path.write_bytes(gzip.compress(original))
        self.local.write_bytes(gzip.compress(b"Other Public Library\n"))
        with self.assertRaisesRegex(ValueError, "member name"):
            self.check()

    def test_arrowhead_formats_require_the_named_member(self):
        self.use("MN0027")
        p = next(p for p in self.record["perks"] if p["name"].startswith("Arrowhead Library System OverDrive"))
        p["additional_sources"][0]["quote"] = "Ely Public Library"
        with self.assertRaisesRegex(ValueError, "naming the member"):
            self.check()
        self.use("MN0023")
        self.assertTrue(all(a == "unknown" for a in self.record["card"].values()))
        self.assertFalse(any(p["role"] == "parent" for p in self.meta["proofs"]))
