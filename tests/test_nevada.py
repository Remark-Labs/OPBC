import gzip
import tempfile
import unittest
from pathlib import Path

from scripts import nevada as nv
from scripts.identity import check_identity, load, name_counts, partner_registry


class NevadaParticipants(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).resolve().parents[1]
        cls.rules = partner_registry(cls.root)
        cls.roster = {r["id"]: r for r in load(cls.root / "data/libraries.json")}
        cls.names = name_counts(cls.roster.values())
        cls.offices = load(cls.root / "data/survey-addresses.json")
        cls.phones = load(cls.root / "data/nevada-phones.json")
        cls.aliases = load(cls.root / "data/identity-aliases.json")

    def use(self, key):
        self.lib = self.roster[key]
        self.record = load(self.root / f"perks/NV/{key}.json")
        self.meta = load(self.root / f"data/identities/NV/{key}.json")
        self.office = dict(self.offices[key], phone=self.phones[key])
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)
        self.files = {}
        for proof in self.meta["proofs"]:
            name = proof["snapshot"]
            path = self.folder / name
            path.write_bytes((self.root / "pages/NV" / key / name).read_bytes())
            self.files[proof["url"]] = path
        self.assertTrue(self.check())

    def check(self):
        return check_identity(self.lib, self.record, self.meta, self.folder,
                              rules=self.rules, aliases=self.aliases, names=self.names, office=self.office)

    def change(self, url, token, replacement):
        path = self.files[url]
        body = gzip.decompress(path.read_bytes())
        self.assertIn(token, body)
        path.write_bytes(gzip.compress(body.replace(token, replacement)))
        with self.assertRaises(ValueError):
            self.check()

    def test_physical_and_digital_programs_have_separate_members(self):
        for url in [nv.PHYSICAL, nv.DIGITAL]:
            with self.subTest(url=url):
                self.use("NV0017")
                self.change(url, b"Mineral County Library", b"Pershing County Library")

    def test_digital_offer_needs_participation_evidence(self):
        self.use("NV0020")
        self.record["perks"][0].pop("additional_sources")
        with self.assertRaisesRegex(ValueError, "both participant and offer"):
            self.check()

    def test_directory_is_not_a_benefit(self):
        self.use("NV0014")
        self.record["perks"][0]["url"] = nv.DIRECTORY
        with self.assertRaisesRegex(ValueError, "lists cannot establish"):
            self.check()

    def test_local_libby_mention_needs_cooperative_offer_for_membership(self):
        self.use("NV0004")
        p = next(p for p in self.record["perks"] if p["name"] == "Libby")
        p["additional_sources"] = [a for a in p["additional_sources"] if a["url"] != nv.GUIDE]
        with self.assertRaisesRegex(ValueError, "both participant and offer"):
            self.check()

    def test_physical_claim_needs_dated_local_entry(self):
        self.use("NV0007")
        p = next(p for p in self.record["perks"] if p["url"] == nv.POLICY)
        p["additional_sources"] = []
        with self.assertRaisesRegex(ValueError, "own named participant"):
            self.check()

    def test_directory_must_match_local_evidence(self):
        for key, url, token in [
                ("NV0012", nv.LISTED["NV0012"][1], b"707-2665"),
                ("NV0015", nv.DIRECTORY, b"20 Nevin Way"),
                ("NV0005", nv.DIRECTORY, b"pahrumplibrary.org"),
                ("NV0027", nv.DIRECTORY, b"937-2215"),
                ("NV0018", nv.LEARNING, b"North Las Vegas Library District"),
                ("NV0008", nv.VEGAS, b"Henderson Libraries")]:
            with self.subTest(key=key):
                self.use(key)
                self.change(url, token, b"other")

    def test_county_site_only_covers_reviewed_library_pages(self):
        self.use("NV0015")
        url = "https://www.lyon-county.org/finance"
        self.record["pages_read"].append(dict(url=url, date_read="2027-01-02", snapshot=None))
        next(p for p in self.meta["proofs"] if p["role"] == "library")["sources"].append(url)
        with self.assertRaisesRegex(ValueError, "unrelated Lyon County"):
            self.check()
