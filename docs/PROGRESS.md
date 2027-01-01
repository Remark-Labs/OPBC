# Checkpoint 1 progress

Data as of **2027-01-01 UTC**. Checkpoint open. Counts reflect this repository snapshot only.
Run `python3 scripts/progress.py` on the latest main to recount without changing files.
The coordinator uses `--write` to refresh this report and the README together.

| Condition | Done | Remaining | Blocker or detail |
| --- | ---: | ---: | --- |
| 1. Final library statuses | 650 | 8,599 | Missing files: 8,589. Provisional outages: 10. |
| 2. Site coverage | 554 | 8,695 | 8,589 missing and 106 access reviews open. Outstanding retry days: 20. |
| 3. Perk evidence | 8,625 perks checked | 8,589 systems and 152 state topics to review | Final perk count unknown until collection ends. See evidence checks below. |
| 4. Card fields | 660 systems | 8,589 systems | 903 quoted answers, 903 checked against archived text. 307 records have all six answers unknown. |
| 5. State and DC records | 13 | 38 | Files: 13. Topics reviewed: 52/204. Supported benefits: 106. |
| 6. Accuracy audits | 0 precision, 0 recall | 100 precision, 30 recall | Awaiting a complete sampling frame and independent reviews. |
| 7. README | 2 fields | 2 fields | Counts and as-of date computed. Both measured figures pending. |

## Library records by shard

| Shard | Assigned | Files | Read | Missing files |
| --- | ---: | ---: | ---: | ---: |
| 1 | 1,548 | 100 | 94 | 1,448 |
| 2 | 1,536 | 125 | 101 | 1,411 |
| 3 | 1,536 | 125 | 105 | 1,411 |
| 4 | 1,549 | 85 | 73 | 1,464 |
| 5 | 1,537 | 125 | 82 | 1,412 |
| 6 | 1,543 | 100 | 86 | 1,443 |
| **All** | 9,249 | 660 | 541 | 8,589 |

`blocked_by_robots` 59 · `done` 539 · `no_website` 21 · `nothing_found` 31 · `site_unreachable` 10

## Evidence checks

The offline validator checks source URLs and dates. It matches all perk quotes
and archived card quotes to saved text after normalizing whitespace. A match cannot establish that a claim
is true. [Independent audits](ACCURACY.md) test meaning and missed benefits separately.
A read requires a content page. Flagged title-only or navigation-only visits stay unread.
A missing website, blocked visit or outage
requires individual site review. Outages also remain provisional for condition 1 until
two later, distinct UTC retry days are documented.

## Coordinator follow-up

