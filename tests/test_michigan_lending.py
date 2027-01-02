import unittest
from pathlib import Path

from scripts.identity import check_identity, load, name_counts, partner_registry, street
from scripts.progress import OVERDRIVE_PROMPT


class MichiganLendingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).resolve().parents[1]
        cls.rules = partner_registry(cls.root)
        cls.roster = {r["id"]: r for r in load(cls.root / "data/libraries.json")}
        cls.names = name_counts(list(cls.roster.values()))
        cls.offices = load(cls.root / "data/survey-addresses.json")
        cls.phones = load(cls.root / "data/michigan-phones.json")

    def use(self, key):
        self.lib = self.roster[key]
        self.office = dict(self.offices[key], phone=self.phones[key])
        self.record = load(self.root / f"perks/MI/{key}.json")
        self.meta = load(self.root / f"data/identities/MI/{key}.json")
        self.folder = self.root / "pages/MI" / key
        self.perk, = [p for p in self.record["perks"] if p["name"] == "OverDrive partner borrowing"]
        self.assertTrue(self.check())

    def check(self):
        return check_identity(self.lib, self.record, self.meta, self.folder,
                              rules=self.rules, names=self.names, office=self.office)

    def test_exact_participant(self):
        for key, wrong in (("MI0036", "Hartland Blair Memorial Library"),
                           ("MI0220", "St. Louis/Maud Preston Palenske Memorial Library"),
                           ("MI0342", "Traverse Area District Library - East Branch"),
                           ("MI0048", "Burr Oak Township Library Annex")):
            with self.subTest(key=key):
                self.use(key)
                self.perk["additional_sources"][0]["quote"] = wrong
                with self.assertRaisesRegex(ValueError, "exact member"):
                    self.check()

    def test_wrong_partner_list_or_generic_evidence(self):
        self.use("MI0048")
        self.perk["quote"] = self.perk["quote"].replace("Woodlands Downloadable Library", "Other Library")
        with self.assertRaisesRegex(ValueError, "partner list"):
            self.check()
        self.use("MI0048")
        self.perk["additional_sources"].append(dict(self.perk["additional_sources"][0], quote=OVERDRIVE_PROMPT))
        with self.assertRaisesRegex(ValueError, "one dated"):
            self.check()

    def test_multiline_terms_need_exact_membership_and_wording(self):
        self.use("MI0013")
        claim = next(p for p in self.record["perks"] if p["type"] == "newspapers_and_magazines")
        claim["quote"] = claim["quote"].splitlines()[-1]
        with self.assertRaisesRegex(ValueError, "collection statement"):
            self.check()

    def test_survey_office(self):
        self.assertEqual(street("6175 Library Ln"), street("6175 Library Lane"))
        self.assertEqual(street("49015 Pontiac Trl"), street("49015 Pontiac Trail"))
        self.assertNotEqual(street("6175 Library Ln"), street("6175 Library Trl"))
        self.use("MI0411")
        self.office["phone"] = "6165550000"
        with self.assertRaisesRegex(ValueError, "survey street"):
            self.check()
