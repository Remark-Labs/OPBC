import unittest

from scripts.robots import review


URL = "https://example.org/cards"


class RobotsTests(unittest.TestCase):
    def test_later_wildcard_denies_even_with_search_engine_exception(self):
        rules = """User-agent: *
Disallow: /admin/
User-agent: *
Disallow: /
User-agent: Googlebot
Allow: /
"""
        self.assertFalse(review(rules, URL).allowed)

    def test_repeated_specific_group_and_strictest_wait(self):
        rules = """User-agent: OPBCResearch
Disallow: /first
Crawl-delay: 5
User-agent: Another
User-agent: opbcresearch
Disallow: /last
Crawl-delay: 12.5
User-agent: *
Request-rate: 2/30
"""
        for suffix in ("first", "last"):
            self.assertFalse(review(rules, "https://example.org/" + suffix).allowed)
        self.assertEqual(review(rules, URL).delay, 15)
        self.assertEqual(review(rules, URL, ("OPBCResearch",)).delay, 12.5)

    def test_delay_before_first_agent(self):
        self.assertEqual(review("Crawl-delay: 25\nUser-agent: *\nAllow: /", URL).delay, 25)

    def test_wildcards_query_and_end_anchor(self):
        rules = "User-agent: *\nDisallow: /*?*page=4$\nDisallow: /cards/*/private"
        self.assertFalse(review(rules, URL + "?a=1&page=4").allowed)
        self.assertTrue(review(rules, URL + "?page=43").allowed)
        self.assertFalse(review(rules, URL + "/test/%70rivate").allowed)
        self.assertTrue(review(rules, URL + "/test/public").allowed)

    def test_more_specific_allow_and_conservative_tie(self):
        rules = "User-agent: *\nDisallow: /\nAllow: /cards\n"
        self.assertTrue(review(rules, URL).allowed)
        self.assertFalse(review(rules + "Disallow: /cards", URL).allowed)
        self.assertFalse(review("User-agent: *\nDisallow: *", URL).allowed)

    def test_agent_restrictions_and_invalid_response(self):
        self.assertFalse(review("User-agent: ChatGPT-User\nDisallow: /", URL).allowed)
        self.assertFalse(review("User-agent: *\nContent-signal: ai-input = no", URL).allowed)
        self.assertFalse(review("<html>Access denied</html>", URL).allowed)
        self.assertTrue(review("User-agent: *\nDisallow: # empty", URL).allowed)
