import gzip
import tempfile
import unittest
from pathlib import Path

from scripts.identity import FINGER_LAKES, FINGER_OVERDRIVE, SENECA, check_identity, load


class FingerLakes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).resolve().parents[1]
        cls.roster = {r["id"]: r for r in load(cls.root / "data/libraries.json")}
        cls.offices = load(cls.root / "data/survey-addresses.json")
        cls.aliases = load(cls.root / "data/identity-aliases.json")

    def use(self, key):
        self.key = key
        self.record = load(self.root / f"perks/NY/{key}.json")
        self.meta = load(self.root / f"data/identities/NY/{key}.json")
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
        return check_identity(self.roster[self.key], self.record, self.meta, self.folder,
                              aliases=self.aliases, office=self.offices[self.key])

    def test_member_link_town_county_and_independent_name(self):
        for key, url, token in (("NY0140", FINGER_LAKES, b"springportfreelibrary.org"),
                                ("NY0141", FINGER_LAKES, b"Weedsport"),
                                ("NY0144", FINGER_LAKES, b"Cortland County"),
                                ("NY0149", SENECA, b"Edith B. Ford"),
                                ("NY0159", FINGER_LAKES, b"grotonpubliclibrary.net"),
                                ("NY0151", "https://wlhs-ny.com/", b"13165"),
                                ("NY0138", FINGER_OVERDRIVE, b"Powers Library")):
            with self.subTest(key=key):
                self.use(key)
                path = self.files[url]
                text = gzip.decompress(path.read_bytes())
                self.assertIn(token, text)
                path.write_bytes(gzip.compress(text.replace(token, b"other")))
                with self.assertRaises(ValueError):
                    self.check()

    def test_member_list_cannot_establish_a_benefit(self):
        self.use("NY0159")
        self.record["perks"][0]["url"] = SENECA
        with self.assertRaisesRegex(ValueError, "membership evidence only"):
            self.check()

    def test_partner_statement_needs_the_local_member(self):
        self.use("NY0143")
        perk = next(p for p in self.record["perks"] if p["url"] == FINGER_OVERDRIVE)
        perk["additional_sources"][0]["quote"] = "Powers Library"
        with self.assertRaisesRegex(ValueError, "member citation"):
            self.check()