- AK0001 — `site_unreachable` — 0/2 retry days, next eligible 2027-01-02 UTC ([review](../data/reviews/AK0001.json))
- AK0007 — `nothing_found` — substantive read pending ([review](../data/reviews/AK0007.json))
- AK0014 — `no_website`
- AK0064 — `blocked_by_robots`
- AK0068 — `site_unreachable` — 0/2 retry days, next eligible 2027-01-02 UTC ([review](../data/reviews/AK0068.json))
- AK0070 — `nothing_found` — substantive read pending ([review](../data/reviews/AK0070.json))
- AK0072 — `nothing_found` — substantive read pending ([review](../data/reviews/AK0072.json))
- AK0080 — `nothing_found` — substantive read pending ([review](../data/reviews/AK0080.json))
- AK0103 — `nothing_found` — substantive read pending ([review](../data/reviews/AK0103.json))
- AK0139 — `no_website`
- AK0140 — `no_website`
- AK0142 — `nothing_found` — substantive read pending ([review](../data/reviews/AK0142.json))
- AR0002 — `blocked_by_robots`
- AR0010 — `site_unreachable` — 0/2 retry days, next eligible 2027-01-02 UTC ([review](../data/reviews/AR0010.json))
- AR0011 — `blocked_by_robots`
- AR0014 — `blocked_by_robots`
- AR0039 — `blocked_by_robots`
- AR0043 — `site_unreachable` — 0/2 retry days, next eligible 2027-01-02 UTC ([review](../data/reviews/AR0043.json))
- AR0044 — `blocked_by_robots`
- AR0081 — `site_unreachable` — 0/2 retry days, next eligible 2027-01-02 UTC ([review](../data/reviews/AR0081.json))
- AZ0027 — `nothing_found` — substantive read pending ([review](../data/reviews/AZ0027.json))
- AZ0086 — `site_unreachable` — 0/2 retry days, next eligible 2027-01-02 UTC ([review](../data/reviews/AZ0086.json))
- AZ0088 — `site_unreachable` — 0/2 retry days, next eligible 2027-01-02 UTC ([review](../data/reviews/AZ0088.json))
- AZ0106 — `blocked_by_robots`
- AZ0122 — `nothing_found` — substantive read pending ([review](../data/reviews/AZ0122.json))
- AZ0124 — `done` — substantive read pending ([review](../data/reviews/AZ0124.json))
- AZ0137 — `nothing_found` — substantive read pending ([review](../data/reviews/AZ0137.json))
- AZ0141 — `nothing_found` — substantive read pending ([review](../data/reviews/AZ0141.json))
- AZ0160 — `done` — substantive read pending ([review](../data/reviews/AZ0160.json))
- AZ0162 — `done` — substantive read pending ([review](../data/reviews/AZ0162.json))
- AZ0163 — `done` — substantive read pending ([review](../data/reviews/AZ0163.json))
- AZ0164 — `done` — substantive read pending ([review](../data/reviews/AZ0164.json))
- AZ0173 — `nothing_found` — substantive read pending ([review](../data/reviews/AZ0173.json))
- AZ0174 — `nothing_found` — substantive read pending ([review](../data/reviews/AZ0174.json))
- CO0012 — `blocked_by_robots`
- CO0015 — `blocked_by_robots`
- CO0020 — `blocked_by_robots`
- CO0040 — `blocked_by_robots`
- CO0042 — `blocked_by_robots`
- CO0053 — `blocked_by_robots`
- CO0056 — `blocked_by_robots`
- CO0058 — `blocked_by_robots`
- CO0061 — `nothing_found` — substantive read pending ([review](../data/reviews/CO0061.json))
- CO0070 — `blocked_by_robots`
- CO0071 — `blocked_by_robots`
- CO0088 — `blocked_by_robots`
- CO0090 — `blocked_by_robots`
- CO0095 — `blocked_by_robots`
- CO0100 — `no_website`
- CO0107 — `blocked_by_robots`
- CO0109 — `blocked_by_robots`
- CO0114 — `blocked_by_robots`
- CO0119 — `blocked_by_robots`
- CO0132 — `blocked_by_robots`
- CO0141 — `blocked_by_robots`
- CO9023 — `blocked_by_robots`
- CT0010 — `nothing_found` — substantive read pending ([review](../data/reviews/CT0010.json))
- CT0022 — `blocked_by_robots`
- CT0082 — `site_unreachable` — 0/2 retry days, next eligible 2027-01-02 UTC ([review](../data/reviews/CT0082.json))
- CT0107 — `site_unreachable` — 0/2 retry days, next eligible 2027-01-02 UTC ([review](../data/reviews/CT0107.json))
- GA0002 — `blocked_by_robots`
- GA0004 — `blocked_by_robots`
- GA0005 — `blocked_by_robots`
- GA0006 — `blocked_by_robots`
- GA0012 — `blocked_by_robots`
- GA0014 — `blocked_by_robots`
- GA0015 — `blocked_by_robots`
- GA0016 — `blocked_by_robots`
- GA0019 — `blocked_by_robots`
- GA0020 — `blocked_by_robots`
- GA0021 — `blocked_by_robots`
- GA0023 — `blocked_by_robots`
- GA0027 — `blocked_by_robots`
- GA0029 — `blocked_by_robots`
- GA0030 — `blocked_by_robots`
- GA0032 — `blocked_by_robots`
- GA0033 — `blocked_by_robots`
- GA0036 — `blocked_by_robots`
- GA0042 — `blocked_by_robots`
- GA0044 — `blocked_by_robots`
- GA0045 — `blocked_by_robots`
- GA0046 — `blocked_by_robots`
- GA0048 — `blocked_by_robots`
- GA0049 — `blocked_by_robots`
- GA0052 — `blocked_by_robots`
- GA0053 — `blocked_by_robots`
- GA0054 — `blocked_by_robots`
- GA0060 — `blocked_by_robots`
- GA0063 — `blocked_by_robots`
- GA0065 — `blocked_by_robots`
- GA0066 — `site_unreachable` — 0/2 retry days, next eligible 2027-01-02 UTC ([review](../data/reviews/GA0066.json))
- GA0067 — `blocked_by_robots`
- ID0012 — `nothing_found` — substantive read pending ([review](../data/reviews/ID0012.json))
- MO0016 — `no_website`
- SD0059 — `done` — substantive read pending ([review](../data/reviews/SD0059.json))
- SD0067 — `done` — substantive read pending ([review](../data/reviews/SD0067.json))
- SD0068 — `done` — substantive read pending ([review](../data/reviews/SD0068.json))
- SD0078 — `done` — substantive read pending ([review](../data/reviews/SD0078.json))
- SD0081 — `done` — substantive read pending ([review](../data/reviews/SD0081.json))
- SD0095 — `done` — substantive read pending ([review](../data/reviews/SD0095.json))
- SD0103 — `done` — substantive read pending ([review](../data/reviews/SD0103.json))
- SD0109 — `done` — substantive read pending ([review](../data/reviews/SD0109.json))
- SD0118 — `done` — substantive read pending ([review](../data/reviews/SD0118.json))
- SD0136 — `done` — substantive read pending ([review](../data/reviews/SD0136.json))
- SD0137 — `done` — substantive read pending ([review](../data/reviews/SD0137.json))
- SD0154 — `nothing_found` — substantive read pending ([review](../data/reviews/SD0154.json))
