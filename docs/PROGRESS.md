# Checkpoint 1 progress

Data as of **2027-01-01 UTC**. Checkpoint open. Counts reflect this repository snapshot only.
Run `python3 scripts/progress.py` on the latest main to recount without changing files.
The coordinator uses `--write` to refresh this report and the README together.

| Condition | Done | Remaining | Blocker or detail |
| --- | ---: | ---: | --- |
| 1. Final library statuses | 256 | 8,993 | Missing files: 8,987. Provisional outages: 6. |
| 2. Site coverage | 216 | 9,033 | 8,987 missing and 46 access reviews open. Outstanding retry days: 12. |
| 3. Perk evidence | 2,009 perks checked | 8,987 systems and 168 state topics to review | Final perk count unknown until collection ends. See evidence checks below. |
| 4. Card fields | 262 systems | 8,987 systems | 297 quoted answers. 137 records have all six answers unknown. |
| 5. State and DC records | 9 | 42 | Files: 9. Topics reviewed: 36/204. Supported benefits: 42. |
| 6. Accuracy audits | 0 precision, 0 recall | 100 precision, 30 recall | Awaiting a complete sampling frame and independent reviews. |
| 7. README | 2 fields | 2 fields | Counts and as-of date computed. Both measured figures pending. |

## Library records by shard

| Shard | Assigned | Files | Read | Missing files |
| --- | ---: | ---: | ---: | ---: |
| 1 | 1,548 | 50 | 46 | 1,498 |
| 2 | 1,536 | 50 | 29 | 1,486 |
| 3 | 1,536 | 50 | 43 | 1,486 |
| 4 | 1,549 | 37 | 34 | 1,512 |
| 5 | 1,537 | 50 | 40 | 1,487 |
| 6 | 1,543 | 25 | 22 | 1,518 |
| **All** | 9,249 | 262 | 214 | 8,987 |

`blocked_by_robots` 15 · `done` 203 · `no_website` 19 · `nothing_found` 19 · `site_unreachable` 6

## Evidence checks

The offline validator runs before counting. It checks source URLs, dates and perk quotes
against saved text with whitespace normalized. A text match cannot establish that a claim
is true. [Independent audits](ACCURACY.md) test meaning and missed benefits separately.
A read requires a content page. Flagged title-only or navigation-only visits stay unread.
A missing website, blocked visit or outage
requires individual site review. Outages also remain provisional for condition 1 until
two later, distinct UTC retry days are documented.

## Coordinator follow-up

- AK0001 — `site_unreachable` — 0/2 retry days, next eligible 2027-01-02 UTC ([review](../data/reviews/AK0001.json))
- AK0007 — `nothing_found` — substantive read pending ([review](../data/reviews/AK0007.json))
- AK0008 — `no_website`
- AK0014 — `no_website`
- AK0021 — `no_website`
- AK0025 — `no_website`
- AK0046 — `no_website`
- AK0048 — `no_website`
- AK0058 — `no_website`
- AK0064 — `blocked_by_robots`
- AK0068 — `site_unreachable` — 0/2 retry days, next eligible 2027-01-02 UTC ([review](../data/reviews/AK0068.json))
- AK0070 — `nothing_found` — substantive read pending ([review](../data/reviews/AK0070.json))
- AK0072 — `nothing_found` — substantive read pending ([review](../data/reviews/AK0072.json))
- AK0073 — `no_website`
- AK0080 — `nothing_found` — substantive read pending ([review](../data/reviews/AK0080.json))
- AK0103 — `nothing_found` — substantive read pending ([review](../data/reviews/AK0103.json))
- AK0116 — `no_website`
- AK0117 — `no_website`
- AK0124 — `no_website`
- AR0002 — `blocked_by_robots`
- AR0004 — `no_website`
- AR0007 — `no_website`
- AR0010 — `site_unreachable` — 0/2 retry days, next eligible 2027-01-02 UTC ([review](../data/reviews/AR0010.json))
- AR0011 — `blocked_by_robots`
- AR0014 — `blocked_by_robots`
- AR0039 — `blocked_by_robots`
- AR0043 — `site_unreachable` — 0/2 retry days, next eligible 2027-01-02 UTC ([review](../data/reviews/AR0043.json))
- AR0061 — `no_website`
- AR0063 — `no_website`
- AZ0027 — `nothing_found` — substantive read pending ([review](../data/reviews/AZ0027.json))
- AZ0086 — `site_unreachable` — 0/2 retry days, next eligible 2027-01-02 UTC ([review](../data/reviews/AZ0086.json))
- AZ0088 — `site_unreachable` — 0/2 retry days, next eligible 2027-01-02 UTC ([review](../data/reviews/AZ0088.json))
- CO0012 — `blocked_by_robots`
- CO0015 — `blocked_by_robots`
- CO0020 — `blocked_by_robots`
- CO0040 — `blocked_by_robots`
- CO0042 — `blocked_by_robots`
- CO0053 — `blocked_by_robots`
- CO0056 — `blocked_by_robots`
- CO0058 — `blocked_by_robots`
- CO0070 — `blocked_by_robots`
- CT0010 — `nothing_found` — substantive read pending ([review](../data/reviews/CT0010.json))
- CT0022 — `blocked_by_robots`
- SD0136 — `nothing_found` — substantive read pending ([review](../data/reviews/SD0136.json))
- SD0137 — `done` — substantive read pending ([review](../data/reviews/SD0137.json))
- SD0154 — `nothing_found` — substantive read pending ([review](../data/reviews/SD0154.json))
