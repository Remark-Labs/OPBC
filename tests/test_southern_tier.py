import gzip
import tempfile
import unittest
from pathlib import Path

from scripts.identity import (NY_OFFICES, SOUTHERN_TIER, STLS_GUIDE, WAYLAND,
                              check_identity, load, name_counts, partner_registry)


class SouthernTier(unittest.TestCase):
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

    def test_savona_needs_both_names_and_provider_link(self):
        for url, token in [(SOUTHERN_TIER, b"benedekmemoriallibrary.org"),
                           ("https://benedekmemoriallibrary.org/", b"Savona Free Library")]:
            self.use("NY0095")
            body = gzip.decompress(self.files[url].read_bytes())
            self.assertIn(token, body)
            self.files[url].write_bytes(gzip.compress(body.replace(token, b"other")))
            with self.assertRaisesRegex(ValueError, "Savona"):
                self.check()

    def test_wayland_needs_independent_office_and_local_phone(self):
        for url, token in [(WAYLAND, b"728.5380"), (NY_OFFICES, b"14572"),
                           (WAYLAND, b"DigitalLibraryCard")]:
            self.use("NY0096")
            body = gzip.decompress(self.files[url].read_bytes())
            self.assertIn(token, body)
            self.files[url].write_bytes(gzip.compress(body.replace(token, b"other")))
            with self.assertRaises(ValueError):
                self.check()

    def test_cannot_substitute_another_library_or_membership_date(self):
        for field, value in [("quote", "Wayland Free Library"), ("date_read", "2027-01-01")]:
            self.use("NY0076")
            perk = next(p for p in self.record["perks"] if p["url"] == STLS_GUIDE)
            next(a for a in perk["additional_sources"] if a["url"] == SOUTHERN_TIER)[field] = value
            with self.assertRaisesRegex(ValueError, "member citation"):
                self.check()

    def test_directory_cannot_establish_a_perk(self):
        self.use("NY0076")
        self.record["perks"][0]["url"] = SOUTHERN_TIER
        with self.assertRaisesRegex(ValueError, "member list"):
            self.check()

    def test_digital_signup_does_not_establish_fees(self):
        self.use("NY0076")
        card = self.record["card"]
        card["non_resident_fee"] = card["online_signup"]
        with self.assertRaisesRegex(ValueError, "digital signup"):
            self.check()
