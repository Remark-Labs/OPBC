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

    def test_careerforce_requires_the_exact_office(self):
        for key, old, new in (("MN0052", b"811", b"813"), ("MN0064", b" N ", b" S "),
                              ("MN0065", b"56293", b"56239"), ("MN0055", b"4748", b"4749")):
            self.use(key)
            proof = next(p for p in self.meta["proofs"] if "careerforce.mn.gov" in p["url"])
            path = self.folder / proof["snapshot"]
            original = gzip.decompress(path.read_bytes())
            self.assertIn(old, original)
            path.write_bytes(gzip.compress(original.replace(old, new)))
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, "CareerForce"):
                self.check()
        self.use("MN0067")
        self.record["perks"].append(dict(next(p for p in self.record["perks"]
            if p["name"] == "CareerForce Corner"), name="Individual coaching"))
        with self.assertRaisesRegex(ValueError, "local job service"):
            self.check()

    def test_plum_creek_office_and_membership(self):
        self.use("MN0057")
        directory = next(p for p in self.meta["proofs"] if p["role"] == "directory")
        path = self.folder / directory["snapshot"]
        body = gzip.decompress(path.read_bytes())
        self.assertIn(b"MarshallPart of", body)
        path.write_bytes(gzip.compress(body.replace(b"MarshallPart of", b"Balaton Community LibraryPart of")))
        with self.assertRaisesRegex(ValueError, "office row"):
            self.check()
        self.use("MN0062")
        path = self.folder / self.member["snapshot"]
        body = gzip.decompress(path.read_bytes())
        path.write_bytes(gzip.compress(body.replace(b"Luverne", b"Hendricks")))
        with self.assertRaisesRegex(ValueError, "office city"):
            self.check()
        self.use("MN0131")
        self.record["perks"][0]["quote"] = "Access e-books, audiobooks and magazines."
        with self.assertRaisesRegex(ValueError, "collection statement"):
            self.check()

    def test_meinders_needs_street_and_phone(self):
        self.use("MN0132")
        body = gzip.decompress(self.local.read_bytes())
        for value in (b"6714", b"220", b" SE,"):
            self.assertIn(value, body)
            self.local.write_bytes(gzip.compress(body.replace(value, b"other")))
            with self.assertRaisesRegex(ValueError, "Meinders"):
                self.check()
