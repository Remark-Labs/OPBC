# Decisions

## 2027-01-01 · Setup

- Keep all 9,249 administrative entities, including the five temporarily closed
  in FY 2024 and entries outside the federal definition. The roster reflects
  the survey universe and makes no claim about current operations.
- Keep DC and participating territories with their survey codes. Assign each
  jurisdiction, largest first, to the least loaded shard. Break ties by code
  and then shard number. Keep assignments fixed during this collection round.
- Use a standard JSON array with one object per line so ordinary JSON readers
  and line-level diffs work together.
- The AE file lacks URLs. Keep website null in the reproducible source roster.
  Verify official sites separately, record discovery sources in worker logs,
  and preserve actual content URLs in pages_read. Never infer site absence
  from a missing survey field.
- Use separate eligibility and fee claims because they may come from different
  pages. A service may belong to several types when the source describes
  distinct benefits. The taxonomy gives canonical names, not evidence.
- Count a library as read only if a content page was read. Report attempted
  libraries and supported perks separately. Store snapshots only for pages
  needed as evidence to limit retention.

Append dated entries with worker number, affected IDs, ambiguity and resolution.
