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

    def test_card_evidence_counts_by_page_and_date(self):
        import json
        from scripts.progress import counts

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in ("shards", "data", "perks/AK"):
                (root / name).mkdir(parents=True)
            for i in range(1, 7):
                (root / f"shards/shard-{i}.txt").write_text("AK" if i == 2 else "")
            (root / "data/libraries.json").write_text('[{"id":"AK0001","state":"AK"}]')
            first = dict(url="https://library.example/", date_read="2025-02-28")
            second = dict(first, date_read="2025-03-01")
            record = dict(status="nothing_found", perks=[],
                          card=dict(residents=first, statewide=second, reciprocal="unknown"),
                          pages_read=[dict(first, snapshot="page.txt.gz"), dict(second, snapshot=None)])
            (root / "perks/AK/AK0001.json").write_text(json.dumps(record))
            self.assertEqual(counts(root)[5:8], (2, 1, 0))

    def test_flagged_read_and_retry_schedule(self):
        import json
        from scripts.progress import counts, follow_up

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in ("shards", "data/reviews", "perks/AK"):
                (root / name).mkdir(parents=True)
            for i in range(1, 7):
                (root / f"shards/shard-{i}.txt").write_text("AK" if i == 2 else "")
            (root / "data/libraries.json").write_text('[{"id":"AK0001","state":"AK"}]')
            source = dict(url="https://library.example/", date_read="2025-02-28")
            record = dict(status="nothing_found", card={}, pages_read=[source], perks=[])
            (root / "perks/AK/AK0001.json").write_text(json.dumps(record))
            self.assertEqual(counts(root)[2][2], 1)
            identities = root / "data/identities/AK"
            identities.mkdir(parents=True)
            identity = identities / "AK0001.json"
            identity.write_text(json.dumps(dict(unresolved=[source["url"]], proofs=[])))
            self.assertEqual(counts(root)[2][2], 0)
            self.assertEqual(counts(root)[-1], [("AK0001", "nothing_found")])
            identity.write_text(json.dumps(dict(unresolved=[], proofs=[{"role": "library"}])))
            self.assertEqual(counts(root)[2][2], 1)
            # A directory page is insufficient if robots excluded the library.
            (root / "perks/AK/AK0001.json").write_text(
                json.dumps(dict(record, status="blocked_by_robots")))
            self.assertEqual(counts(root)[2][2], 0)
            self.assertEqual(counts(root)[-1], [("AK0001", "blocked_by_robots")])
            (root / "perks/AK/AK0001.json").write_text(json.dumps(record))
            review = dict(**source, status="nothing_found", details="Title only", retries=[])
            path = root / "data/reviews/AK0001.json"
            path.write_text(json.dumps(review))
            self.assertEqual(counts(root)[2][2], 0)
            self.assertEqual(counts(root)[-1], [("AK0001", "nothing_found")])
            # An official partner may confirm a perk while the local site
            # still serves navigation only. Keep the local read pending.
            record.update(status="done", perks=[{"name": "Partner benefit"}])
            (root / "perks/AK/AK0001.json").write_text(json.dumps(record))
            review.update(status="done")
            path.write_text(json.dumps(review))
            self.assertEqual(counts(root)[2][2], 0)
            self.assertEqual(counts(root)[-1], [("AK0001", "done")])
            self.assertIn("substantive read pending", follow_up(root, "AK0001", "done"))
            review.update(local_status="blocked_by_robots")
            path.write_text(json.dumps(review))
            self.assertEqual(counts(root)[-1], [("AK0001", "done")])
            self.assertIn("blocked by robots", follow_up(root, "AK0001", "done"))
            review.update(local_status="no_website")
            path.write_text(json.dumps(review))
            self.assertEqual(counts(root)[2][2], 0)
            self.assertEqual(counts(root)[-1], [])
            with self.assertRaisesRegex(ValueError, "local_status"):
                check_review(dict(review, local_status="done"), "done")
            with self.assertRaisesRegex(ValueError, "local_status"):
                check_review(dict(review, status="site_unreachable"), "site_unreachable")
            review.update(local_status="site_unreachable", details="Connection failed")
            path.write_text(json.dumps(review))
            self.assertEqual(counts(root)[-1], [("AK0001", "site_unreachable")])
            self.assertIn("2025-03-01", follow_up(root, "AK0001", "done"))
            retry = dict(**source, details="Still down")
            with self.assertRaises(ValueError):
                check_review(dict(review, retries=[retry]), "done")
            review["retries"].append(dict(retry, date_read="2025-03-01"))
            path.write_text(json.dumps(review))
            self.assertEqual(counts(root)[-1], [("AK0001", "site_unreachable")])
            self.assertIn("2025-03-02", follow_up(root, "AK0001", "site_unreachable"))
            review["retries"].append(dict(retry, date_read="2025-03-02"))
            path.write_text(json.dumps(review))
            self.assertEqual(counts(root)[-1], [])
            self.assertEqual(counts(root)[2][2], 0)
            with self.assertRaises(ValueError):
                check_review(dict(review, local_status="blocked_by_robots"), "done")
            review["retries"].clear()
            del review["local_status"]
            review.update(status="site_unreachable", details="Connection failed")
            path.write_text(json.dumps(review))
            self.assertIn("2025-03-01", follow_up(root, "AK0001", "site_unreachable"))
