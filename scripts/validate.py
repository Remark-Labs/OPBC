"""Offline census checks. Run from any directory with Python 3.11+."""
import gzip
import hashlib
import json
import sys
from collections import Counter
from datetime import date, datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
JURISDICTIONS = set("""AL AK AZ AR CA CO CT DE DC FL GA HI ID IL IN IA KS KY LA ME MD MA MI
MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY""".split())
TOPICS = {"databases", "park_passes", "shared_ebooks", "reciprocal_cards"}
CARD = {"residents", "non_residents", "non_resident_fee", "statewide", "reciprocal", "online_signup"}
STATUSES = {"done", "no_website", "site_unreachable", "blocked_by_robots", "nothing_found"}
TYPES = set("""museum_and_attraction_passes park_passes library_of_things hotspots_and_devices
ebooks_and_audiobooks streaming_video_and_music newspapers_and_magazines online_learning_and_tutoring
research_and_reference_databases makerspace_and_equipment rooms_and_spaces in_person_services
local_discounts_and_partnerships seed_library interlibrary_loan public_computers_and_wifi
document_services borrowing_holds_and_fines delivery_and_pickup accessible_reading_and_technology other""".split())


def require(condition, message):
    if not condition:
        raise ValueError(message)


def unique_object(pairs):
    obj = dict(pairs)
    require(len(obj) == len(pairs), "duplicate JSON key")
    return obj


def load(path):
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_object)


def fields(obj, expected):
    require(isinstance(obj, dict), "expected an object")
    diff = obj.keys() ^ set(expected)
    require(not diff, f"missing or unexpected fields: {sorted(diff)}")


def text(value, label):
    require(isinstance(value, str) and value.strip(), f"expected nonblank {label}")


def page_key(obj):
    url, day = obj["url"], obj["date_read"]
    text(url, "url")
    parsed = urlsplit(url)
    require(parsed.scheme in {"http", "https"} and parsed.hostname and not parsed.username
            and not any(c.isspace() for c in url), f"invalid source URL: {url}")
    text(day, "date_read")
    require(date.fromisoformat(day).isoformat() == day, "expected YYYY-MM-DD")
    return url, day


def check_record(record, directory):
    fields(record, {"status", "card", "perks", "pages_read"})
    status = record["status"]
    require(status in STATUSES, "invalid status")
    require(isinstance(record["perks"], list), "perks must be an array")
    require(bool(record["perks"]) == (status == "done"), "only done has one or more perks")
    require(isinstance(record["pages_read"], list), "pages_read must be an array")
    pages = {}
    for page in record["pages_read"]:
        fields(page, {"url", "date_read", "snapshot"})
        key = page_key(page)
        require(key not in pages, "duplicate page and date")
        snapshot = page["snapshot"]
        if snapshot is not None:
            text(snapshot, "snapshot")
            require(Path(snapshot).name == snapshot and snapshot.endswith(".txt.gz"),
                    "expected .txt.gz basename")
            path = directory / snapshot
            require(path.resolve().is_relative_to(directory.resolve()) and not path.is_symlink(),
                    "unsafe snapshot path")
            with gzip.open(path, "rt", encoding="utf-8") as source:
                snapshot = " ".join(source.read().split())
            require(snapshot, "empty snapshot")
        pages[key] = snapshot
    require(status != "nothing_found" or pages, "nothing_found needs pages read")
    require(status != "no_website" or not pages, "no_website cannot have pages read")

    fields(record["card"], CARD)
    for key, claim in record["card"].items():
        if claim == "unknown":
            continue
        fields(claim, {"details", "quote", "url", "date_read"})
        text(claim["details"], key)
        text(claim["quote"], "card quote")
        source = page_key(claim)
        require(source in pages, f"{key} source missing from pages_read")
        if pages[source] is not None:
            require(" ".join(claim["quote"].split()) in pages[source],
                    f"{key} card quote missing from snapshot")
    for perk in record["perks"]:
        required = {"type", "name", "details", "limits", "restrictions", "quote", "url", "date_read"}
        require(isinstance(perk, dict), "expected perk object")
        if "additional_sources" in perk:
            required.add("additional_sources")
        fields(perk, required)
        require(perk["type"] in TYPES, "unknown perk type")
        for key in ("name", "details", "limits", "restrictions", "quote"):
            text(perk[key], key)
        if perk["type"] in {"ebooks_and_audiobooks", "streaming_video_and_music"}:
            service = "".join(perk["name"].casefold().split())
            require(service not in {"boundless", "axis360"},
                    "retired digital service (Boundless / Axis 360)")
        extra = perk.get("additional_sources", [])
        require(isinstance(extra, list) and ("additional_sources" not in perk or extra),
                "additional_sources must be a nonempty list when supplied")
        seen = set()
        for citation in [perk, *extra]:
            if citation is not perk:
                fields(citation, {"quote", "url", "date_read"})
                text(citation["quote"], "additional source quote")
            key = page_key(citation)
            body = pages.get(key)
            require(body, "perk needs a matching page and snapshot")
            quote = " ".join(citation["quote"].split())
            require(quote in body, "quote missing from snapshot")
            require((key, quote) not in seen, "duplicate citation")
            seen.add((key, quote))


