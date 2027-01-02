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
