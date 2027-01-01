# Checkpoint 1 progress

Data as of **2027-01-01 UTC**. Checkpoint open. Counts reflect this repository snapshot only.
Run `python3 scripts/progress.py` on the latest main to recount without changing files.
The coordinator uses `--write` to refresh this report and the README together.

| Condition | Done | Remaining | Blocker or detail |
| --- | ---: | ---: | --- |
| 1. Final library statuses | 1,838 | 7,411 | Missing files: 7,347. Provisional outages: 64. |
| 2. Site coverage | 1,484 | 7,765 | 7,347 missing and 418 access reviews open. Outstanding retry days: 128. |
| 3. Perk evidence | 29,093 perks checked | 7,347 systems and 112 state topics to review | Final perk count unknown until collection ends. See evidence checks below. |
| 4. Card fields | 1,902 systems | 7,347 systems | 2,840 quoted answers, 2,840 checked against archived text. 881 records have all six answers unknown. |
| 5. State and DC records | 23 | 28 | Files: 23. Topics reviewed: 92/204. Supported benefits: 489. |
| 6. Accuracy audits | 0 precision, 0 recall | 100 precision, 30 recall | Awaiting a complete sampling frame and independent reviews. |
| 7. README | 2 fields | 2 fields | Counts and as-of date computed. Both measured figures pending. |

## Library records by shard

| Shard | Assigned | Files | Read | Missing files |
| --- | ---: | ---: | ---: | ---: |
| 1 | 1,548 | 250 | 234 | 1,298 |
| 2 | 1,536 | 377 | 279 | 1,159 |
| 3 | 1,536 | 378 | 243 | 1,158 |
| 4 | 1,549 | 237 | 191 | 1,312 |
| 5 | 1,537 | 352 | 279 | 1,185 |
| 6 | 1,543 | 308 | 228 | 1,235 |
| **All** | 9,249 | 1,902 | 1,454 | 7,347 |

`blocked_by_robots` 116 · `done` 1,700 · `no_website` 25 · `nothing_found` 43 · `site_unreachable` 18

## Evidence checks

The offline validator checks source URLs and dates. It matches all perk quotes
and archived card quotes to saved text after normalizing whitespace. A match cannot establish that a claim
is true. [Independent audits](ACCURACY.md) test meaning and missed benefits separately.
A read requires a content page. Flagged title-only or navigation-only visits stay unread.
Partner evidence supports benefits for 271 systems without a substantive local read.
Of these, 9 have no identifiable local website,
0 remained unreachable after retries and
262 still need local review. These systems stay outside the read count.
Of the 64 provisional outages, 46 have partner evidence.
A missing website, blocked visit or outage
requires individual site review. Outages also remain provisional for condition 1 until
two later, distinct UTC retry days are documented.

## Coordinator follow-up