def check_state(record, directory):
    fields(record, {"coverage", "perks", "pages_read"})
    fields(record["coverage"], TOPICS)
    require(isinstance(record["perks"], list) and record["perks"], "expected state benefits")
    require(all(v in {"documented", "not_found", "pending"} for v in record["coverage"].values()),
            "invalid topic disposition")
    stripped = []
    topics = set()
    for perk in record["perks"]:
        require(isinstance(perk, dict) and "topic" in perk and "scope" in perk,
                "state perks require topic and scope")
        text(perk["scope"], "program scope")
        topics.add(perk["topic"])
        stripped.append({k: v for k, v in perk.items() if k not in {"topic", "scope"}})
    require(topics == {k for k, v in record["coverage"].items() if v == "documented"},
            "documented topics must match state perks")
    check_record(dict(status="done", card=dict.fromkeys(CARD, "unknown"),
                      perks=stripped, pages_read=record["pages_read"]), directory)


def check_review(review, status):
    required = {"status", "url", "date_read", "details", "retries"}
    if "local_status" in review:
        required.add("local_status")
        require(status == "done" and review["local_status"] in
                {"no_website", "blocked_by_robots", "nothing_found", "site_unreachable"},
                "local_status requires a partner-supported record and a local site finding")
    fields(review, required)
    require(review["status"] == status and status in {"site_unreachable", "no_website", "nothing_found", "done"},
            "review must match a site exception")
    _, initial = page_key(review)
    text(review["details"], "initial evidence")
    require(isinstance(review["retries"], list), "expected retry list")
    today = datetime.now(timezone.utc).date().isoformat()
    require(initial <= today, "future review")
    local_status = review.get("local_status", status)
    previous = initial
    for attempt in review["retries"]:
        fields(attempt, {"url", "date_read", "details"})
        _, day = page_key(attempt)
        text(attempt["details"], "failure observed")
        require(local_status == "site_unreachable" and previous < day <= today,
                "retries require distinct later days in chronological order")
        previous = day
    return local_status == "no_website" or len(review["retries"]) >= 2


def check_corrections(changes, roster):
    require(isinstance(changes, list), "expected an identity correction log")
    seen = set()
    withdrawn = set()
    for row in changes:
        fields(row, {"id", "kind", "source", "reason", "removed", "recited"})
        key = row["id"]
        require(key in roster, "unknown library in identity corrections")
        kind = row["kind"]
        require(kind in {"wrong_library", "location_evidence", "source_scope"},
                "unknown identity correction kind")
        text(row["reason"], "identity correction explanation")
        url = row["source"]
        text(url, "identity correction source")
        parsed = urlsplit(url)
        require(parsed.scheme in {"http", "https"} and parsed.hostname and not parsed.username
                and not any(c.isspace() for c in url), "invalid corrected URL")
        item = key, kind, url
        require(item not in seen, "duplicate identity correction")
        seen.add(item)
        for field in ("removed", "recited"):
            require(type(row[field]) is int and row[field] >= 0, "invalid correction count")
        if kind == "location_evidence":
            withdrawn.add((key, url))
    return withdrawn


