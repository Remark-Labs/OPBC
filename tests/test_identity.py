import gzip
import tempfile
import unittest
from pathlib import Path

from scripts.identity import check_identity, digest


class IdentityTests(unittest.TestCase):
    def setUp(self):
        root = tempfile.TemporaryDirectory()
        self.addCleanup(root.cleanup)
        self.folder = Path(root.name)
        self.lib = dict(id="IL0001", name="SPRINGFIELD PUBLIC LIBRARY", city="SPRINGFIELD", state="IL")
        self.url = "https://library.example/contact"
        page = dict(url=self.url, date_read="2025-04-10", snapshot="contact.txt.gz")
        self.record = dict(status="done", pages_read=[page], perks=[{"name": "Park pass"}])
        self.proof = dict(page, sources=[self.url], role="library", name="Springfield Public Library",
                          location="Springfield, IL")
        self.meta = dict(proofs=[self.proof], unresolved=[], attempted=None)
        self.write("Springfield Public Library — 12 Main Street, Springfield, IL 62701")

    def write(self, body):
        (self.folder / "contact.txt.gz").write_bytes(gzip.compress(body.encode()))

    def check(self, legacy=None):
        return check_identity(self.lib, self.record, self.meta, self.folder, legacy)

    def test_identity(self):
        self.assertTrue(self.check())
        self.proof["role"] = "parent"
        self.assertTrue(self.check())

    def test_lowercase_state_requires_the_complete_survey_address(self):
        self.lib.update(name="Shelby Library", state="IN", city="SHELBY")
        self.proof.update(name="Shelby Library", location="Shelby, in")
        office = dict(address="12 MAIN STREET", zip="46377")
        def verify():
            return check_identity(self.lib, self.record, self.meta, self.folder, office=office)
        self.write("Shelby Library 12 Main St Shelby, in 46377")
        self.assertTrue(verify())
        for line in ("Shelby, in the local area", "13 Main St Shelby, in 46377",
                     "12 Main St Shelby, in 46376", "12 Main St Shelby, in the county 46377"):
            self.write("Shelby Library " + line)
            with self.assertRaisesRegex(ValueError, "city or state"):
                verify()

    def test_namesake(self):
        self.lib["state"] = "MO"
        with self.assertRaisesRegex(ValueError, "city or state"):
            self.check()
        self.lib.update(city="Decatur", state="IL")
        with self.assertRaisesRegex(ValueError, "city or state"):
            self.check()
        self.lib.update(city="Springfield", name="Springfield County Library")
        with self.assertRaisesRegex(ValueError, "name differs"):
            self.check()

    def test_vendor_must_identify_this_library(self):
        self.proof["role"] = "vendor"
        self.write("Springfield, IL. Select a library and borrow titles.")
        with self.assertRaisesRegex(ValueError, "name absent"):
            self.check()
        self.write("Springfield Public Library " + "other entries " * 40 + "Springfield, IL")
        with self.assertRaisesRegex(ValueError, "together"):
            self.check()

    def test_source_injection(self):
        url = "https://library.example.unrelated.org/"
        self.record["pages_read"].append(dict(url=url, date_read="2025-04-10", snapshot=None))
        with self.assertRaisesRegex(ValueError, "every page"):
            self.check()
        self.proof["sources"].append(url)
        with self.assertRaisesRegex(ValueError, "unrelated source"):
            self.check()

    def test_unverified_claims_are_frozen(self):
        self.meta.update(proofs=[], unresolved=[self.url])
        frozen = digest(self.record)
        self.assertFalse(self.check(frozen))
        with self.assertRaisesRegex(ValueError, "unverified"):
            self.check()
        self.record["perks"].append({"name": "New service"})
        with self.assertRaisesRegex(ValueError, "unverified"):
            self.check(frozen)

    def test_no_content(self):
        self.record.update(status="blocked_by_robots", pages_read=[], perks=[])
        self.meta.update(proofs=[])
        with self.assertRaisesRegex(ValueError, "unverified"):
            self.check()
        self.meta["attempted"] = dict(url="https://library.example/robots.txt",
                                      date_read="2025-04-10", details="Disallows all crawlers.")
        self.assertTrue(self.check())

    def test_same_host_different_tenants(self):
        base = "https://sites.google.com/view/"
        self.record["pages_read"][0]["url"] = self.proof["url"] = base + "first"
        self.proof["sources"] = [base + "first", base + "other"]
        with self.assertRaisesRegex(ValueError, "unrelated source"):
            self.check()

    def test_wrong_snapshot_and_date(self):
        self.proof["snapshot"] = "../elsewhere.txt.gz"
        with self.assertRaisesRegex(ValueError, "unsafe"):
            self.check()
        self.proof["date_read"] = "2025-04-11"
        with self.assertRaisesRegex(ValueError, "absent"):
            self.check()

    def add_link(self, url, method, body, role="vendor"):
        from scripts.identity import name_counts
        if not hasattr(self, "registry"):
            self.registry = {}
            self.names = name_counts([self.lib])
        page = dict(url=url, date_read="2025-04-10", snapshot="partner-" + method + ".txt.gz")
        self.record["pages_read"].append(page)
        self.meta["proofs"].append(dict(page, role=role, sources=[url], linked_to=self.url))
        self.registry[url] = dict(role=role, state="IL", heading="Illinois Consortium", match=method)
        (self.folder / page["snapshot"]).write_bytes(gzip.compress(body.encode()))

    def linked(self):
        return check_identity(self.lib, self.record, self.meta, self.folder,
                              rules=self.registry, names=self.names,
                              office=dict(address="12 MAIN STREET", zip="62701"))

    def test_member_is_named_and_state_specific(self):
        from scripts.identity import name_counts
        url = "https://consortium.example/borrow"
        self.add_link(url, "name", "Illinois Consortium\nSpringfield Public Library")
        self.assertTrue(self.linked())
        self.names = name_counts([self.lib, dict(self.lib, city="Other")])
        with self.assertRaisesRegex(ValueError, "ambiguous"):
            self.linked()
        self.registry[url]["state"] = "MA"
        with self.assertRaisesRegex(ValueError, "jurisdiction"):
            self.linked()

    def test_initial_saint_abbreviation_checks_name_collisions(self):
        from scripts.identity import name_counts
        url = "https://consortium.example/members"
        self.lib["name"] = "SAINT CLAIR COUNTY LIBRARY"
        self.write("Saint Clair County Library, Springfield, IL")
        self.proof["name"] = "Saint Clair County Library"
        self.add_link(url, "name", "Illinois Consortium\nSt. Clair County Library")
        self.assertTrue(self.linked())
        self.names = name_counts([self.lib, dict(self.lib, name="ST. CLAIR COUNTY LIBRARY")])
        with self.assertRaisesRegex(ValueError, "ambiguous"):
            self.linked()

    def test_member_county_must_match_survey_and_page_rule(self):
        url = "https://consortium.example/borrow"
        self.lib["county"] = "SANGAMON"
        self.add_link(url, "name", "Illinois Consortium\nSpringfield Public Library (Sangamon Co.)")
        with self.assertRaisesRegex(ValueError, "exact member"):
            self.linked()
        self.registry[url]["county_suffix"] = True
        self.assertTrue(self.linked())
        for field, value in (("county", "ADAMS"), ("name", "SPRINGFIELD LIBRARY")):
            with self.subTest(field=field):
                old = self.lib[field]
                self.lib[field] = value
                with self.assertRaises(ValueError):
                    self.linked()
                self.lib[field] = old

    def test_state_table_identifies_city_but_cannot_establish_vendor_membership(self):
        vendor = "https://consortium.example/members"
        program = "https://state.example/ebooks"
        self.add_link(vendor, "name", "Illinois Consortium\nSpringfield Public Library")
        self.add_link(program, "program", "Illinois Consortium", "state_library")
        self.registry[program]["membership_url"] = vendor
        table = dict(role="state_library", state="IL", heading="Illinois Parks", match="name_city",
                     table_section="Participating libraries", vendor_urls=[vendor])
        self.registry[self.url] = table
        self.proof.update(role="state_library", location="Springfield")
        body = ("Illinois Parks\nParticipating libraries\nLIBRARY\nCITY\n"
                "Springfield Public Library\nSpringfield")
        self.write(body)
        self.assertTrue(self.linked())
        for bad in (body + " Heights", body.replace("Public ", ""), body.replace("Illinois", "Ohio"),
                    body.replace("Participating libraries", "Nearby libraries")):
            self.write(bad)
            with self.assertRaisesRegex(ValueError, "exact library and city"):
                self.linked()
        self.write(body)
        table["vendor_urls"] = ["https://other.example/"]
        with self.assertRaisesRegex(ValueError, "approved state directory"):
            self.linked()
        table["vendor_urls"] = [vendor]
        path = self.folder / "partner-name.txt.gz"
        path.write_bytes(gzip.compress(b"Illinois Consortium\nShelbyville Public Library"))
        with self.assertRaisesRegex(ValueError, "exact member"):
            self.linked()
        self.meta["proofs"].pop(1)
        with self.assertRaisesRegex(ValueError, "matching program membership"):
            self.linked()

    def test_member_label_needs_both_local_and_partner_evidence(self):
        from scripts.identity import name_counts
        label = "Springfield Community Library"
        url = "https://state.example/parks"
        self.add_link(url, "name_city", "Illinois Consortium\n" + label + "\nSpringfield", "state_library")
        self.meta["proofs"][1]["member_name"] = label
        with self.assertRaisesRegex(ValueError, "local excerpt"):
            self.linked()
        self.write("Springfield Public Library, Springfield, IL\n" + label)
        self.assertTrue(self.linked())
        self.registry[url]["entry_type"] = "Library - Public"
        with self.assertRaisesRegex(ValueError, "exact alternate"):
            self.linked()
        del self.registry[url]["entry_type"]
        self.names = name_counts([self.lib, dict(self.lib, name=label)])
        with self.assertRaisesRegex(ValueError, "collides"):
            self.linked()
        self.names = name_counts([self.lib])
        path = self.folder / "partner-name_city.txt.gz"
        for row in (label + "\nElsewhere", "West " + label + "\nSpringfield"):
            path.write_bytes(gzip.compress(("Illinois Consortium\n" + row).encode()))
            with self.assertRaisesRegex(ValueError, "exact alternate"):
                self.linked()
        self.meta["proofs"][1]["member_name"] = "West " + label
        with self.assertRaisesRegex(ValueError, "changes system"):
            self.linked()

    def test_city_prefix_is_exact_and_opt_in(self):
        url = "https://consortium.example/names"
        self.add_link(url, "name", "Illinois Consortium\nSpringfield - Springfield Public Library")
        with self.assertRaisesRegex(ValueError, "exact member"):
            self.linked()
        self.registry[url]["city_prefix"] = True
        self.assertTrue(self.linked())
        path = self.folder / "partner-name.txt.gz"
        for row in ("Other - Springfield Public Library", "Springfield - Other Library"):
            path.write_bytes(gzip.compress(("Illinois Consortium\n" + row).encode()))
            with self.assertRaisesRegex(ValueError, "exact member"):
                self.linked()

    def test_joined_member_row_matches_both_columns(self):
        url = "https://parks.example/borrow"
        self.add_link(url, "joined_name_city", "Illinois Consortium\nSpringfield Public LibrarySpringfield")
        self.assertTrue(self.linked())
        path = self.folder / "partner-joined_name_city.txt.gz"
        for row in ("Springfield Public LibraryOther", "Other LibrarySpringfield",
                    "West Springfield Public LibrarySpringfield", "Springfield Public LibrarySpringfield South"):
            path.write_bytes(gzip.compress(("Illinois Consortium\n" + row).encode()))
            with self.assertRaisesRegex(ValueError, "exact library and town"):
                self.linked()

    def test_state_service_requires_both_state_and_local_citations(self):
        url = "https://state.example/read"
        quote = "Use a card to borrow statewide digital books."
        self.add_link(url, "statewide", "Illinois Consortium\n" + quote, "state_library")
        self.registry[url].update(service="Libby", type="ebooks_and_audiobooks", quote=quote)
        perk = dict(url=url, date_read="2025-04-10", quote=quote, additional_sources=[],
                    type="ebooks_and_audiobooks")
        self.record.update(card={}, perks=[perk])
        with self.assertRaisesRegex(ValueError, "local service citation"):
            self.linked()
        perk["additional_sources"].append(dict(url=self.url, quote="Borrow eBooks through Libby."))
        self.assertTrue(self.linked())
        perk["type"] = "newspapers_and_magazines"
        with self.assertRaisesRegex(ValueError, "different state program"):
            self.linked()
        perk["type"] = "ebooks_and_audiobooks"
        perk["additional_sources"][0]["url"] = "https://another.example/"
        with self.assertRaisesRegex(ValueError, "local service citation"):
            self.linked()
        perk["quote"] = "A different service."
        with self.assertRaisesRegex(ValueError, "different state program"):
            self.linked()

    def test_county_list_requires_an_intact_entry_and_named_provider(self):
        vendor = "https://consortium.example/member"
        self.lib.update(county="SANGAMON", name="SPRINGFIELD TOWNSHIP PUBLIC LIBRARY")
        self.add_link(vendor, "name", "Illinois Consortium\nSpringfield Township Public Library")
        self.registry[self.url] = dict(role="state_library", state="IL", match="state_counties",
                                       heading="Illinois libraries", vendor_urls=[vendor])
        self.proof.update(role="state_library", name="Springfield Twp Public Library", location="Springfield")
        self.record.update(card={}, perks=[dict(url=vendor)])
        body = ("Illinois libraries\nPublic Libraries in Sangamon County\n"
                "Springfield Twp Public Library, Springfield")
        self.write(body)
        self.assertTrue(self.linked())
        for old, new in [("Sangamon", "Other"), ("Illinois", "Indiana"), (", Springfield", ", Other"),
                         (", Springfield", "\nOther Library, Springfield"), ("Twp ", "")]:
            self.write(body.replace(old, new))
            with self.assertRaises(ValueError):
                self.linked()
        self.write(body)
        self.record["perks"][0]["url"] = self.url
        with self.assertRaisesRegex(ValueError, "cannot substantiate"):
            self.linked()
        self.record["perks"][0]["url"] = vendor
        (self.folder / "partner-name.txt.gz").write_bytes(gzip.compress(
            b"Illinois Consortium\nSpringfield Public Library"))
        with self.assertRaisesRegex(ValueError, "exact member"):
            self.linked()

    def test_government_office_needs_correct_county_address_and_vendor(self):
        vendor = "https://consortium.example/member"
        self.lib["county"] = "SANGAMON"
        self.add_link(vendor, "name", "Illinois Consortium\nSpringfield Public Library")
        self.registry[self.url] = dict(role="directory", state="IL", match="county_offices",
                                       heading="Libraries | Sangamon County", vendor_urls=[vendor])
        self.proof.update(role="directory", location="Springfield, IL. 62701")
        self.record.update(card={}, perks=[dict(url=vendor)])
        body = ("Libraries | Sangamon County\nSpringfield Public Library\n"
                "12 Main Street\nSpringfield, IL. 62701")
        self.write(body)
        self.assertTrue(self.linked())
        for old, new in [("12 Main", "112 Main"), ("Street", "Lane"), ("62701", "62702"),
                         ("Springfield, IL", "Springfield, MA"), ("Public Library", "Branch")]:
            self.write(body.replace(old, new))
            with self.assertRaises(ValueError):
                self.linked()
        self.write(body)
        self.lib["county"] = "CLARK"
        with self.assertRaisesRegex(ValueError, "county office"):
            self.linked()
        self.lib["county"] = "SANGAMON"
        self.meta["proofs"].pop()
        with self.assertRaisesRegex(ValueError, "missing corroborating vendor"):
            self.linked()

    def test_main_office_needs_matching_address_and_provider(self):
        vendor = "https://consortium.example/members"
        program = "https://state.example/collection"
        self.lib["county"] = "SANGAMON"
        self.add_link(vendor, "name", "Illinois Consortium\nSpringfield Public Library")
        self.add_link(program, "program", "Illinois Consortium", "state_library")
        self.registry[program]["membership_url"] = vendor
        self.registry[self.url] = dict(role="state_library", state="IL", match="state_offices",
                                       heading="Illinois offices", vendor_urls=[vendor])
        self.proof.update(role="state_library", location="Springfield, IL 62701-0001")
        body = ("Illinois offices\nSangamon County, Main Office\nSpringfield Public Library\n"
                "12 Main Street, P.O. Box 247\nSpringfield, IL 62701-0001")
        self.record.update(card={}, perks=[dict(url=program)])
        self.write(body)
        self.assertTrue(self.linked())
        for original, replacement in [("Sangamon", "Clark"), ("Main Office", "Branch"),
                                      ("12 Main Street", "12 Main Avenue"), ("12 Main Street, ", ""),
                                      ("Springfield Public", "Other Public")]:
            self.write(body.replace(original, replacement))
            with self.assertRaises(ValueError):
                self.linked()
        self.write(body)
        self.record["perks"][0]["url"] = self.url
        with self.assertRaisesRegex(ValueError, "cannot substantiate"):
            self.linked()
        self.record["perks"][0]["url"] = program
        self.meta["proofs"].pop(1)
        with self.assertRaisesRegex(ValueError, "missing corroborating vendor"):
            self.linked()

    def test_delivery_directory_requires_its_section_and_the_survey_office(self):
        self.lib["county"] = "SANGAMON"
        vendor = "https://consortium.example/list"
        self.add_link(vendor, "name", "Illinois Consortium\nSpringfield Public Library")
        self.registry[self.url] = dict(role="state_library", state="IL", match="state_offices",
                                       heading="Illinois delivery", office_section="Participating Libraries",
                                       vendor_urls=[vendor])
        self.proof.update(role="state_library", location="Springfield, IL 62701")
        self.record.update(card={}, perks=[dict(url=vendor)])
        body = ("Illinois delivery\nParticipating Libraries\nSpringfield Public Library\n"
                "12 Main St\nSpringfield, IL 62701")
        self.write(body)
        self.assertTrue(self.linked())
        for old, new in [("Participating Libraries", "Former Participants"), ("12 Main", "13 Main")]:
            self.write(body.replace(old, new))
            with self.assertRaises(ValueError):
                self.linked()

    def test_office_alias_must_be_the_same_member(self):
        vendor = "https://consortium.example/list"
        self.lib["county"] = "SANGAMON"
        self.add_link(vendor, "name", "Illinois Consortium\nLincoln Library")
        self.registry[self.url] = dict(role="state_library", state="IL", match="state_offices",
                                       heading="Illinois offices", vendor_urls=[vendor])
        self.proof.update(role="state_library", name="Lincoln Library - Main Library",
                          location="Springfield, IL 62701")
        self.write("Illinois offices\nSangamon County, Main Office\nLincoln Library - Main Library\n"
                   "12 Main Street\nSpringfield, IL 62701")
        self.record.update(card={}, perks=[dict(url=vendor)])
        office = dict(address="12 MAIN STREET", zip="62701")
        aliases = {self.lib["id"]: dict(name=self.proof["name"], url=self.url, **office)}
        def check():
            return check_identity(self.lib, self.record, self.meta, self.folder, rules=self.registry,
                                  names=self.names, office=office, aliases=aliases)
        self.assertTrue(check())
        aliases["IL0100"] = aliases[self.lib["id"]]
        with self.assertRaisesRegex(ValueError, "unique registered office"):
            check()
        del aliases["IL0100"]
        (self.folder / "partner-name.txt.gz").write_bytes(gzip.compress(b"Illinois Consortium\nOther Library"))
        with self.assertRaisesRegex(ValueError, "unique registered office"):
            check()

    def test_survey_directory_cannot_replace_state_or_provider(self):
        state = "https://state.example/systems"
        vendor = "https://consortium.example/members"
        listing = "Illinois Consortium\nSpringfield Public Library"
        self.add_link(state, "name", listing, "state_library")
        self.add_link(vendor, "name", listing)
        # Both lists are name matches, but they must be separate snapshots.
        self.record["pages_read"][1]["snapshot"] = "state.txt.gz"
        self.meta["proofs"][1]["snapshot"] = "state.txt.gz"
        (self.folder / "state.txt.gz").write_bytes(gzip.compress(listing.encode()))
        self.registry[self.url] = dict(role="directory", state="IL", match="survey_directory",
                                       heading="Illinois systems", state_url=state, vendor_urls=[vendor])
        self.proof.update(role="directory", location="Springfield IL 62701")
        body = ("Illinois systems\nLIBRARY SYSTEM · IL0001\nSpringfield Public Library\n"
                "Central library · IL\nSpringfield Public Library\n12 Main St\nSpringfield IL 62701")
        self.write(body)
        self.record.update(card={}, perks=[dict(url=vendor)])
        self.assertTrue(self.linked())
        self.registry[state]["role"] = self.meta["proofs"][1]["role"] = "association"
        self.assertTrue(self.linked())
        self.record["perks"][0]["url"] = state
        with self.assertRaisesRegex(ValueError, "cannot substantiate"):
            self.linked()
        self.record["perks"][0]["url"] = vendor
        self.registry[state]["role"] = self.meta["proofs"][1]["role"] = "state_library"
        branch = body.replace("Central library", "Branch library")
        self.write(branch)
        self.assertTrue(self.linked())
        for label in (branch, body):
            for before, after in (("12 Main St", "13 Main St"), ("12 Main St", "12 Main Ave"),
                                  ("62701", "62702")):
                self.write(label.replace(before, after))
                if before == "62701":
                    self.proof["location"] = "Springfield IL 62702"
                with self.assertRaisesRegex(ValueError, "office address"):
                    self.linked()
                self.proof["location"] = "Springfield IL 62701"
        self.write(body)
        vendors = self.registry[self.url]["vendor_urls"]
        vendors.insert(0, "https://other.example/members")
        self.assertTrue(self.linked())
        vendors.remove(vendor)
        with self.assertRaisesRegex(ValueError, "missing corroborating"):
            self.linked()
        vendors.append(vendor)
        for before, replacement in (("IL0001", "IL0002"), ("Springfield IL", "Decatur IL"),
                                    ("Central library", "Branch"), ("Public Library", "District")):
            self.write(body.replace(before, replacement))
            with self.assertRaisesRegex(ValueError, "matching system"):
                self.linked()
        self.write(body)
        for url in (self.url, state):
            self.record["perks"][0]["url"] = url
            with self.assertRaisesRegex(ValueError, "cannot substantiate"):
                self.linked()
        self.record["perks"][0]["url"] = vendor
        for ix in (1, 2):
            proof = self.meta["proofs"].pop(ix)
            with self.assertRaisesRegex(ValueError, "missing corroborating"):
                self.linked()
            self.meta["proofs"].insert(ix, proof)

    def test_state_member_row_is_limited_to_one_named_program(self):
        directory = "https://state.example/members"
        program = "https://state.example/loans"
        self.add_link(program, "program", "Illinois Consortium", "state_library")
        self.registry[program]["membership_url"] = directory
        self.registry[directory] = dict(state="IL", role="state_library", match="state_members",
                                        heading="Illinois Library", section="Public Libraries")
        self.record["pages_read"][0]["url"] = directory
        self.proof.update(role="state_library", url=directory, location="Springfield", sources=[directory])
        self.meta["proofs"][1]["linked_to"] = directory
        body = "Illinois Library\nPublic Libraries\nSpringfield Public Library, Springfield"
        self.write(body)
        self.assertTrue(self.linked())
        for bad in ("Indiana Library", "Other Libraries", "Springfield Public Library, Other",
                    "West Springfield Public Library, Springfield"):
            lines = body.splitlines()
            lines[0 if bad == "Indiana Library" else 1 if bad == "Other Libraries" else 2] = bad
            self.write("\n".join(lines))
            with self.assertRaisesRegex(ValueError, "complete member row"):
                self.linked()
        self.write(body)
        self.meta["proofs"][1]["linked_to"] = self.url
        with self.assertRaisesRegex(ValueError, "direct state membership"):
            self.linked()
        self.meta["proofs"][1]["linked_to"] = directory
        self.proof["sources"].append("https://state.example/other")
        with self.assertRaisesRegex(ValueError, "only proves"):
            self.linked()

    def test_program_needs_the_right_membership(self):
        url = "https://state.example/collection"
        member = "https://consortium.example/members"
        self.add_link(url, "program", "Illinois Consortium", "state_library")
        self.registry[url]["membership_url"] = member
        with self.assertRaisesRegex(ValueError, "program membership"):
            self.linked()
        self.add_link(member, "name_city", "Illinois Consortium\nSpringfield Public Library\nSpringfield")
        self.assertTrue(self.linked())
        self.meta["proofs"][1]["linked_to"] = member
        with self.assertRaisesRegex(ValueError, "direct local identity"):
            self.linked()

    def test_other_city_and_partial_names_fail(self):
        url = "https://state.example/parks"
        self.add_link(url, "name_city", "Illinois Consortium\nSpringfield Public Library\nOther City")
        with self.assertRaisesRegex(ValueError, "no exact member"):
            self.linked()
        file = self.folder / "partner-name_city.txt.gz"
        file.write_bytes(gzip.compress(b"Illinois Consortium\nWest Springfield Public Library\nSpringfield"))
        with self.assertRaisesRegex(ValueError, "no exact member"):
            self.linked()
        self.meta["proofs"][1]["sources"].append("https://state.example/other")
        with self.assertRaisesRegex(ValueError, "only the registered page"):
            self.linked()

    def test_alias_requires_full_address_at_the_reviewed_url(self):
        name = "Springfield Central Public Library"
        self.proof["name"] = name
        aliases = {"IL0001": dict(name=name, address="12 Main Street", zip="62701", url=self.url)}
        self.write(name + "\n12 Main Street\nSpringfield, IL 62701")
        self.assertTrue(check_identity(self.lib, self.record, self.meta, self.folder, aliases=aliases))
        self.write(name + "\n13 Main Street\nSpringfield, IL 62701")
        with self.assertRaisesRegex(ValueError, "address and ZIP"):
            check_identity(self.lib, self.record, self.meta, self.folder, aliases=aliases)
        aliases["IL0001"]["url"] = "https://other.example/"
        with self.assertRaisesRegex(ValueError, "name differs"):
            check_identity(self.lib, self.record, self.meta, self.folder, aliases=aliases)

    def test_survey_address_variants(self):
        from scripts.identity import check_alias
        self.proof["name"] = "Springfield Central Library"
        samples = [
            ("15131 HIGHWAY 119", "15131 Hwy 119", "15131 Hwy 118"),
            ("71-100 HIGHWAY 111", "71-100 HWY111", "100 HWY111"),
            ("211 W. FIRST ST.", "211 W 1st Street", "211 E 1st Street"),
            ("200 W FULTON AVE", "200 W. Fulton Ave. POB 8", "200 E Fulton Avenue POB 8"),
            ("ONE SOUTH TENTH STREET", "1 S. 10th St", "11 S. 10th St"),
            ("1455 PINION ST", "1455 Pinion St /PO Box 127", "PO Box 127"),
            ("470 DEKORTE DRIVE", "470 Dekorte Dr", "470 Dekorte Road"),
            ("100 9TH STREET N.W.", "100 Ninth Street NW", "100 Ninth Street NE"),
            ("80 12TH STREET", "80 12th Street (on Hwy 98)", "80 12th Street Annex"),
            ("100 MAIN ST", "100 Main St", "71-100 Main St"),
            ("100 MAIN ST", "100 Main St", "100 Main St S"),
        ]
        for survey, good, bad in samples:
            alias = dict(name=self.proof["name"], url=self.url, address=survey, zip="62701")
            for street, zipcode in [(good, "62701-1234"), (bad, "62701"), (good, "62702")]:
                with self.subTest(survey=survey, street=street, zipcode=zipcode):
                    body = f"Springfield Central Library\n{street}\nSpringfield, IL {zipcode}"
                    args = (self.proof, self.lib, body, {"IL0001": alias})
                    if street == good and zipcode.startswith("62701"):
                        check_alias(*args)
                    else:
                        with self.assertRaisesRegex(ValueError, "address and ZIP"):
                            check_alias(*args)

    def test_cross_library_queries_on_shared_host(self):
        url = "https://libs.ne.gov/?LibID=IL0001"
        self.proof["url"] = self.record["pages_read"][0]["url"] = url
        self.proof["sources"] = [url]
        self.assertTrue(self.check())
        for query in ("LibID=NE0020", "City=Other", "LibID=IL0001&LibID=NE0020"):
            self.proof["sources"] = [url, "https://libs.ne.gov/Policies.asp?" + query]
            with self.assertRaisesRegex(ValueError, "shared Nebraska host"):
                self.check()

    def test_geographic_accent_preserved(self):
        self.lib.update(name="TUZZY CONSORTIUM LIBRARY", city="UTQIAGVIK", state="AK")
        self.proof.update(name="Tuzzy Consortium Library", location="Utqiaġvik, AK")
        self.write("Tuzzy Consortium Library\nUtqiaġvik, AK 99723")
        self.assertTrue(self.check())
        self.proof["location"] = "Utqiagvik, AK"
        with self.assertRaisesRegex(ValueError, "absent"):
            self.check()

    def test_official_directory_links_only_public_members(self):
        base = "https://state.example/details?id="
        direct = base + "91"
        self.proof.update(role="state_library", url=direct, sources=[direct])
        self.record["pages_read"][0]["url"] = direct
        url = "https://state.example/members"
        text = "Illinois Consortium\nSpringfield Public Library\nSpringfield\nLibrary - Public"
        self.add_link(url, "name_city", text, "state_library")
        self.meta["proofs"][1]["linked_to"] = direct
        with self.assertRaisesRegex(ValueError, "approved state directory"):
            self.linked()
        self.registry[url].update(directory_prefix=base, entry_type="Library - Public")
        self.assertTrue(self.linked())
        f = self.folder / "partner-name_city.txt.gz"
        for kind in ("Branch", "Academic"):
            f.write_bytes(gzip.compress(text.replace("Library - Public", "Library - " + kind).encode()))
            with self.assertRaisesRegex(ValueError, "no exact member"):
                self.linked()
        f.write_bytes(gzip.compress(text.encode()))
        self.proof["role"] = "vendor"
        with self.assertRaisesRegex(ValueError, "approved state directory"):
            self.linked()

    def test_only_exact_logged_withdrawal_can_reopen_a_verified_record(self):
        url = "https://vendor.example/members"
        self.add_link(url, "name", "Illinois Consortium\nSpringfield Public Library")
        self.assertTrue(self.linked())
        pending = [self.url, url]
        self.meta.update(proofs=[], unresolved=pending)
        key = self.lib["id"]
        permit = digest([key, digest(self.record), [self.url], sorted(pending)])

        def reopen(withdrawn, permitted=(permit,)):
            return check_identity(self.lib, self.record, self.meta, self.folder,
                                  withdrawn=withdrawn, permitted=permitted)

        logged = {(key, self.url)}
        self.assertFalse(reopen(logged))
        for wrong in (set(), {("IL0002", self.url)}, {(key, url)}):
            with self.assertRaisesRegex(ValueError, "unverified"):
                reopen(wrong)
        with self.assertRaisesRegex(ValueError, "unverified"):
            reopen(logged, ())
        self.record["perks"][0]["name"] = "Other pass"
        with self.assertRaisesRegex(ValueError, "unverified"):
            reopen(logged)

    def test_corrections_separate_location_and_library_errors(self):
        from scripts.validate import check_corrections
        change = dict(id=self.lib["id"], kind="location_evidence", source=self.url,
                      reason="Place name appears in a title.", removed=0, recited=0)
        result = check_corrections([change], {self.lib["id"]})
        self.assertEqual(result, {(self.lib["id"], self.url)})
        for rows in ([change, change], [dict(change, removed=-1)], [dict(change, recited=True)],
                     [dict(change, kind="guess")], [dict(change, id="ZZ0000")]):
            with self.assertRaises(ValueError):
                check_corrections(rows, {self.lib["id"]})
