import gzip
import tempfile
import unittest
from pathlib import Path

from scripts.validate import TOPICS, check_review, check_state


class CoordinatorTests(unittest.TestCase):
    def test_retries(self):
        failure = dict(url="https://library.example/", details="DNS failure", date_read="2025-01-01")
        review = dict(**failure, status="site_unreachable", retries=[])
        self.assertFalse(check_review(review, review["status"]))
        review["retries"].append(dict(failure, date_read="2025-01-02"))
        self.assertFalse(check_review(review, review["status"]))
        review["retries"].append(dict(failure, date_read="2025-01-02"))
        with self.assertRaises(ValueError):
            check_review(review, review["status"])
        review["retries"][1]["date_read"] = "2025-01-03"
        self.assertTrue(check_review(review, review["status"]))

    def test_partial_state_requires_matching_evidence(self):
        source = dict(url="https://library.example/parks", date_read="2025-01-01")
        quote = "Residents may borrow a pass."
        perk = dict(**source, type="park_passes", name="Park pass", details="Loan",
                    topic="park_passes", scope="Statewide", limits="unknown",
                    restrictions="Residents", quote=quote)
        coverage = dict.fromkeys(TOPICS, "pending")
        record = dict(coverage=coverage, perks=[perk],
                      pages_read=[dict(**source, snapshot="pass.txt.gz")])
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "pass.txt.gz").write_bytes(gzip.compress(quote.encode()))
            with self.assertRaises(ValueError):
                check_state(record, folder)
            coverage["park_passes"] = "documented"
            check_state(record, folder)
            perk["quote"] = "Made up."
            with self.assertRaises(ValueError):
                check_state(record, folder)
