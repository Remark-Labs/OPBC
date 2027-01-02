"""Compute the coordinator's checkpoint report from the current checkout, offline."""
import argparse
from collections import Counter
from datetime import date, datetime, timedelta, timezone
from urllib.parse import urlsplit

if __package__:
    from .validate import ROOT, STATUSES, check_review, load, validate
else:
    from validate import ROOT, STATUSES, check_review, load, validate


OVERDRIVE_PROMPT = ("You need a library card to borrow digital titles, place holds, "
                    "and add titles to your wish list.")


def generic_evidence(perks, *, primary_only=False):
    return Counter(p["type"] for p in perks if any(
        " ".join(c["quote"].split()) == OVERDRIVE_PROMPT
        for c in ([p] if primary_only else [p, *p.get("additional_sources", [])])))


def identity_summary(root):
    results = Counter()
    owner = {state: i for i in range(1, 7) for state in
             (root / f"shards/shard-{i}.txt").read_text().split()}
    for path in (root / "data/identities").glob("??/*.json"):
        info = load(path)
        results["checked"] += 1
        unresolved = {urlsplit(u).netloc.lower() for u in info["unresolved"]}
        matched = {urlsplit(p["url"]).netloc.lower() for p in info["proofs"]}
        results["proven_sites"] += len(matched - unresolved)
        results["pending_sites"] += len(unresolved)
        record = load(root / "perks" / path.parent.name / path.name)
        generic = generic_evidence(record["perks"])
        results["generic_records"] += bool(generic)
        results["generic_perks"] += generic.total()
        if generic:
            primary = generic_evidence(record["perks"], primary_only=True)
            results["generic_primary"] += primary.total()
            results["generic_magazines"] += primary["newspapers_and_magazines"]
        if info["unresolved"]:
            results["flagged"] += 1
            results[owner[path.parent.name]] += 1
            results["flagged_perks"] += len(record["perks"])
        elif info["attempted"]:
            results["no_page"] += 1
        else:
            results["verified"] += 1
    changes = load(root / "data/identity-corrections.json")
    for kind in ("wrong_library", "location_evidence", "source_scope"):
        results[kind] = len({row["id"] for row in changes if row["kind"] == kind})
    for key in {row["id"] for row in changes if row["kind"] == "source_scope"}:
        identity = load(root / "data/identities" / key[:2] / f"{key}.json")
        results["withdrawn_all"] += int(identity["attempted"] is not None)
    for field in ("removed", "recited"):
        results[field] = sum(row[field] for row in changes)
    state_changes = load(root / "data/state-corrections.json")
    results["states_corrected"] = len({row["id"] for row in state_changes})
    for field in ("removed", "recited"):
        results["state_" + field] = sum(row[field] for row in state_changes)
    return results


def counts(root):
    roster = load(root / "data/libraries.json")
    owner = {state: n for n in range(1, 7)
             for state in (root / f"shards/shard-{n}.txt").read_text().split()}
    total, seen, read, statuses = Counter(), Counter(), Counter(), Counter()
    perks = known = archived = all_unknown = 0
    pending = []
    for lib in roster:
        state, key = lib["state"], lib["id"]
        shard = owner[state]
        total[shard] += 1
        path = root / "perks" / state / f"{key}.json"
        if not path.exists():
            continue
        record = load(path)
        status = record["status"]
        seen[shard] += 1
        statuses[status] += 1
        review = root / "data/reviews" / path.name
        local_read = status in ("done", "nothing_found") and not review.exists()
        identity_path = root / "data/identities" / state / path.name
        if identity_path.exists():
            identity = load(identity_path)
            if identity["unresolved"] or (identity["proofs"] and not any(
                    p["role"] in {"library", "parent"} for p in identity["proofs"])):
                local_read = False
        if record["pages_read"] and local_read:
            read[shard] += 1
        if not local_read:
            if not review.exists():
                pending.append((key, status))
            else:
                evidence = load(review)
                if not check_review(evidence, status) or (
                        identity_path.exists() and identity["unresolved"]):
                    # A partner can confirm a perk while the local site is down.
                    # Keep the local outage on the same schedule as other failures.
                    if evidence.get("local_status") == "site_unreachable":
                        status = "site_unreachable"
                    pending.append((key, status))
        perks += len(record["perks"])
        saved = {(p["url"], p["date_read"]) for p in record["pages_read"] if p.get("snapshot")}
        answers = [v for v in record["card"].values() if v != "unknown"]
        known += len(answers)
        archived += sum((v["url"], v["date_read"]) in saved for v in answers)
        all_unknown += not answers
    return total, seen, read, statuses, perks, known, archived, all_unknown, pending


