# Checkpoint 1 progress

Data as of **2027-01-01 UTC**. Checkpoint open. Counts reflect this repository snapshot only.
Run `python3 scripts/progress.py` on the latest main to recount without changing files.
The coordinator uses `--write` to refresh this report and the README together.

| Condition | Done | Remaining | Blocker or detail |
| --- | ---: | ---: | --- |
| 1. Final library statuses | 0 | 9,249 | 9,249 missing files and 0 provisional outages. |
| 2. Site coverage | 0 | 9,249 | 9,249 missing and 0 access or site-discovery reviews open. |
| 3. Perk evidence | 17 perks checked | 9,249 systems and 188 state topics to review | Final perk count unknown until collection ends. See evidence checks below. |
| 4. Card fields | 0 systems | 9,249 systems | 0 quoted answers. 0 records have all six answers unknown. |
| 5. State and DC records | 4 | 47 | Files: 4. Topics reviewed: 16/204. Supported benefits: 17. |
| 6. Accuracy audits | 0 precision, 0 recall | 100 precision, 30 recall | Awaiting a complete sampling frame and independent reviews. |
| 7. README | 2 fields | 2 fields | Counts and as-of date computed. Both measured figures pending. |

## Library records by shard

| Shard | Assigned | Files | Read | Missing files |
| --- | ---: | ---: | ---: | ---: |
| 1 | 1,548 | 0 | 0 | 1,548 |
| 2 | 1,536 | 0 | 0 | 1,536 |
| 3 | 1,536 | 0 | 0 | 1,536 |
| 4 | 1,549 | 0 | 0 | 1,549 |
| 5 | 1,537 | 0 | 0 | 1,537 |
| 6 | 1,543 | 0 | 0 | 1,543 |
| **All** | 9,249 | 0 | 0 | 9,249 |

`blocked_by_robots` 0 · `done` 0 · `no_website` 0 · `nothing_found` 0 · `site_unreachable` 0

## Evidence checks

The offline validator runs before counting. It checks source URLs, dates and perk quotes
against saved text with whitespace normalized. A text match cannot establish that a claim
is true. [Independent audits](ACCURACY.md) test meaning and missed benefits separately.
A read requires a recorded content page. A missing website, blocked visit or outage
requires individual site review. Outages also remain provisional for condition 1 until
two later, distinct UTC retry days are documented.

## Coordinator follow-up

No access exceptions recorded yet.