def validate(root):
    if __package__:
        from .identity import baseline, check_identity, identity_path, name_counts, partner_registry, withdrawal_index
    else:
        from identity import baseline, check_identity, identity_path, name_counts, partner_registry, withdrawal_index
    legacy = baseline(root)
    withdrawals = withdrawal_index(root)
    taxonomy = load(root / "data/taxonomy.json")
    fields(taxonomy, TYPES)
    for entry in taxonomy.values():
        fields(entry, {"definition", "examples", "services"})
        text(entry["definition"], "definition")
        for k in ("examples", "services"):
            require(isinstance(entry[k], list) and entry[k], f"expected {k}")
            for value in entry[k]:
                text(value, k)
    libraries = load(root / "data/libraries.json")
    roster = {lib["id"]: lib for lib in libraries}
    withdrawn = check_corrections(load(root / "data/identity-corrections.json"), roster)
    state_changes = load(root / "data/state-corrections.json")
    check_corrections(state_changes, JURISDICTIONS)
    for change in state_changes:
        require(change["kind"] == "source_scope" and
                (root / "perks/_state" / (change["id"] + ".json")).is_file(),
                "expected a source correction for a recorded jurisdiction")
    rules, names = partner_registry(root), name_counts(libraries)
    office_file = root / "data/survey-addresses.json"
    require(hashlib.sha256(office_file.read_bytes()).hexdigest() ==
            "b17ce095f00031256f72dbd7676f435746f1f0ce4925798a93b4473b68e45abe",
            "administrative addresses must match the FY2024 survey extract")
    offices = load(office_file)
    require(offices.keys() == roster.keys(), "survey address IDs differ from roster")
    phone_sources = {
        "IL": ("illinois-phones.json", "b44b22fd210b5ead108b1ef8a885de422fa37ddeffede631be596e474ffa7be9"),
        "MI": ("michigan-phones.json", "50f6799443f6e35f6a789da39f6347fab35a820c797ef51942139829274f2be5"),
        "MN": ("minnesota-phones.json", "752e0a242ce849f06152b38c13a85adedc22201f00e029cc5ec2b69d536e2e47"),
        "NH": ("new-hampshire-phones.json", "7626a918519365d3e31eba9e6a9489d1364bfc78287ff00c96143b53da4775cf"),
        "NV": ("nevada-phones.json", "d9728059f3f06a4b09ca982555a5d6245af98dd9f79d70a99a66ce2ed775babf"),
        "NY": ("new-york-phones.json", "04c0c096d2fcea01218b854d77904818014570781f5cd5aed699214e33311146"),
    }
    for state, (filename, expected) in phone_sources.items():
        phone_file = root / "data" / filename
        require(hashlib.sha256(phone_file.read_bytes()).hexdigest() == expected,
                f"{state} office phones must match the FY2024 survey")
        phones = load(phone_file)
        require(phones.keys() == {k for k in roster if roster[k]["state"] == state},
                f"{state} phone IDs differ")
        for key, phone in phones.items():
            offices[key]["phone"] = phone
    montana = root / "data/montana-survey.json"
    require(hashlib.sha256(montana.read_bytes()).hexdigest() ==
            "eb48fec61e5662c6289808ff5d7e3cfeb00374a7e801153debc989a5bc010e7f",
            "Montana IDs and phones must match the FY2024 survey")
    contacts = load(montana)
    require(contacts.keys() == {k for k in roster if roster[k]["state"] == "MT"}, "Montana survey keys differ")
    for key, row in contacts.items():
        offices[key].update(row)
    aliases = load(root / "data/identity-aliases.json")
    for key, alias in aliases.items():
        require(key in roster, "unknown library alias")
        fields(alias, {"name", "url", "address", "zip"})
        require(all(alias[field] == offices[key][field] for field in ("address", "zip")),
                f"{key} alias must use the survey address and ZIP")
        for field in alias:
            text(alias[field], field)
    states = {lib["id"]: lib["state"] for lib in libraries}
    require(len(libraries) == len(states) == 9249 and list(states) == sorted(states),
            "expected 9,249 unique, sorted library IDs")
    assignments = Counter()
    for i in range(1, 7):
        codes = (root / f"shards/shard-{i}.txt").read_text().splitlines()
        require(codes, f"empty shard {i}")
        assignments.update(codes)
    require(assignments == Counter(set(states.values())), "shards must partition all jurisdictions")

    errors = []
    count = 0
    for path in sorted((root / "perks").rglob("*")):
        if path.is_dir() and not path.is_symlink():
            continue
        try:
            if path.parent == root / "perks/_state":
                require(path.stem in JURISDICTIONS and path.suffix == ".json"
                        and not path.is_symlink(), "invalid state record path")
                check_state(load(path), root / "pages/_state" / path.stem)
                continue
            state = states.get(path.stem)
            require(state and path == root / "perks" / state / f"{path.stem}.json"
                    and not path.is_symlink(), "expected perks/<state>/<id>.json from roster")
            folder = root / "pages" / state / path.stem
            record = load(path)
            check_record(record, folder)
            lib = roster[path.stem]
            identity_file = identity_path(root, lib)
            require(identity_file.is_file() and not identity_file.is_symlink(),
                    "missing source identity file")
            identity = load(identity_file)
            check_identity(lib, record, identity, folder, legacy.get(path.stem), rules, names, aliases,
                           withdrawn=withdrawn, permitted=withdrawals.get(path.stem, ()), office=offices[path.stem])
            if (any(rules.get(p["url"], {}).get("match") in {"state_members", "survey_directory"}
                    for p in identity["proofs"]) and
                    not any(p["role"] == "library" for p in identity["proofs"])):
                review_path = root / "data/reviews" / path.name
                require(review_path.is_file() and "local_status" in load(review_path),
                        "partner membership alone requires a local access review")
            if (any(("website" in p or p["url"] == "https://nsla.nv.gov/find-a-library-directory"
                     or "table_section" in rules.get(p["url"], {}) or
                     rules.get(p["url"], {}).get("match") == "office_row" or
                     rules.get(p["url"], {}).get("match") in {"state_offices", "state_counties", "county_offices"}) and "linked_to" not in p
                    for p in identity["proofs"]) and not any(
                        p["role"] == "library" for p in identity["proofs"])):
                require((root / "data/reviews" / path.name).is_file(),
                        "state listing alone requires a local access review")
            require(all((path.stem, p["url"]) not in withdrawn for p in identity["proofs"]),
                    "withdrawn location proof reused as identity evidence")
            count += 1
        except (ValueError, TypeError, OSError, EOFError) as exc:
            errors.append(f"{path.relative_to(root)}: {exc}")
    for path in (root / "data/identities").rglob("*.json"):
        require(path.stem in roster and path == identity_path(root, roster[path.stem])
                and (root / "perks" / states[path.stem] / path.name).is_file(), "orphan identity file")
    for path in sorted((root / "data/reviews").glob("*.json")):
        state = states.get(path.stem)
        require(state and not path.is_symlink(), "invalid review path")
        record = load(root / "perks" / state / path.name)
        check_review(load(path), record["status"])
    require(not errors, "\n".join(errors))
    print(f"{len(states)} libraries, {count} records validated")


if __name__ == "__main__":
    try:
        validate(ROOT)
    except (ValueError, TypeError, OSError) as exc:
        sys.exit(str(exc))