- AK0001 — `site_unreachable` — 0/2 retry days, next eligible 2027-01-02 UTC ([review](../data/reviews/AK0001.json))
- AK0007 — `nothing_found` — substantive read pending ([review](../data/reviews/AK0007.json))
- AK0014 — `no_website`
- AK0016 — `blocked_by_robots`
- AK0064 — `blocked_by_robots`
- AK0068 — `site_unreachable` — 0/2 retry days, next eligible 2027-01-02 UTC ([review](../data/reviews/AK0068.json))
- AK0070 — `nothing_found` — substantive read pending ([review](../data/reviews/AK0070.json))
- AK0072 — `nothing_found` — substantive read pending ([review](../data/reviews/AK0072.json))
- AK0080 — `nothing_found` — substantive read pending ([review](../data/reviews/AK0080.json))
- AK0103 — `nothing_found` — substantive read pending ([review](../data/reviews/AK0103.json))
- AK0139 — `done` — substantive read pending ([review](../data/reviews/AK0139.json))
- AK0142 — `nothing_found` — substantive read pending ([review](../data/reviews/AK0142.json))
- AR0002 — `blocked_by_robots`
- AR0010 — `site_unreachable` — 0/2 retry days, next eligible 2027-01-02 UTC ([review](../data/reviews/AR0010.json))
- AR0011 — `blocked_by_robots`
- AR0014 — `blocked_by_robots`
- AR0039 — `blocked_by_robots`
- AR0043 — `site_unreachable` — 0/2 retry days, next eligible 2027-01-02 UTC ([review](../data/reviews/AR0043.json))
- AR0044 — `blocked_by_robots`
- AR0049 — `blocked_by_robots`
- AR0081 — `site_unreachable` — 0/2 retry days, next eligible 2027-01-02 UTC ([review](../data/reviews/AR0081.json))
- AZ0027 — `nothing_found` — substantive read pending ([review](../data/reviews/AZ0027.json))
- AZ0035 — `blocked_by_robots`
- AZ0086 — `site_unreachable` — 0/2 retry days, next eligible 2027-01-02 UTC ([review](../data/reviews/AZ0086.json))
- AZ0088 — `site_unreachable` — 0/2 retry days, next eligible 2027-01-02 UTC ([review](../data/reviews/AZ0088.json))
- AZ0106 — `blocked_by_robots`
- AZ0122 — `nothing_found` — substantive read pending ([review](../data/reviews/AZ0122.json))
- AZ0124 — `done` — substantive read pending ([review](../data/reviews/AZ0124.json))
- AZ0133 — `blocked_by_robots`
- AZ0137 — `blocked_by_robots`
- AZ0141 — `nothing_found` — substantive read pending ([review](../data/reviews/AZ0141.json))
- AZ0146 — `blocked_by_robots`
- AZ0160 — `done` — substantive read pending ([review](../data/reviews/AZ0160.json))
- AZ0162 — `done` — substantive read pending ([review](../data/reviews/AZ0162.json))
- AZ0163 — `done` — substantive read pending ([review](../data/reviews/AZ0163.json))
- AZ0164 — `done` — substantive read pending ([review](../data/reviews/AZ0164.json))
- AZ0173 — `nothing_found` — substantive read pending ([review](../data/reviews/AZ0173.json))
- AZ0174 — `nothing_found` — substantive read pending ([review](../data/reviews/AZ0174.json))
- CA0036 — `blocked_by_robots`
- CA0044 — `blocked_by_robots`
- CA0061 — `blocked_by_robots`
- CA0074 — `blocked_by_robots`
- CA0080 — `blocked_by_robots`
- CA0083 — `blocked_by_robots`
- CA0092 — `blocked_by_robots`
- CA0105 — `blocked_by_robots`
- CA0116 — `blocked_by_robots`
- CA0127 — `blocked_by_robots`
- CA0128 — `site_unreachable` — 0/2 retry days, next eligible 2027-01-02 UTC ([review](../data/reviews/CA0128.json))
- CA0133 — `blocked_by_robots`
- CA0136 — `blocked_by_robots`
- CA0142 — `blocked_by_robots`
- CA0152 — `blocked_by_robots`
- CA0194 — `blocked_by_robots`
- CA0198 — `blocked_by_robots`
- CA0199 — `blocked_by_robots`
- CA0209 — `blocked_by_robots`
- CA0211 — `blocked_by_robots`
- CA0215 — `done` — substantive read pending ([review](../data/reviews/CA0215.json))
- CA0224 — `done` — local site `site_unreachable` — 0/2 retry days, next eligible 2027-01-02 UTC ([review](../data/reviews/CA0224.json))
- CA0245 — `blocked_by_robots`
- CA0248 — `blocked_by_robots`
- CA0259 — `blocked_by_robots`
- CA0265 — `blocked_by_robots`
- CO0012 — `done` — local site blocked by robots ([review](../data/reviews/CO0012.json))
- CO0015 — `done` — local site blocked by robots ([review](../data/reviews/CO0015.json))
- CO0020 — `done` — local site blocked by robots ([review](../data/reviews/CO0020.json))
- CO0026 — `done` — local site blocked by robots ([review](../data/reviews/CO0026.json))
- CO0040 — `done` — local site blocked by robots ([review](../data/reviews/CO0040.json))
- CO0042 — `done` — local site blocked by robots ([review](../data/reviews/CO0042.json))
- CO0053 — `done` — local site blocked by robots ([review](../data/reviews/CO0053.json))
- CO0056 — `done` — local site blocked by robots ([review](../data/reviews/CO0056.json))
- CO0058 — `done` — local site blocked by robots ([review](../data/reviews/CO0058.json))
- CO0061 — `done` — substantive read pending ([review](../data/reviews/CO0061.json))
- CO0070 — `done` — local site blocked by robots ([review](../data/reviews/CO0070.json))
- CO0071 — `done` — local site blocked by robots ([review](../data/reviews/CO0071.json))
- CO0088 — `done` — local site blocked by robots ([review](../data/reviews/CO0088.json))
- CO0090 — `blocked_by_robots`
- CO0095 — `done` — local site blocked by robots ([review](../data/reviews/CO0095.json))
- CO0107 — `done` — local site blocked by robots ([review](../data/reviews/CO0107.json))
- CO0109 — `done` — local site blocked by robots ([review](../data/reviews/CO0109.json))
- CO0112 — `done` — local site blocked by robots ([review](../data/reviews/CO0112.json))
- CO0114 — `done` — local site blocked by robots ([review](../data/reviews/CO0114.json))
- CO0119 — `done` — local site blocked by robots ([review](../data/reviews/CO0119.json))
- CO0132 — `done` — local site blocked by robots ([review](../data/reviews/CO0132.json))
- CO0141 — `done` — local site blocked by robots ([review](../data/reviews/CO0141.json))
- CO0144 — `done` — local site blocked by robots ([review](../data/reviews/CO0144.json))
- CO9023 — `done` — local site blocked by robots ([review](../data/reviews/CO9023.json))
- CT0010 — `done` — substantive read pending ([review](../data/reviews/CT0010.json))
- CT0022 — `done` — local site blocked by robots ([review](../data/reviews/CT0022.json))
- CT0082 — `site_unreachable` — 0/2 retry days, next eligible 2027-01-02 UTC ([review](../data/reviews/CT0082.json))
- CT0107 — `done` — local site `site_unreachable` — 0/2 retry days, next eligible 2027-01-02 UTC ([review](../data/reviews/CT0107.json))
- CT0141 — `done` — local site `site_unreachable` — 0/2 retry days, next eligible 2027-01-02 UTC ([review](../data/reviews/CT0141.json))
- CT0168 — `done` — local site `site_unreachable` — 0/2 retry days, next eligible 2027-01-02 UTC ([review](../data/reviews/CT0168.json))
- CT0170 — `done` — local site blocked by robots ([review](../data/reviews/CT0170.json))
- CT0180 — `done` — local site blocked by robots ([review](../data/reviews/CT0180.json))
- CT0185 — `done` — local site blocked by robots ([review](../data/reviews/CT0185.json))
- CT0190 — `done` — local site `site_unreachable` — 0/2 retry days, next eligible 2027-01-02 UTC ([review](../data/reviews/CT0190.json))
- DC0001 — `blocked_by_robots`
- FL0007 — `blocked_by_robots`
- FL0011 — `blocked_by_robots`
- FL0012 — `blocked_by_robots`
- FL0021 — `blocked_by_robots`
- FL0036 — `blocked_by_robots`
- FL0053 — `blocked_by_robots`
- FL0054 — `blocked_by_robots`
- FL0095 — `blocked_by_robots`
- FL0109 — `blocked_by_robots`
- FL0118 — `no_website`
- FL0259 — `nothing_found` — substantive read pending ([review](../data/reviews/FL0259.json))
- FL8001 — `blocked_by_robots`
- FL8003 — `blocked_by_robots`
- FL8005 — `blocked_by_robots`
- FL8010 — `blocked_by_robots`
- GA0002 — `blocked_by_robots`
- GA0004 — `blocked_by_robots`
- GA0005 — `blocked_by_robots`
- GA0006 — `blocked_by_robots`
- GA0012 — `blocked_by_robots`
- GA0013 — `blocked_by_robots`
- GA0014 — `blocked_by_robots`
- GA0015 — `blocked_by_robots`
- GA0016 — `blocked_by_robots`
- GA0018 — `blocked_by_robots`
- GA0019 — `blocked_by_robots`
- GA0020 — `blocked_by_robots`
- GA0021 — `blocked_by_robots`
- GA0023 — `blocked_by_robots`
- GA0024 — `blocked_by_robots`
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
- GA0050 — `blocked_by_robots`
- GA0052 — `blocked_by_robots`
- GA0053 — `blocked_by_robots`
- GA0054 — `blocked_by_robots`
- GA0060 — `blocked_by_robots`
- GA0063 — `blocked_by_robots`
- GA0065 — `blocked_by_robots`
- GA0066 — `site_unreachable` — 0/2 retry days, next eligible 2027-01-02 UTC ([review](../data/reviews/GA0066.json))
- GA0067 — `blocked_by_robots`
- ID0012 — `nothing_found` — substantive read pending ([review](../data/reviews/ID0012.json))
- ID0061 — `blocked_by_robots`
- ID0064 — `no_website`
- ID0073 — `site_unreachable` — 0/2 retry days, next eligible 2027-01-02 UTC ([review](../data/reviews/ID0073.json))
- ID0098 — `blocked_by_robots`
- IL0003 — `done` — local site blocked by robots ([review](../data/reviews/IL0003.json))
- IL0005 — `blocked_by_robots`
- IL0015 — `done` — local site blocked by robots ([review](../data/reviews/IL0015.json))
- IL0016 — `done` — local site blocked by robots ([review](../data/reviews/IL0016.json))
- IL0018 — `done` — local site blocked by robots ([review](../data/reviews/IL0018.json))
- IL0023 — `done` — substantive read pending ([review](../data/reviews/IL0023.json))
- IL0024 — `done` — local site blocked by robots ([review](../data/reviews/IL0024.json))
- IL0034 — `done` — local site blocked by robots ([review](../data/reviews/IL0034.json))
- IL0035 — `done` — local site blocked by robots ([review](../data/reviews/IL0035.json))
- IL0037 — `done` — substantive read pending ([review](../data/reviews/IL0037.json))
- IL0042 — `done` — local site blocked by robots ([review](../data/reviews/IL0042.json))
- IL0043 — `done` — local site blocked by robots ([review](../data/reviews/IL0043.json))
- IL0046 — `done` — local site blocked by robots ([review](../data/reviews/IL0046.json))
- IL0047 — `done` — local site blocked by robots ([review](../data/reviews/IL0047.json))
- IL0050 — `done` — local site blocked by robots ([review](../data/reviews/IL0050.json))
- IL0052 — `done` — local site blocked by robots ([review](../data/reviews/IL0052.json))
- IL0060 — `done` — local site `site_unreachable` — 0/2 retry days, next eligible 2027-01-02 UTC ([review](../data/reviews/IL0060.json))
- IL0064 — `site_unreachable` — 0/2 retry days, next eligible 2027-01-02 UTC ([review](../data/reviews/IL0064.json))
- IL0066 — `blocked_by_robots`
- IL0069 — `site_unreachable` — 0/2 retry days, next eligible 2027-01-02 UTC ([review](../data/reviews/IL0069.json))
- IL0073 — `done` — local site blocked by robots ([review](../data/reviews/IL0073.json))
- IL0074 — `done` — substantive read pending ([review](../data/reviews/IL0074.json))
- IL0076 — `blocked_by_robots`
- IL0077 — `blocked_by_robots`
- IL0078 — `done` — local site blocked by robots ([review](../data/reviews/IL0078.json))
- IL0081 — `done` — local site blocked by robots ([review](../data/reviews/IL0081.json))
- IN0001 — `done` — local site blocked by robots ([review](../data/reviews/IN0001.json))
- IN0005 — `done` — local site blocked by robots ([review](../data/reviews/IN0005.json))
- IN0015 — `done` — local site blocked by robots ([review](../data/reviews/IN0015.json))
- IN0033 — `blocked_by_robots`
- IN0037 — `blocked_by_robots`
- IN0039 — `done` — local site `site_unreachable` — 0/2 retry days, next eligible 2027-01-02 UTC ([review](../data/reviews/IN0039.json))
- IN0046 — `done` — local site blocked by robots ([review](../data/reviews/IN0046.json))
- IN0054 — `done` — local site blocked by robots ([review](../data/reviews/IN0054.json))
- IN0068 — `blocked_by_robots`
- IN0094 — `done` — local site blocked by robots ([review](../data/reviews/IN0094.json))
- IN0114 — `blocked_by_robots`
- IN0138 — `done` — local site blocked by robots ([review](../data/reviews/IN0138.json))
- IN0139 — `done` — local site blocked by robots ([review](../data/reviews/IN0139.json))
- IN0150 — `done` — local site blocked by robots ([review](../data/reviews/IN0150.json))
- IN0152 — `done` — substantive read pending ([review](../data/reviews/IN0152.json))
- IN0153 — `done` — local site `site_unreachable` — 0/2 retry days, next eligible 2027-01-02 UTC ([review](../data/reviews/IN0153.json))
- IN0155 — `done` — substantive read pending ([review](../data/reviews/IN0155.json))
- IN0198 — `done` — local site blocked by robots ([review](../data/reviews/IN0198.json))
- IN0199 — `blocked_by_robots`
- KY0003 — `done` — local site blocked by robots ([review](../data/reviews/KY0003.json))
- KY0008 — `done` — local site blocked by robots ([review](../data/reviews/KY0008.json))
- KY0010 — `done` — local site blocked by robots ([review](../data/reviews/KY0010.json))
- KY0015 — `done` — substantive read pending ([review](../data/reviews/KY0015.json))
- KY0016 — `done` — local site blocked by robots ([review](../data/reviews/KY0016.json))
- KY0031 — `done` — substantive read pending ([review](../data/reviews/KY0031.json))
- KY0033 — `done` — local site `site_unreachable` — 0/2 retry days, next eligible 2027-01-02 UTC ([review](../data/reviews/KY0033.json))
- KY0034 — `done` — local site blocked by robots ([review](../data/reviews/KY0034.json))
- KY0039 — `done` — local site blocked by robots ([review](../data/reviews/KY0039.json))
- KY0048 — `done` — local site blocked by robots ([review](../data/reviews/KY0048.json))
- KY0055 — `done` — substantive read pending ([review](../data/reviews/KY0055.json))
- KY0061 — `done` — local site blocked by robots ([review](../data/reviews/KY0061.json))
- KY0062 — `done` — local site blocked by robots ([review](../data/reviews/KY0062.json))
- KY0069 — `done` — local site blocked by robots ([review](../data/reviews/KY0069.json))
- KY0070 — `nothing_found` — substantive read pending ([review](../data/reviews/KY0070.json))
- KY0072 — `done` — local site blocked by robots ([review](../data/reviews/KY0072.json))
- KY0074 — `done` — local site blocked by robots ([review](../data/reviews/KY0074.json))
- KY0075 — `done` — local site blocked by robots ([review](../data/reviews/KY0075.json))
- KY0078 — `blocked_by_robots`
- KY0085 — `done` — local site blocked by robots ([review](../data/reviews/KY0085.json))
- KY0088 — `done` — local site blocked by robots ([review](../data/reviews/KY0088.json))
- KY0093 — `done` — local site `site_unreachable` — 0/2 retry days, next eligible 2027-01-02 UTC ([review](../data/reviews/KY0093.json))
- KY0097 — `done` — local site blocked by robots ([review](../data/reviews/KY0097.json))
- KY0098 — `done` — local site blocked by robots ([review](../data/reviews/KY0098.json))
- KY0099 — `done` — local site blocked by robots ([review](../data/reviews/KY0099.json))
- KY0102 — `done` — substantive read pending ([review](../data/reviews/KY0102.json))
- KY0103 — `done` — local site blocked by robots ([review](../data/reviews/KY0103.json))
- KY0104 — `done` — local site blocked by robots ([review](../data/reviews/KY0104.json))
- MD0002 — `done` — local site blocked by robots ([review](../data/reviews/MD0002.json))
- MD0008 — `done` — local site blocked by robots ([review](../data/reviews/MD0008.json))
- MD0013 — `done` — local site blocked by robots ([review](../data/reviews/MD0013.json))
- MD0016 — `done` — local site blocked by robots ([review](../data/reviews/MD0016.json))
- MD0023 — `done` — substantive read pending ([review](../data/reviews/MD0023.json))
- MD0024 — `done` — local site blocked by robots ([review](../data/reviews/MD0024.json))
- MI0010 — `done` — local site blocked by robots ([review](../data/reviews/MI0010.json))
- MI0013 — `done` — local site blocked by robots ([review](../data/reviews/MI0013.json))
- MI0018 — `done` — local site blocked by robots ([review](../data/reviews/MI0018.json))
- MI0019 — `done` — local site `site_unreachable` — 0/2 retry days, next eligible 2027-01-02 UTC ([review](../data/reviews/MI0019.json))
- MI0020 — `done` — substantive read pending ([review](../data/reviews/MI0020.json))
- MI0021 — `done` — local site blocked by robots ([review](../data/reviews/MI0021.json))
- MI0022 — `done` — local site `site_unreachable` — 0/2 retry days, next eligible 2027-01-02 UTC ([review](../data/reviews/MI0022.json))
- MI0023 — `done` — local site blocked by robots ([review](../data/reviews/MI0023.json))
- MI0024 — `done` — local site blocked by robots ([review](../data/reviews/MI0024.json))
- MI0032 — `done` — substantive read pending ([review](../data/reviews/MI0032.json))
- MI0033 — `done` — local site blocked by robots ([review](../data/reviews/MI0033.json))
- MI0034 — `done` — local site blocked by robots ([review](../data/reviews/MI0034.json))
- MI0036 — `done` — local site blocked by robots ([review](../data/reviews/MI0036.json))
- MI0047 — `done` — substantive read pending ([review](../data/reviews/MI0047.json))
- MI0048 — `done` — local site blocked by robots ([review](../data/reviews/MI0048.json))
- MI0049 — `done` — local site blocked by robots ([review](../data/reviews/MI0049.json))
- MI0051 — `done` — local site blocked by robots ([review](../data/reviews/MI0051.json))
- MI0053 — `done` — substantive read pending ([review](../data/reviews/MI0053.json))
- MI0054 — `done` — local site blocked by robots ([review](../data/reviews/MI0054.json))
- MI0058 — `done` — substantive read pending ([review](../data/reviews/MI0058.json))
- MI0060 — `done` — local site blocked by robots ([review](../data/reviews/MI0060.json))
- MI0071 — `done` — local site blocked by robots ([review](../data/reviews/MI0071.json))
- MI0075 — `done` — local site blocked by robots ([review](../data/reviews/MI0075.json))
- MI0076 — `done` — local site blocked by robots ([review](../data/reviews/MI0076.json))
- MI0086 — `done` — local site blocked by robots ([review](../data/reviews/MI0086.json))
- MI0088 — `done` — substantive read pending ([review](../data/reviews/MI0088.json))
- MI0089 — `done` — local site blocked by robots ([review](../data/reviews/MI0089.json))
- MO0001 — `blocked_by_robots`
- MO0004 — `blocked_by_robots`
- MO0007 — `done` — local site blocked by robots ([review](../data/reviews/MO0007.json))
- MO0011 — `done` — local site `site_unreachable` — 0/2 retry days, next eligible 2027-01-02 UTC ([review](../data/reviews/MO0011.json))
- MO0012 — `blocked_by_robots`
- MO0015 — `done` — local site blocked by robots ([review](../data/reviews/MO0015.json))
- MO0019 — `done` — local site blocked by robots ([review](../data/reviews/MO0019.json))
- MO0021 — `done` — local site blocked by robots ([review](../data/reviews/MO0021.json))
- MO0023 — `blocked_by_robots`
- MO0024 — `done` — local site blocked by robots ([review](../data/reviews/MO0024.json))
- MO0027 — `blocked_by_robots`
- MO0029 — `done` — local site blocked by robots ([review](../data/reviews/MO0029.json))
- MO0034 — `blocked_by_robots`
- MO0037 — `site_unreachable` — 0/2 retry days, next eligible 2027-01-02 UTC ([review](../data/reviews/MO0037.json))
- MO0040 — `done` — local site `site_unreachable` — 0/2 retry days, next eligible 2027-01-02 UTC ([review](../data/reviews/MO0040.json))
- MO0041 — `done` — local site `site_unreachable` — 0/2 retry days, next eligible 2027-01-02 UTC ([review](../data/reviews/MO0041.json))
- MO0043 — `done` — local site `site_unreachable` — 0/2 retry days, next eligible 2027-01-02 UTC ([review](../data/reviews/MO0043.json))
- MO0045 — `done` — local site `site_unreachable` — 0/2 retry days, next eligible 2027-01-02 UTC ([review](../data/reviews/MO0045.json))
- MO0048 — `done` — local site blocked by robots ([review](../data/reviews/MO0048.json))
- MO0049 — `done` — local site blocked by robots ([review](../data/reviews/MO0049.json))
- MO0050 — `done` — local site `site_unreachable` — 0/2 retry days, next eligible 2027-01-02 UTC ([review](../data/reviews/MO0050.json))
- MO0051 — `done` — local site `site_unreachable` — 0/2 retry days, next eligible 2027-01-02 UTC ([review](../data/reviews/MO0051.json))
- MO0054 — `done` — local site `site_unreachable` — 0/2 retry days, next eligible 2027-01-02 UTC ([review](../data/reviews/MO0054.json))
- MO0056 — `done` — local site blocked by robots ([review](../data/reviews/MO0056.json))
- MO0057 — `done` — local site blocked by robots ([review](../data/reviews/MO0057.json))
- MO0058 — `done` — local site blocked by robots ([review](../data/reviews/MO0058.json))
- MO0059 — `done` — local site blocked by robots ([review](../data/reviews/MO0059.json))
- MO0060 — `done` — local site `site_unreachable` — 0/2 retry days, next eligible 2027-01-02 UTC ([review](../data/reviews/MO0060.json))
- MO0061 — `done` — local site blocked by robots ([review](../data/reviews/MO0061.json))
- MO0062 — `done` — local site `site_unreachable` — 0/2 retry days, next eligible 2027-01-02 UTC ([review](../data/reviews/MO0062.json))
- MO0067 — `done` — local site blocked by robots ([review](../data/reviews/MO0067.json))
- MO0069 — `done` — local site blocked by robots ([review](../data/reviews/MO0069.json))
- MO0072 — `done` — local site `site_unreachable` — 0/2 retry days, next eligible 2027-01-02 UTC ([review](../data/reviews/MO0072.json))
- MO0073 — `done` — local site `site_unreachable` — 0/2 retry days, next eligible 2027-01-02 UTC ([review](../data/reviews/MO0073.json))
- MO0074 — `blocked_by_robots`
- MO0076 — `done` — local site `site_unreachable` — 0/2 retry days, next eligible 2027-01-02 UTC ([review](../data/reviews/MO0076.json))
- MO0078 — `done` — local site blocked by robots ([review](../data/reviews/MO0078.json))
- MO0079 — `done` — local site `site_unreachable` — 0/2 retry days, next eligible 2027-01-02 UTC ([review](../data/reviews/MO0079.json))
- MO0080 — `done` — local site blocked by robots ([review](../data/reviews/MO0080.json))
- MO0081 — `done` — local site blocked by robots ([review](../data/reviews/MO0081.json))
- MO0083 — `done` — local site blocked by robots ([review](../data/reviews/MO0083.json))
- MO0084 — `done` — local site `site_unreachable` — 0/2 retry days, next eligible 2027-01-02 UTC ([review](../data/reviews/MO0084.json))
- MO0085 — `done` — local site `site_unreachable` — 0/2 retry days, next eligible 2027-01-02 UTC ([review](../data/reviews/MO0085.json))
- MO0087 — `done` — local site `site_unreachable` — 0/2 retry days, next eligible 2027-01-02 UTC ([review](../data/reviews/MO0087.json))
- MO0088 — `done` — local site `site_unreachable` — 0/2 retry days, next eligible 2027-01-02 UTC ([review](../data/reviews/MO0088.json))
- MO0089 — `done` — local site `site_unreachable` — 0/2 retry days, next eligible 2027-01-02 UTC ([review](../data/reviews/MO0089.json))
- MO0091 — `done` — local site blocked by robots ([review](../data/reviews/MO0091.json))
- MO0095 — `done` — local site `site_unreachable` — 0/2 retry days, next eligible 2027-01-02 UTC ([review](../data/reviews/MO0095.json))
- MO0098 — `done` — local site `site_unreachable` — 0/2 retry days, next eligible 2027-01-02 UTC ([review](../data/reviews/MO0098.json))
- MO0100 — `done` — local site blocked by robots ([review](../data/reviews/MO0100.json))
- MO0102 — `done` — local site blocked by robots ([review](../data/reviews/MO0102.json))
- MO0103 — `done` — local site blocked by robots ([review](../data/reviews/MO0103.json))
- MO0104 — `done` — local site blocked by robots ([review](../data/reviews/MO0104.json))
- MO0105 — `done` — local site blocked by robots ([review](../data/reviews/MO0105.json))
- MO0110 — `done` — local site `site_unreachable` — 0/2 retry days, next eligible 2027-01-02 UTC ([review](../data/reviews/MO0110.json))
- MO0111 — `done` — local site `site_unreachable` — 0/2 retry days, next eligible 2027-01-02 UTC ([review](../data/reviews/MO0111.json))
- MO0112 — `done` — local site blocked by robots ([review](../data/reviews/MO0112.json))
- MO0113 — `done` — local site `site_unreachable` — 0/2 retry days, next eligible 2027-01-02 UTC ([review](../data/reviews/MO0113.json))
- MO0114 — `done` — local site blocked by robots ([review](../data/reviews/MO0114.json))
- MO0115 — `no_website`
- MO0116 — `done` — local site `site_unreachable` — 0/2 retry days, next eligible 2027-01-02 UTC ([review](../data/reviews/MO0116.json))
- MO0118 — `done` — local site blocked by robots ([review](../data/reviews/MO0118.json))
- MO0121 — `done` — local site `site_unreachable` — 0/2 retry days, next eligible 2027-01-02 UTC ([review](../data/reviews/MO0121.json))
- MO0123 — `done` — local site `site_unreachable` — 0/2 retry days, next eligible 2027-01-02 UTC ([review](../data/reviews/MO0123.json))
- MO0124 — `done` — local site blocked by robots ([review](../data/reviews/MO0124.json))
- MO0126 — `done` — local site blocked by robots ([review](../data/reviews/MO0126.json))
- MO0127 — `done` — local site `site_unreachable` — 0/2 retry days, next eligible 2027-01-02 UTC ([review](../data/reviews/MO0127.json))
- MO0132 — `done` — local site blocked by robots ([review](../data/reviews/MO0132.json))
- MO0137 — `done` — local site blocked by robots ([review](../data/reviews/MO0137.json))
- MO0138 — `done` — local site blocked by robots ([review](../data/reviews/MO0138.json))
- MO0140 — `done` — local site `site_unreachable` — 0/2 retry days, next eligible 2027-01-02 UTC ([review](../data/reviews/MO0140.json))
- MO0143 — `done` — local site blocked by robots ([review](../data/reviews/MO0143.json))
- MO0145 — `blocked_by_robots`
- MO0151 — `done` — local site blocked by robots ([review](../data/reviews/MO0151.json))
- MO0160 — `blocked_by_robots`
- MO0162 — `done` — local site blocked by robots ([review](../data/reviews/MO0162.json))
- MO0164 — `done` — local site blocked by robots ([review](../data/reviews/MO0164.json))
- MO0166 — `blocked_by_robots`
- MO0168 — `blocked_by_robots`
- MO0169 — `done` — local site blocked by robots ([review](../data/reviews/MO0169.json))
- MO0173 — `done` — local site blocked by robots ([review](../data/reviews/MO0173.json))
- MO0174 — `done` — local site blocked by robots ([review](../data/reviews/MO0174.json))
- MO0175 — `done` — local site blocked by robots ([review](../data/reviews/MO0175.json))
- MO0178 — `done` — local site `site_unreachable` — 0/2 retry days, next eligible 2027-01-02 UTC ([review](../data/reviews/MO0178.json))
- MO0179 — `done` — local site blocked by robots ([review](../data/reviews/MO0179.json))
- MO0181 — `done` — local site `site_unreachable` — 0/2 retry days, next eligible 2027-01-02 UTC ([review](../data/reviews/MO0181.json))
- MO0190 — `done` — local site blocked by robots ([review](../data/reviews/MO0190.json))
- MO0198 — `done` — local site blocked by robots ([review](../data/reviews/MO0198.json))
- MO0199 — `done` — local site blocked by robots ([review](../data/reviews/MO0199.json))
- MO0205 — `done` — local site blocked by robots ([review](../data/reviews/MO0205.json))
- MO0227 — `done` — local site `site_unreachable` — 0/2 retry days, next eligible 2027-01-02 UTC ([review](../data/reviews/MO0227.json))
- MO0233 — `done` — local site blocked by robots ([review](../data/reviews/MO0233.json))
- MS0008 — `nothing_found` — substantive read pending ([review](../data/reviews/MS0008.json))
- MS0021 — `blocked_by_robots`
- MS0026 — `blocked_by_robots`
- MT0047 — `done` — local site blocked by robots ([review](../data/reviews/MT0047.json))
- MT0051 — `done` — local site blocked by robots ([review](../data/reviews/MT0051.json))
- MT0058 — `done` — local site blocked by robots ([review](../data/reviews/MT0058.json))
- MT0059 — `done` — local site blocked by robots ([review](../data/reviews/MT0059.json))
- MT0060 — `done` — local site blocked by robots ([review](../data/reviews/MT0060.json))
- MT0072 — `done` — substantive read pending ([review](../data/reviews/MT0072.json))
- MT0079 — `done` — local site blocked by robots ([review](../data/reviews/MT0079.json))
- MT0083 — `site_unreachable` — 0/2 retry days, next eligible 2027-01-02 UTC ([review](../data/reviews/MT0083.json))
- MT0801 — `done` — substantive read pending ([review](../data/reviews/MT0801.json))
- MT0804 — `done` — local site `site_unreachable` — 0/2 retry days, next eligible 2027-01-02 UTC ([review](../data/reviews/MT0804.json))
- MT0806 — `done` — substantive read pending ([review](../data/reviews/MT0806.json))
- NH0005 — `site_unreachable` — 0/2 retry days, next eligible 2027-01-02 UTC ([review](../data/reviews/NH0005.json))
- NH0006 — `blocked_by_robots`
- NH0009 — `blocked_by_robots`
- NH0011 — `site_unreachable` — 0/2 retry days, next eligible 2027-01-02 UTC ([review](../data/reviews/NH0011.json))
- NH0013 — `blocked_by_robots`
- NH0017 — `site_unreachable` — 0/2 retry days, next eligible 2027-01-02 UTC ([review](../data/reviews/NH0017.json))
- NH0032 — `done` — substantive read pending ([review](../data/reviews/NH0032.json))
- NH0040 — `done` — local site blocked by robots ([review](../data/reviews/NH0040.json))
- NH0060 — `done` — local site `site_unreachable` — 0/2 retry days, next eligible 2027-01-02 UTC ([review](../data/reviews/NH0060.json))
- NH0065 — `done` — substantive read pending ([review](../data/reviews/NH0065.json))
- NH0071 — `nothing_found` — substantive read pending ([review](../data/reviews/NH0071.json))
- NH0076 — `done` — substantive read pending ([review](../data/reviews/NH0076.json))
- NH0077 — `nothing_found` — substantive read pending ([review](../data/reviews/NH0077.json))
- NV0006 — `blocked_by_robots`
- NV0014 — `done` — substantive read pending ([review](../data/reviews/NV0014.json))
- NV0018 — `done` — substantive read pending ([review](../data/reviews/NV0018.json))
- NV0020 — `done` — local site blocked by robots ([review](../data/reviews/NV0020.json))
- NV0024 — `done` — local site blocked by robots ([review](../data/reviews/NV0024.json))
- NV0027 — `done` — local site blocked by robots ([review](../data/reviews/NV0027.json))
- NY0040 — `done` — substantive read pending ([review](../data/reviews/NY0040.json))
- NY0049 — `done` — substantive read pending ([review](../data/reviews/NY0049.json))
- NY0052 — `done` — local site blocked by robots ([review](../data/reviews/NY0052.json))
- NY0053 — `done` — substantive read pending ([review](../data/reviews/NY0053.json))
- SC0002 — `blocked_by_robots`
- SC0004 — `done` — local site blocked by robots ([review](../data/reviews/SC0004.json))
- SC0010 — `done` — local site blocked by robots ([review](../data/reviews/SC0010.json))
- SC0019 — `done` — local site blocked by robots ([review](../data/reviews/SC0019.json))
- SC0033 — `done` — substantive read pending ([review](../data/reviews/SC0033.json))
- SC0035 — `done` — substantive read pending ([review](../data/reviews/SC0035.json))
- SC8002 — `done` — substantive read pending ([review](../data/reviews/SC8002.json))
- SC8003 — `done` — substantive read pending ([review](../data/reviews/SC8003.json))
- SC8004 — `done` — local site blocked by robots ([review](../data/reviews/SC8004.json))
- SD0004 — `done` — substantive read pending ([review](../data/reviews/SD0004.json))
- SD0009 — `done` — substantive read pending ([review](../data/reviews/SD0009.json))
- SD0017 — `done` — substantive read pending ([review](../data/reviews/SD0017.json))
- SD0019 — `done` — local site blocked by robots ([review](../data/reviews/SD0019.json))
- SD0026 — `done` — substantive read pending ([review](../data/reviews/SD0026.json))
- SD0043 — `done` — substantive read pending ([review](../data/reviews/SD0043.json))
- SD0052 — `done` — substantive read pending ([review](../data/reviews/SD0052.json))
- SD0059 — `done` — local site blocked by robots ([review](../data/reviews/SD0059.json))
- SD0067 — `done` — local site blocked by robots ([review](../data/reviews/SD0067.json))
- SD0068 — `done` — substantive read pending ([review](../data/reviews/SD0068.json))
- SD0078 — `done` — local site blocked by robots ([review](../data/reviews/SD0078.json))
- SD0081 — `done` — substantive read pending ([review](../data/reviews/SD0081.json))
- SD0095 — `done` — substantive read pending ([review](../data/reviews/SD0095.json))
- SD0103 — `done` — substantive read pending ([review](../data/reviews/SD0103.json))
- SD0109 — `done` — substantive read pending ([review](../data/reviews/SD0109.json))
- SD0118 — `done` — substantive read pending ([review](../data/reviews/SD0118.json))
- SD0136 — `done` — substantive read pending ([review](../data/reviews/SD0136.json))
- SD0137 — `done` — substantive read pending ([review](../data/reviews/SD0137.json))
- SD0154 — `nothing_found` — substantive read pending ([review](../data/reviews/SD0154.json))