def follow_up(root, key, status):
    label = f"- {key} — `{status}`"
    path = root / f"data/reviews/{key}.json"
    if not path.exists():
        return label + (" — initial failure details needed" if status == "site_unreachable" else "")
    review = load(path)
    if review.get("local_status") == "site_unreachable":
        label = f"- {key} — `done` — local site `site_unreachable`"
        status = "site_unreachable"
    link = f"[review](../data/reviews/{key}.json)"
    if status in ("done", "nothing_found"):
        if review.get("local_status") == "blocked_by_robots":
            return f"{label} — local site blocked by robots ({link})"
        return f"{label} — substantive read pending ({link})"
    attempts = review["retries"]
    last = attempts[-1] if attempts else review
    due = date.fromisoformat(last["date_read"]) + timedelta(days=1)
    return f"{label} — {len(attempts)}/2 retry days, next eligible {due} UTC ({link})"


def render(root, day):
    total, seen, read, statuses, perks, known, archived, unknown, pending = counts(root)
    audit = identity_summary(root)
    size, records, visited = total.total(), seen.total(), read.total()
    missing = size - records
    reviewed = records - len(pending)
    outages = [key for key, status in pending if status == "site_unreachable"]
    provisional_empty = sum(status == "nothing_found" for _, status in pending)
    final = records - len(outages) - provisional_empty
    attempts_due = 0
    for key in outages:
        path = root / f"data/reviews/{key}.json"
        attempts_due += 2 - len(load(path)["retries"]) if path.exists() else 2
    state_records = [load(path) for path in (root / "perks/_state").glob("*.json")]
    complete = sum("pending" not in r["coverage"].values() for r in state_records)
    benefits = sum(len(r["perks"]) for r in state_records)
    generic_state = sum(generic_evidence(r["perks"]).total() for r in state_records)
    topics = sum(v != "pending" for r in state_records for v in r["coverage"].values())
    primary_state = sum(generic_evidence(r["perks"], primary_only=True).total() for r in state_records)
    partner_only = Counter()
    partner_outages = 0
    for path in (root / "data/reviews").glob("*.json"):
        review = load(path)
        if review["status"] == "done":
            resolved = check_review(review, "done")
            partner_only[review["local_status"] if resolved else "pending"] += 1
            if not resolved and review.get("local_status") == "site_unreachable":
                partner_outages += 1
    access_pending = {k for k, s in pending if s not in ("done", "nothing_found") or
                      (root / "data/reviews" / (k + ".json")).exists()}
    rows = [
        ("1. Final library statuses", f"{final:,}", f"{size-final:,}",
         f"Missing files: {missing:,}. Provisional outages: {len(outages):,}. "
         f"Incomplete negative findings: {provisional_empty:,}."),
        ("2. Site coverage", f"{reviewed:,}", f"{size-reviewed:,}",
         f"{missing:,} missing and {len(pending):,} access or identity reviews open. Outstanding retry days: {attempts_due}."),
        ("3. Perk evidence", f"{perks+benefits:,} archive matches", f"{missing:,} systems and {204-topics} state topics to review",
         f"{audit['generic_perks']+generic_state:,} perks still cite the generic OverDrive prompt. Meaning checks remain open."),
        ("4. Card fields", f"{records:,} systems", f"{missing:,} systems",
         f"{known:,} quoted answers, {archived:,} checked against archived text. {unknown:,} records have all six answers unknown."),
        ("5. State and DC records", str(complete), str(51-complete),
         f"Files: {len(state_records)}. Topics reviewed: {topics}/204. Supported benefits: {benefits}."),
        ("6. Accuracy audits", "0 precision, 0 recall", "100 precision, 30 recall",
         "Awaiting a complete sampling frame and independent reviews."),
        ("7. README", "2 fields", "2 fields",
         "Counts and as-of date computed. Both measured figures pending."),
    ]
    lines = [
        "# Checkpoint 1 progress", "",
        f"Data as of **{day} UTC**. Checkpoint open. Counts reflect this repository snapshot only.",
        "Run `python3 scripts/progress.py` on the latest main to recount without changing files.",
        "The coordinator uses `--write` to refresh this report and the README together.", "",
        "| Condition | Done | Remaining | Blocker or detail |",
        "| --- | ---: | ---: | --- |",
        *(" | ".join(("", *row, "")).strip() for row in rows), "",
        "## Source identity audit", "",
        f"Checked {audit['checked']:,} records. {audit['verified']:,} have identity evidence for all content sources,",
        f"{audit['no_page']:,} document an access or discovery attempt without content, and",
        f"{audit['flagged']:,} still need source verification. These flagged records contain {audit['flagged_perks']:,} perks.",
        f"Across library and host pairs, {audit['proven_sites']:,} have matching evidence and {audit['pending_sites']:,} remain unresolved.", "",
        f"Confirmed wrong-library records: {audit['wrong_library']:,}. Incorrect location proofs withdrawn: {audit['location_evidence']:,} systems.",
        f"Systems with out-of-scope citations corrected: {audit['source_scope']:,}. Perks removed for identity errors: {audit['removed']:,}.",
        f"Perks re-cited for identity errors: {audit['recited']:,}. See the [correction log](../data/identity-corrections.json).",
        f"Of the corrected systems, {audit['withdrawn_all']:,} now have only an access finding. "
        "They remain outside verified reads.",
        f"Separate [state corrections](../data/state-corrections.json) affected {audit['states_corrected']:,} "
        f"of 51 jurisdictions. State perks removed: {audit['state_removed']:,}. Re-cited: {audit['state_recited']:,}.",
        "The number of additional errors among unresolved records is unknown. No accuracy sample has been drawn.",
        "See [the per-library files](../data/identities) for exact URLs and [the rules](SCHEMA.md#source-identity) for proof requirements.",
        "Records with unresolved sources are excluded from local reads. Their archived claims remain under review.", "",
        "## Library records by shard", "",
        "| Shard | Assigned | Files | Read | Missing files | Identity pending |",
        "| --- | ---: | ---: | ---: | ---: | ---: |",
        *(f"| {i} | {total[i]:,} | {seen[i]:,} | {read[i]:,} | {total[i]-seen[i]:,} | {audit[i]:,} |"
          for i in sorted(total)),
        f"| **All** | {size:,} | {records:,} | {visited:,} | {missing:,} | {audit['flagged']:,} |", "",
        " · ".join(f"`{s}` {statuses[s]:,}" for s in sorted(STATUSES)), "",
        "## Evidence checks", "",
        f"The generic OverDrive card prompt remains in {audit['generic_perks']:,} local perks",
        f"across {audit['generic_records']:,} systems. It is the primary quote for {audit['generic_primary']:,},",
        f"including {audit['generic_magazines']:,} magazine or newspaper perks. Another",
        f"{audit['generic_perks']-audit['generic_primary']:,} cite it only as additional evidence.",
        f"Of {generic_state:,} state perks citing the same prompt, {primary_state:,} use it as the primary quote.",
        "Each perk counts once even if the sentence appears in multiple citations.",
        "These counts cover one known sentence. Other repeated quotes still need review.", "",
        "The offline validator checks source URLs and dates. It matches all perk quotes",
        "and archived card quotes to saved text after normalizing whitespace. A match cannot establish that a claim",
        "is true. [Independent audits](ACCURACY.md) test meaning and missed benefits separately.",
        "A read requires a content page. Flagged title-only or navigation-only visits stay unread.",
        f"Partner evidence supports benefits for {partner_only.total()} systems without a substantive local read.",
        f"Of these, {partner_only['no_website']} have no identifiable local website,",
        f"{partner_only['site_unreachable']} remained unreachable after retries and",
        f"{partner_only['pending']} still need local review. These systems stay outside the read count.",
        f"Of the {len(outages)} provisional outages, {partner_outages} have partner evidence.",
        "A `nothing_found` record with an open access or identity review remains provisional.",
        "A missing website, blocked visit or outage",
        "requires individual site review. Outages also remain provisional for condition 1 until",
        "two later, distinct UTC retry days are documented.", "",
        "## Coordinator follow-up", "",
        *([follow_up(root, key, status) for key, status in pending if key in access_pending] or ["No access exceptions recorded yet."]),
        "",
    ]
    summary = f"""**Data as of {day} UTC** · {size:,} systems listed · {records:,} records · {visited:,} libraries read · {perks:,} local perks documented.

State and DC research covers {topics} of 204 topics with {benefits} documented benefits.

Precision and recall are **not yet measured**. See the [audit plan](docs/ACCURACY.md)
and [checkpoint counts](docs/PROGRESS.md). Missing records are pending. A record
counts as read after a substantive local review with source identity evidence.
{audit['flagged']:,} records still need identity checks. Their {audit['flagged_perks']:,} local perks are included in the inventory above.
Partner-only findings, unresolved identities and access failures are excluded from reads."""
    return "\n".join(lines), summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="update PROGRESS.md and README.md")
    args = parser.parse_args()
    validate(ROOT)
    report, summary = render(ROOT, datetime.now(timezone.utc).date())
    print(report)
    if args.write:
        readme = ROOT / "README.md"
        prefix, rest = readme.read_text().split("<!-- coverage:start -->")
        _, suffix = rest.split("<!-- coverage:end -->")
        readme.write_text(prefix + "<!-- coverage:start -->\n" + summary
                          + "\n<!-- coverage:end -->" + suffix)
        (ROOT / "docs/PROGRESS.md").write_text(report)


if __name__ == "__main__":
    main()
