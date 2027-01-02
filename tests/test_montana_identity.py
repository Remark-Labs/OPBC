import gzip
import tempfile
import unittest
from pathlib import Path

from scripts.identity import ASPEN, check_identity, name_counts


class MontanaIdentityTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.lib = dict(id="MT0001", state="MT", city="EXAMPLE", name="EXAMPLE PUBLIC LIBRARY")
        self.office = dict(libid="123", phone="4065551234", address="12 MAIN STREET", zip="59800")
        self.record = dict(status="nothing_found", pages_read=[], card={"reciprocal": "unknown"}, perks=[])
        self.meta = dict(proofs=[], attempted=None, unresolved=[])
        self.rules = {}
        self.aliases = {}
        self.site = "https://example.wixsite.com/library"
        self.body = ("ASPeN: Library Directory\nLibrary\n-\nPublic\n(406) 555-1234\n"
                     "Example Public Library\n12 Main St\nExample, MT 59800\nVisit Website\n"
                     "http://example.wixsite.com/library")
        self.profile = self.add(ASPEN + "123", "state_library", self.body,
                                name="Example Public Library", location="Example, MT 59800",
                                website="http://example.wixsite.com/library")

    def add(self, url, role, body, **attrs):
        page = dict(url=url, date_read="2025-01-01", snapshot=f"proof-{len(self.meta['proofs'])}.txt.gz")
        self.record["pages_read"].append(page)
        proof = dict(page, role=role, sources=[url], **attrs)
        self.meta["proofs"].append(proof)
        self.write(proof, body)
        return proof

    def write(self, proof, body):
        (self.folder / proof["snapshot"]).write_bytes(gzip.compress(body.encode()))

    def check(self):
        return check_identity(self.lib, self.record, self.meta, self.folder, rules=self.rules,
                              names=name_counts([self.lib]), office=self.office, aliases=self.aliases)

    def local(self, name="Example Public Library"):
        return self.add(self.site, "library", name + "\nExample, MT 59800", name=name,
                        listed_by=self.profile["url"])

    def test_survey_identifiers(self):
        self.assertTrue(self.check())
        for field, value in (("libid", "124"), ("phone", "4065551235"), ("zip", "59801"),
                             ("address", "13 MAIN STREET")):
            with self.subTest(field=field):
                previous = self.office[field]
                self.office[field] = value
                with self.assertRaises(ValueError):
                    self.check()
                self.office[field] = previous
        self.lib["city"] = "OTHER"
        with self.assertRaises(ValueError):
            self.check()

    def test_profile_cannot_supply_a_perk(self):
        self.record["perks"].append({"url": self.profile["url"]})
        with self.assertRaisesRegex(ValueError, "identity only"):
            self.check()

    def test_academic_membership_cannot_support_public_claims(self):
        self.write(self.profile, self.body.replace("\nPublic\n", "\nAcademic\n"))
        self.assertTrue(self.check())
        self.record["perks"].append({"url": "https://lender.example/"})
        with self.assertRaisesRegex(ValueError, "academic"):
            self.check()

    def test_exact_department(self):
        local = self.local()
        sibling = dict(url=self.site + "/help", date_read="2025-01-01", snapshot=None)
        self.record["pages_read"].append(sibling)
        local["sources"].append(sibling["url"])
        self.assertTrue(self.check())
        for suffix in ["-annex", "/../other", "/%2e%2e/other", "?branch=other"]:
            local["sources"][1] = sibling["url"] = self.site + suffix
            with self.subTest(suffix=suffix), self.assertRaisesRegex(ValueError, "outside"):
                self.check()

    def test_unlisted_tenant(self):
        self.site = "https://example.wixsite.com/another"
        self.local()
        with self.assertRaisesRegex(ValueError, "path differs"):
            self.check()

    def test_distinctive_name(self):
        self.local("Example Valley Public Library")
        with self.assertRaisesRegex(ValueError, "corroborate"):
            self.check()

    def test_alias_needs_a_public_membership_row(self):
        label = "Example Public Library District"
        self.profile["name"] = label
        self.write(self.profile, self.body.replace("Example Public Library", label))
        self.aliases["MT0001"] = dict(self.office, name=label, url=self.profile["url"])
        url = "https://state.example/members"
        self.rules[url] = dict(role="state_library", state="MT", match="name_city",
                               directory_prefix=ASPEN, heading="Members", entry_type="Library - Public")
        listing = f"Members\n{label}\nExample\nLibrary - Public"
        member = self.add(url, "state_library", listing, linked_to=self.profile["url"])
        self.assertTrue(self.check())
        self.write(member, listing.replace("Library - Public", "Library - Academic"))
        with self.assertRaisesRegex(ValueError, "membership row"):
            self.check()

    def test_named_reciprocal_acceptance_only(self):
        self.local()
        url = "https://lender.example/policies"
        quote = "We honor cards from Example Public Library."
        self.rules[url] = dict(role="vendor", state="MT", match="card_acceptance",
                               provider="MT0002", heading="Borrowing", quote=quote)
        lender = self.add(url, "vendor", "Borrowing\n" + quote, linked_to=self.site)
        answer = dict(url=url, date_read=lender["date_read"], quote=quote)
        self.record["card"]["reciprocal"] = answer
        self.assertTrue(self.check())
        self.record["perks"].append({"url": url})
        with self.assertRaisesRegex(ValueError, "only reciprocal"):
            self.check()
        self.record["perks"].clear()
        answer["quote"] = self.rules[url]["quote"] = "We honor cards from Other Public Library."
        self.write(lender, "Borrowing\n" + answer["quote"])
        with self.assertRaisesRegex(ValueError, "must name"):
            self.check()

    def set_site(self, listed, actual):
        self.body = self.body.replace(self.profile["website"], listed)
        self.profile["website"] = listed
        self.write(self.profile, self.body)
        self.site = actual
        return self.local()

    def test_department_menu_requires_the_label_and_heading(self):
        self.site = "https://county.example/library.html"
        local = self.set_site(self.site, self.site)
        url = "https://county.example/print.html"
        self.rules[self.site] = dict(role="parent", match="department_menu", state="MT", system="MT0001",
                                     heading="My Library", links={url: "Remote printing"})
        self.record["pages_read"].append(dict(url=url, date_read="2025-01-01", snapshot=None))
        local["sources"].append(url)
        body = "Example Public Library\n406-555-1234\n\nMy Library >\n" + url + "\nRemote printing"
        self.write(local, body)
        self.assertTrue(self.check())
        for incorrect in (body.replace("My Library", "Public Works"), body.replace("Remote", "Office"),
                          body.replace("print.html", "county.html"), body.replace("1234", "1235")):
            self.write(local, incorrect)
            with self.assertRaises(ValueError):
                self.check()
        self.write(local, body)
        self.rules[self.site]["system"] = "MT0002"
        with self.assertRaises(ValueError):
            self.check()

    def test_trailing_space_needs_the_government_address(self):
        self.site = "https://example.gov/library"
        local = self.set_site(self.site + "%20", self.site)
        body = "Example Public Library\n12 Main St\n406-555-1234"
        self.write(local, body)
        self.assertTrue(self.check())
        for wrong in (body.replace("12 Main", "13 Main"), body.replace("1234", "1235")):
            self.write(local, wrong)
            with self.assertRaisesRegex(ValueError, "government office"):
                self.check()

    def test_redirect_with_mixed_case_state_requires_the_whole_contact_line(self):
        self.office["address"] += " NORTH"
        self.body = self.body.replace("12 Main St", "12 Main St North")
        local = self.set_site("https://www.library.example/", "https://library.example/")
        local["redirect_from"] = self.profile["website"]
        body = "Example Public Library, 12 N Main St, Example, Mt, 59800 (406) 555-1234"
        self.write(local, body)
        self.assertTrue(self.check())
        for wrong in (body.replace(" N ", " S "), body.replace("59800", "59801"),
                      body.replace("1234", "1235"), body.replace("12 N", "\n12 N")):
            self.write(local, wrong)
            with self.assertRaisesRegex(ValueError, "unverified website redirect"):
                self.check()

    def test_clipped_town_needs_full_state_profile_and_local_phone(self):
        self.lib["city"] = "WHITE SULPHUR SPRING"
        place = "White Sulphur Springs, MT"
        self.profile["location"] = place + " 59800"
        self.write(self.profile, self.body.replace("Example, MT", place))
        body = "Example Public Library\n" + place + " 59800\n406-555-1234"
        local = self.add(self.site, "library", body, name="Example Public Library", location=place)
        self.assertTrue(self.check())
        for wrong in (body.replace("1234", "1235"), body.replace("59800", "59801")):
            self.write(local, wrong)
            with self.assertRaisesRegex(ValueError, "clipped survey town"):
                self.check()
        self.write(local, body)
        self.lib["city"] = "WHITE SULPHUR SPRIN"
        with self.assertRaises(ValueError):
            self.check()
