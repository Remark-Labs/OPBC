"""Per-library attribution, checked offline against the roster and saved text."""
import gzip
import hashlib
import json
import re
import unicodedata
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

if __package__:
    from .validate import fields, load, page_key, require, text
else:
    from validate import fields, load, page_key, require, text

STATE_NAMES = dict(row.split(" ", 1) for row in """AK Alaska
AL Alabama
AR Arkansas
AS American Samoa
AZ Arizona
CA California
CO Colorado
CT Connecticut
DC District of Columbia
DE Delaware
FL Florida
GA Georgia
GU Guam
HI Hawaii
IA Iowa
ID Idaho
IL Illinois
IN Indiana
KS Kansas
KY Kentucky
LA Louisiana
MA Massachusetts
MD Maryland
ME Maine
MI Michigan
MN Minnesota
MO Missouri
MP Northern Mariana Islands
MS Mississippi
MT Montana
NC North Carolina
ND North Dakota
NE Nebraska
NH New Hampshire
NJ New Jersey
NM New Mexico
NV Nevada
NY New York
OH Ohio
OK Oklahoma
OR Oregon
PA Pennsylvania
PR Puerto Rico
RI Rhode Island
SC South Carolina
SD South Dakota
TN Tennessee
TX Texas
UT Utah
VA Virginia
VI Virgin Islands
VT Vermont
WA Washington
WI Wisconsin
WV West Virginia
WY Wyoming""".splitlines())


def space(s):
    return " ".join(s.split())


def plain(s):
    return "".join(c for c in unicodedata.normalize("NFD", s) if not unicodedata.combining(c))


def words(s):
    return re.findall(r"[a-z0-9]+", plain(s.casefold().replace("&", " and ")))


def location_re(lib):
    city = r"[\W_]+".join(map(re.escape, words(lib["city"])))
    st = lib["state"]
    # A lowercase preposition such as 'in', 'or' or 'me' is not a state code.
    return re.compile(r"(?<!\w)(?i:" + city + r")[\s,./|·–—-]+(?:" + st +
                      r"|(?i:" + STATE_NAMES[st] + r"))(?!\w)")


def name_re(lib):
    name = r"[\W_]+".join("(?:and|&)" if word == "and" else re.escape(word)
                          for word in words(lib["name"]))
    return re.compile(r"(?<!\w)" + name + r"(?!\w)", re.I)


def host(url):
    return urlsplit(url).netloc.lower()


def sites(record):
    result = defaultdict(list)
    for page in record["pages_read"]:
        result[host(page["url"])].append(page["url"])
    return dict(result)


def tenant(url):
    parsed = urlsplit(url)
    parts = parsed.path.strip("/").split("/")
    if parsed.hostname == "sites.google.com":
        return parts[:2]
    if parsed.hostname and parsed.hostname.endswith(".youseemore.com"):
        return parts[:1]
    if parsed.hostname in ("www.facebook.com", "www.instagram.com", "www.youtube.com"):
        return parts[:1]
    return []


SOUTHERN_TIER = "https://stls.overdrive.com/support/card"
STLS_GUIDE = "https://stls.libguides.com/digitalresources"
NY_OFFICES = "https://publiclibraries.com/state/new-york/"
WAYLAND = "https://waylandfreelibrary.org/"


# These identity-only lists require a separate, named program member.
DIRECTORIES = {"state_offices", "state_counties", "county_offices", "office_row"}


def partner_registry(root):
    partners = load(root / "data/partners.json")
    for url, rule in partners.items():
        program = rule.get("match") == "program"
        required = {"role", "state", "heading", "match"}
        if rule["match"] == "member_office":
            required |= {"labels", "sources"}
            require(rule["state"] == "IL" and rule["role"] in {"parent", "vendor"}
                    and isinstance(rule["labels"], dict) and rule["labels"]
                    and isinstance(rule["sources"], list) and url in rule["sources"]
                    and all(host(u) == host(url) for u in rule["sources"]), "invalid member office registry")
            for key, label in rule["labels"].items():
                require(re.fullmatch(r"IL[0-9]{4}", key), "expected Illinois system")
                text(label, "reviewed partner label")
        if rule["match"] == "department_menu":
            required |= {"system", "links"}
            require(rule["role"] == "parent" and re.fullmatch(r"MT\d{4}", rule["system"])
                    and rule["state"] == "MT" and url.startswith("https://")
                    and isinstance(rule["links"], dict) and rule["links"], "expected a library department menu")
            for link, label in rule["links"].items():
                text(label, "library menu item")
                require(link.startswith("https://") and host(link) == host(url) and link != url,
                        "department menu must stay on the county website")
        if rule["match"] == "collection":
            required |= {"membership_urls", "quote", "service", "types"}
            members = rule["membership_urls"]
            require(rule["role"] == "vendor" and isinstance(members, list) and members
                    and all(partners.get(u, {}).get("match") == "name"
                            and partners[u]["role"] == "vendor" and partners[u]["state"] == rule["state"]
                            for u in members), "collection needs named participant lists")
            require(rule["state"] in STATE_NAMES and isinstance(rule["types"], list) and rule["types"],
                    "expected collection state and types")
            state = load(root / "perks/_state" / (rule["state"] + ".json"))
            require(set(rule["types"]) == {p["type"] for p in state["perks"] if p["url"] == url
                    and p["quote"] == rule["quote"] and p["name"] == rule["service"]},
                    "collection statement differs from the state record")
        if rule["match"] == "office_row":
            required.add("vendor_urls")
            require(rule["role"] == "directory" and rule["state"] in STATE_NAMES
                    and rule["heading"] == STATE_NAMES[rule["state"]] + " Public Libraries",
                    "office row needs its state directory heading")
        elif rule["match"] == "county_offices":
            required.add("vendor_urls")
            require(rule["role"] == "directory" and host(url).endswith(".gov"),
                    "county directory needs a government source")
        elif rule["role"] == "directory" or rule["match"] == "survey_directory":
            required |= {"state_url", "vendor_urls"}
            require(rule["role"] == "directory" and rule["match"] == "survey_directory",
                    "directory must be identity-only")
            state = partners.get(rule["state_url"], {})
            require(state.get("role") in {"state_library", "association"} and state.get("state") == rule["state"]
                    and state.get("match") == "name", "directory needs a state name list")
        if rule["role"] == "association":
            require(rule["match"] == "name" and STATE_NAMES.get(rule["state"], "") in rule["heading"],
                    "association must be a statewide name list")
        if rule["match"] in {"state_offices", "state_counties"}:
            required.add("vendor_urls")
            require(rule["role"] == "state_library" and rule["state"] in STATE_NAMES
                    and STATE_NAMES[rule["state"]] in rule["heading"], "expected official state office list")
        if "office_section" in rule:
            required.add("office_section")
            require(rule["match"] == "state_offices", "only official offices can use a list section")
            text(rule["office_section"], "official list section")
        if "table_section" in rule:
            required |= {"table_section", "vendor_urls"}
            text(rule["table_section"], "participation table section")
            require(rule["match"] == "name_city" and rule["role"] == "state_library"
                    and rule["state"] in STATE_NAMES and STATE_NAMES[rule["state"]] in rule["heading"],
                    "participation table needs a state heading and name and city rows")
        if "vendor_urls" in required:
            vendors = rule.get("vendor_urls")
            require(isinstance(vendors, list) and vendors and all(isinstance(v, str) for v in vendors)
                    and len(set(vendors)) == len(vendors), "expected distinct vendor URLs")
            for target in vendors:
                named = partners.get(target, {})
                require(named.get("state") == rule["state"] and (
                        (named.get("role") == "vendor" and named.get("match") == "name") or
                        (rule["match"] == "office_row" and named.get("match") == "member_office")),
                        "expected named participants for the same state")
        if rule["match"] == "state_members":
            required.add("section")
            require(rule["role"] == "state_library" and rule["state"] in STATE_NAMES
                    and STATE_NAMES[rule["state"]] in rule["heading"],
                    "state membership heading must identify the state")
            text(rule["section"], "public library section")
        if rule["match"] == "statewide":
            required |= {"service", "type", "quote"}
            require(rule["role"] == "state_library" and rule["state"] in STATE_NAMES,
                    "expected state library program")
            text(rule["service"], "state program service")
            text(rule["quote"], "state program quote")
            state = load(root / "perks" / "_state" / (rule["state"] + ".json"))
            require("statewide" in words(rule["quote"]) and any(
                p["url"] == url and p["name"] == rule["service"]
                and p["type"] == rule["type"] and p["quote"] == rule["quote"]
                for p in state["perks"]), "state program missing from state record")
        if rule["match"] == "card_acceptance":
            required |= {"provider", "quote"}
            key = rule["provider"]
            require(rule["role"] == "vendor" and re.fullmatch(r"[A-Z]{2}\d{4}", key)
                    and key[:2] == rule["state"], "invalid card provider")
            lender = load(root / "perks" / key[:2] / (key + ".json"))
            identity = load(root / "data/identities" / key[:2] / (key + ".json"))
            card = lender["card"]["reciprocal"]
            require(isinstance(card, dict) and card["url"] == url and card["quote"] == rule["quote"]
                    and not identity["unresolved"] and any(
                        p["role"] == "library" and url in p["sources"] for p in identity["proofs"]),
                    "provider must confirm its own reciprocal card policy")
        if "member_labels" in rule:
            required.add("member_labels")
            collections = {
                "MN": {"https://selco.overdrive.com/support/card", "https://tds.overdrive.com/support/card",
                       "https://arrowhead.overdrive.com/support/card", PLUM_CREEK},
                "NH": {NH_DOWNLOADS},
            }
            require(rule["match"] == "name" and rule["role"] == "vendor"
                    and url in collections.get(rule["state"], set()), "unexpected collection for member labels")
            labels = rule["member_labels"]
            require(isinstance(labels, dict) and labels, "missing reviewed labels")
            for key, entry in labels.items():
                fields(entry, {"name", "local_url"})
                require(re.fullmatch(rule["state"] + "[0-9]{4}", key) and entry["local_url"].startswith("https://")
                        and host(entry["local_url"]) != host(url), "expected independent library page")
                text(entry["name"], "provider entry")
            require(len({e["name"].casefold() for e in labels.values()}) == len(labels),
                    "provider entry assigned twice")
        if "city_prefix" in rule:
            required.add("city_prefix")
            require(rule["role"] == "vendor" and rule["match"] == "name"
                    and rule["city_prefix"] is True, "invalid city prefix rule")
        if "county_suffix" in rule:
            required.add("county_suffix")
            require(rule["role"] == "vendor" and rule["match"] == "name"
                    and rule["county_suffix"] is True, "invalid county suffix rule")
        if "directory_prefix" in rule:
            required |= {"directory_prefix", "entry_type"}
            prefix = rule["directory_prefix"]
            require(rule["role"] == "state_library" and rule["match"] == "name_city"
                    and prefix.startswith("https://") and host(prefix) == host(url)
                    and prefix.endswith("="), "invalid official directory prefix")
            text(rule["entry_type"], "directory membership type")
        fields(rule, required | ({"membership_url"} if program else set()))
        require(rule["role"] in {"state_library", "vendor", "parent", "directory", "association"}
                and rule["state"] in STATE_NAMES,
                "expected partner role and jurisdiction")
        text(rule["heading"], "specific partner page heading")
        require(rule["match"] in {"name", "name_city", "joined_name_city", "program", "statewide", "state_members",
                                  "survey_directory", "card_acceptance", "department_menu", "collection", "member_office", *DIRECTORIES},
                "unknown partner match")
        if program:
            member = partners.get(rule["membership_url"], {})
            if rule["role"] == "parent":
                require(rule["state"] == "NY" and rule["membership_url"] == SOUTHERN_TIER
                        and member.get("role") == "vendor" and member.get("match") == "name"
                        and host(url) == "stls.libguides.com" and "Southern Tier Library System" in rule["heading"]
                        and "Southern Tier Library System" in member["heading"], "unrelated Southern Tier guide")
            else:
                require(rule["role"] == "state_library", "invalid program operator")
            require(member.get("state") == rule["state"] and member.get("match") in
                    {"name", "name_city", "state_members"}, "missing named membership list")
    # Reuse the state record's dated program statements as the reference
    # for the exact partner lists. They cannot establish local membership.
    michigan = load(root / "perks/_state/MI.json")
    for perk in michigan["perks"]:
        if perk["name"] == "OverDrive partner borrowing":
            for citation in [perk, *perk.get("additional_sources", [])]:
                rule = partners.get(citation["url"], {})
                if rule.get("state") == "MI" and rule["match"] == "name":
                    rule["partner_statement"] = citation["quote"]
    return partners


def name_key(lib):
    tokens = words(lib["name"])
    if tokens and tokens[0] == "saint":
        tokens[0] = "st"
    return lib["state"], tuple(tokens)


def name_counts(libraries):
    return Counter(name_key(lib) for lib in libraries)


def member_tokens(name):
    ignored = {"public", "free", "community", "carnegie", "library"}
    return [w for w in words(name) if w not in ignored]


def check_link(proof, lib, lines, rules, anchors, names, aliases):
    url = proof["url"]
    rule = rules.get(url)
    require(rule and proof["role"] == rule["role"] and lib["state"] == rule["state"],
            "wrong jurisdiction or unregistered partner")
    require(proof["sources"] == [url], "linked proof covers only the registered page")
    require(rule["heading"] in lines, "partner heading missing")
    target = proof["linked_to"]
    if rule["match"] == "collection":
        block = "\n" + "\n".join(lines) + "\n"
        require(target in rule["membership_urls"] and "\n" + rule["quote"] + "\n" in block,
                "collection needs the registered membership list and exact statement")
        return
    if "member_name" in proof:
        # An alternate label must appear in the local proof too. Check
        # that snapshot only after its path and host have been validated.
        label = proof["member_name"]
        text(label, "member name")
        require(anchors.get(target) == "library" and rule["match"] in {"name", "name_city"}
                and names.get(name_key(lib)) == 1, "alternate member name needs a unique local system")
        other = dict(lib, name=label)
        require(name_key(other) not in names, "alternate member name collides with a roster system")
        if url == SOUTHERN_TIER and lib["id"] == "NY0095":
            require(label == "Savona Free Library" and lib["city"] == "SAVONA"
                    and target == "https://benedekmemoriallibrary.org/"
                    and lines == [rule["heading"], label, target.rstrip("/")],
                    "Savona membership needs the provider link to Benedek Memorial Library")
        else:
            require(member_tokens(label) and member_tokens(label) == member_tokens(lib["name"])
                    and words(label)[-1] == "library", "alternate member name changes system identity")
        require(any(row == label and (rule["match"] == "name" or
                    (i + 1 < len(lines) and words(lines[i+1]) == words(lib["city"])))
                    and ("entry_type" not in rule or lines[i+2:i+3] == [rule["entry_type"]])
                    for i, row in enumerate(lines)), "expected exact alternate member row")
        return
    member = rules.get(rule["membership_url"], {}) if rule["match"] == "program" else rule
    if member.get("match") == "state_members":
        require(rule["match"] == "program" and target == rule["membership_url"]
                and anchors.get(target) == "state_library", "missing direct state membership row")
        return
    prefix = member.get("directory_prefix")
    from_directory = (prefix and anchors.get(target) == "state_library"
                      and target.startswith(prefix) and target[len(prefix):].isdecimal())
    directory = rules.get(target, {})
    survey = anchors.get(target) == "directory" and directory.get("match") == "survey_directory"
    listed = survey and url == directory["state_url"] and rule["match"] == "name"
    require(rule["role"] != "association" or listed, "association needs the survey directory")
    # Geography alone never proves a benefit. Check the provider's unique
    # name row here, even when a separate program page describes the offer.
    state_list = (anchors.get(target) == "state_library" and "table_section" in directory)
    government = (directory.get("match") in DIRECTORIES and anchors.get(target) == directory["role"])
    from_table = ((state_list or survey or government)
                  and rule.get("membership_url", url) in directory["vendor_urls"]
                  and member.get("match") == "name" and member.get("role") == "vendor")
    aspen_vendor = (target.startswith(ASPEN) and anchors.get(target) == "state_library"
                    and rule["role"] == "vendor" and rule["match"] == "name")
    require(anchors.get(target) == "library" or from_directory or listed or from_table or aspen_vendor,
            "partner lacks a direct local identity or approved state directory entry")
    if rule["match"] == "card_acceptance":
        require(rule["provider"] != lib["id"] and rule["quote"] in lines
                and name_re(lib).search(plain(rule["quote"])) and names.get(name_key(lib)) == 1,
                "card acceptance must name this library")
        return
    if rule["match"] == "statewide":
        require(rule["quote"] in lines, "statewide service quote missing")
        return
    if rule["match"] == "program":
        # This page explains the program. The separately validated directory
        # entry establishes participation in that particular program.
        return
    if rule["match"] == "name":
        require(names.get(name_key(lib)) == 1, "ambiguous member name within this state")
        alias = aliases.get(lib["id"], {})
        reviewed = rule.get("member_labels", {}).get(lib["id"])
        if reviewed:
            label = reviewed["name"]
            if url == NH_DOWNLOADS:
                # Patten-North Haverhill Library is the only NH system whose
                # name contains Patten. Only the exact survey town is omitted.
                require(lib["id"] == "NH0221" and directory.get("match") == "office_row"
                        and target == reviewed["local_url"] and label == "Patten Library" and label in lines
                        and words(lib["name"]) == ["patten", *words(lib["city"]), "library"]
                        and sum(n for (state, tokens), n in names.items()
                                if state == "NH" and "patten" in tokens) == 1,
                        "Patten needs the unique name and independent North Haverhill office")
                return
            if url == PLUM_CREEK:
                full, city = words(lib["name"]), words(lib["city"])
                require(directory.get("match") == "office_row" and target == reviewed["local_url"]
                        and label in lines and name_key(dict(lib, name=label)) not in names
                        and (words(label) == full + city or city + words(label) == full),
                        "Plum Creek spelling must preserve the name and office city")
                return
            if rule.get("county_suffix") and label.endswith(" Co.)"):
                require(label.casefold().endswith(f" ({lib['county']} co.)".casefold()),
                        "reviewed entry has the wrong county")
            require(anchors.get(target) == "library" and target == reviewed["local_url"]
                    and label in lines and (name_key(dict(lib, name=label)) == name_key(lib)
                    or name_key(dict(lib, name=label)) not in names),
                    "reviewed participant needs its exact row and library page")
            return
        if directory.get("match") == "office_row" and alias.get("url") == target:
            label = alias["name"]
            require(label in lines and name_key(dict(lib, name=label)) not in names
                    and sum(words(a["name"]) == words(label) for a in aliases.values()
                            if a["url"] == target) == 1, "office alias missing or ambiguous on provider list")
            return
        if directory.get("match") == "state_offices" and alias.get("url") == target:
            label = alias["name"].removesuffix(" - Main Library")
            same_name = sum(words(a["name"].removesuffix(" - Main Library")) == words(label)
                            for a in aliases.values() if a["url"] == target)
            require(label in lines and name_key(dict(lib, name=label)) not in names and same_name == 1,
                    "expected unique registered office name on provider list")
            return
    if from_directory and target.startswith(ASPEN) and rule["match"] == "name_city":
        alias = aliases.get(lib["id"], {})
        if alias.get("url") == target:
            require(any(row == alias["name"] and i + 2 < len(lines)
                        and words(lines[i+1]) == words(lib["city"])
                        and lines[i+2] == rule["entry_type"] == "Library - Public"
                        for i, row in enumerate(lines)), "missing public profile membership row")
            return
    if rule["match"] == "joined_name_city":
        # A flattened two-column table can have no whitespace at the cell boundary.
        row = (lib["name"] + lib["city"]).casefold()
        require(any(line.casefold() == row for line in lines), "no exact library and town row")
        return
    # Only accept a city prefix that matches the separately verified office.
    # Keep other towns and branch labels distinct from system membership.
    if directory.get("match") == "office_row" and lib["state"] == "MI" and rule["match"] == "name":
        if url == "https://tln.overdrive.com/support/card":
            expected = name_re(dict(lib, name=lib["city"] + " " + lib["name"]))
            if any(expected.fullmatch(plain(line)) for line in lines):
                return
        if url == "https://smdl.overdrive.com/support/card" and lib["id"] == "MI0220":
            if lib["city"] == "SAINT JOSEPH" and any(line.startswith("St. Joseph/") and
                    name_re(lib).fullmatch(plain(line.removeprefix("St. Joseph/"))) for line in lines):
                return
        if url == "https://tadl.overdrive.com/support/card" and lib["id"] == "MI0342":
            if any(name_re(dict(lib, name=lib["name"] + " - Main Library")).fullmatch(plain(line))
                   for line in lines):
                return
    for i, line in enumerate(lines):
        if rule.get("city_prefix"):
            prefix = lib["city"] + " - "
            if line.casefold().startswith(prefix.casefold()):
                line = line[len(prefix):]
        if rule.get("county_suffix") and lib.get("county"):
            suffix = " (" + lib["county"] + " Co.)"
            if line.casefold().endswith(suffix.casefold()):
                line = line[:-len(suffix)]
        if rule["match"] == "name" and words(lib["name"])[:1] == ["saint"]:
            line = re.sub(r"^St\.\s+", "Saint ", line, flags=re.I)
        if name_re(lib).fullmatch(plain(line)):
            if rule["match"] == "name":
                return
            if i + 1 < len(lines) and words(lines[i+1]) == words(lib["city"]):
                if "entry_type" not in rule or (i + 2 < len(lines) and lines[i+2] == rule["entry_type"]):
                    return
    raise ValueError("no exact member entry for this library")


def street(value):
    # Accept common written variants of the same street type, never a
    # different street number or a switch from Street to Avenue.
    forms = {"street": "st", "avenue": "ave", "road": "rd", "boulevard": "blvd",
             "place": "pl", "lane": "ln", "trail": "trl", "drive": "dr", "highway": "hwy",
             "north": "n", "south": "s",
             "east": "e", "west": "w", "northeast": "ne", "northwest": "nw",
             "southeast": "se", "southwest": "sw", "first": "1st", "second": "2nd",
             "third": "3rd", "fourth": "4th", "fifth": "5th", "sixth": "6th",
             "seventh": "7th", "eighth": "8th", "ninth": "9th", "tenth": "10th"}

    value = re.sub(r"\bhwy(?=\d)", "hwy ", value, flags=re.I)
    # Normalize only a leading written house number, never a street name.
    value = re.sub(r"^one(?=\s)", "1", value, flags=re.I)
    # Preserve hyphenated house numbers as a single token.
    value = plain(value.casefold().replace("&", " and ").replace("–", "-"))
    tokens = re.findall(r"[a-z0-9]+(?:-\d+)*", value)
    normalized = " ".join(forms.get(w, w) for w in tokens)
    return re.sub(r"\b([ns]) ([ew])\b", r"\1\2", normalized)


def check_office_row(proof, lib, lines, rule, office, aliases):
    """One flattened row. Reject branches, partial street matches and cross-row joins."""
    name, city = proof["name"], proof["location"]
    alias = aliases.get(lib["id"], {})
    require(office and proof["role"] == "directory" and rule["state"] == lib["state"]
            and proof["sources"] == [proof["url"]] and len(lines) == 3
            and lines[:2] == [rule["heading"], "LibraryAddressZIPCountyPhone"]
            and words(city) == words(lib["city"]), "expected one state directory row")
    require(name_re(lib).fullmatch(plain(name)) or (alias.get("url") == proof["url"]
            and alias["name"] == name and all(alias[k] == office[k] for k in ("address", "zip"))),
            "office row name differs from roster")
    prefix = ""
    if lib["id"] in {"MN0055", "MN0057"} and proof["url"] == "https://publiclibraries.com/state/minnesota/":
        # The two headquarters are marked as part of their county systems.
        # Retain the entire row, including the location label before the system name.
        prefix = {"MN0055": "Jackson County Central Library", "MN0057": "Marshall"}[lib["id"]] + "Part of "
    row = re.fullmatch(re.escape(prefix + name) + r"([^,]+), " + re.escape(city + office["zip"])
                       + r"([^()]+)(\(\d{3}\) \d{3}-\d{4})", lines[2])
    # The Illinois directory joins De Witt as Dewitt. Preserve every
    # letter of the county and the full street, ZIP and office phone.
    require(row and street(row[1]) == street(office["address"]) and street(row[1])
            and "".join(row[2].casefold().split()) == "".join(lib["county"].casefold().split())
            and re.sub(r"\D", "", row[3]) == office["phone"],
            "office row must match survey street, county, ZIP and phone")


def check_member_office(proof, lib, raw, rule, office, rules, anchors):
    """Match a reviewed partner label and one uninterrupted office block."""
    url, target = proof["url"], proof["linked_to"]
    directory = rules.get(target, {})
    name = rule["labels"].get(lib["id"])
    require(office and name and rule["role"] == proof["role"] and lib["state"] == rule["state"]
            and anchors.get(target) == "directory" and directory.get("match") == "office_row"
            and url in directory["vendor_urls"] and sorted(proof["sources"]) == sorted(rule["sources"])
            and "member_name" not in proof, "unregistered partner office or missing directory")
    lines = raw.strip().splitlines()
    require(lines and lines[0] == rule["heading"], "expected partner directory heading")
    if url == "https://www.museumadventure.org/libraries/":
        require(len(lines) >= 5 and lines[-4] == name, "expected one pass participant")
        address, place = lines[-3:-1]
        phone = lines[-1].removeprefix("Phone: ").split(" | ")[0]
    elif url == "https://firstcircuitil.org/court-community-directory/legal-help-centers/":
        require(len(lines) >= 5 and lines[-4] == name, "expected one legal help center")
        phone, address, place = lines[-3:]
    elif url == "https://share.illinoisheartland.org/connect/member-libraries":
        row = re.fullmatch(r"SMRP " + re.escape(name) + r" ZED ([^,]+), (.+) ([0-9-]+)", lines[-1])
        require(row, "expected complete SHARE member row")
        address, place, phone = row.groups()
    else:
        raise ValueError("unrecognized member office layout")
    # Two reviewed abbreviations apply only to these museum listings.
    # The independent directory must still give the full survey town and street.
    if url == "https://www.museumadventure.org/libraries/":
        if lib["id"] == "IL0329" and address == "801 School Avenue":
            address = "801 S School Avenue"
        if lib["id"] == "IL0146" and place == "Dundee IL, 60118":
            place = "East Dundee IL, 60118"
    match = re.fullmatch(r"(.+?),? ([0-9]{5})", place)
    require(match and match[2] == office["zip"] and location_re(lib).fullmatch(plain(match[1]))
            and street(address) == street(office["address"]) and street(address)
            and re.fullmatch(r"[0-9(). -]+", phone) and len(office["phone"]) == 10
            and re.sub(r"\D", "", phone) == office["phone"], "partner office differs from survey")


def check_alias(proof, lib, raw, aliases, office=None):
    alias = aliases.get(lib["id"])
    require(alias and proof["role"] == "library" and alias["url"] == proof["url"]
            and alias["name"] == proof["name"], "library name differs from roster")
    expected = street(alias["address"])
    actual = street(raw)
    if lib["id"] == "NH0163":
        require(office and proof["url"] == "https://www.chichesternh.org/1238/Library"
                and words(lib["name"]) == words(lib["city"]) + words(proof["name"])
                and len(office["phone"]) == 10 and re.search(
                    r"\b" + re.escape(alias["zip"]) + r"\s+Phone: " +
                    r"-?".join(office["phone"]) + r"(?!\d)", raw),
                "Chichester needs the survey phone immediately after the address")
    if lib["id"] == "MN0132":
        # The FAQ prints the city as part of the address rather than the title.
        require(office and proof["url"] == "https://meinderslibrary.com/faqs/"
                and words(lib["name"]) == words(lib["city"]) + words(proof["name"])
                and len(office["phone"]) == 10 and re.search(
                    r"(?<!\d)" + r"-?".join(office["phone"]) + r"(?!\d)", raw)
                and any(street(line) == "find " + street(proof["name"]) + " at " + expected +
                        " " + street(proof["location"]) for line in raw.splitlines()),
                "Meinders needs the survey street, city, state and phone on its FAQ")
        return
    if lib["id"] == "MN0099":
        require(office and len(office["phone"]) == 10 and re.search(
                re.escape(office["zip"]) + r"\s+Phone: " + r"-?".join(office["phone"]) + r"(?!\d)", raw),
                "Comfrey municipal page needs the survey ZIP and phone together")
    # These two Minnesota libraries place the survey direction after the
    # street type. Check the full address block and the adjoining phone.
    if lib["id"] in {"MN0086", "MN9024"}:
        number, direction, rest = expected.split(" ", 2)
        require(direction in {"se", "e"} and office and len(office["phone"]) == 10,
                "missing directional office evidence")
        displayed = f"{number} {rest} {direction}"
        contact = displayed + " " + street(proof["location"]) + " " + alias["zip"]
        require(re.search(r"(?<![0-9])" + re.escape(contact) + r"(?: phone)? " +
                          r"[ -]?".join(office["phone"]) + r"(?![0-9])", actual),
                "reordered direction needs matching ZIP and phone")
        expected = displayed
    # Only well-defined additions after the complete survey street are allowed.
    extra = (r"(?: (?:suite|ste) [a-z0-9]+| (?:(?:po|p o) box|pob) [a-z0-9]+"
             r"| on hwy [0-9]+)? ")
    pattern = (r"(?<![\w-])" + re.escape(expected) + extra +
               re.escape(street(proof["location"])) + " " + re.escape(alias["zip"]) + r"(?:-\d{4})?(?![\w-])")
    require(re.search(pattern, actual) and proof["name"] in raw and proof["location"] in raw
            and abs(raw.index(proof["name"]) - raw.index(proof["location"])) < 650,
            "alternate library name needs the matching survey address and ZIP")


def check_office(proof, lib, raw, rule, office, aliases):
    """One office under the state directory heading, checked against the survey."""
    require(office and proof["role"] == rule["role"] == "state_library" and rule["state"] == lib["state"]
            and proof["sources"] == [proof["url"]], "unrelated office directory")
    lines = [line.strip() for line in raw.splitlines() if line.strip()]
    section = rule.get("office_section", lib["county"] + " County, Main Office")
    require(len(lines) == 5 and lines[0] == rule["heading"]
            and words(lines[1]) == words(section)
            and lines[2] == proof["name"] and lines[4] == proof["location"],
            "expected one official office row")
    alias = aliases.get(lib["id"], {})
    if alias.get("url") == proof["url"]:
        require(lines[2] == alias["name"] and all(alias[k] == office[k] for k in ("address", "zip")),
                "unregistered office name")
    else:
        require(name_re(lib).fullmatch(plain(lines[2])), "office name differs from roster")
    # A mailing box can follow the physical street, never replace it.
    address = re.sub(r" (?:(?:po|p o) box|pob) [a-z0-9]+$", "", street(lines[3]))
    place = re.fullmatch(r"(.+) (\d{5})(?:-\d{4})?", lines[4])
    require(address and address == street(office["address"]) and place and place[2] == office["zip"]
            and location_re(lib).fullmatch(plain(place[1])), "office must match survey street, city, state and ZIP")


def check_county(proof, lib, raw, rule, office):
    """Keep a single public library entry with its county or government heading."""
    require(proof["role"] == rule["role"] and rule["state"] == lib["state"] and lib.get("county")
            and proof["sources"] == [proof["url"]], "unrelated county directory")
    lines = [line.strip() for line in raw.splitlines() if line.strip()]
    name, location = proof["name"], proof["location"]
    require(lines and lines[0] == rule["heading"], "missing government heading")
    if rule["match"] == "state_counties":
        expanded = re.sub(r"\bTwp\b", "Township", name)
        require(len(lines) == 3 and words(lines[1]) == words("Public Libraries in " + lib["county"] + " County")
                and lines[2] == name + ", " + location
                and name_re(lib).fullmatch(plain(expanded)) and words(location) == words(lib["city"]),
                "expected the matching county, library name and town")
    else:
        place = re.fullmatch(r"(.+?)\.? (\d{5})", location)
        require(len(lines) == 4 and office and lines[1] == name and name_re(lib).fullmatch(plain(name))
                and words(lib["county"] + " County") == words(lines[0].split(":")[0].split("|")[-1])
                and street(lines[2]) and street(lines[2]) == street(office["address"])
                and lines[3] == location and place and place[2] == office["zip"]
                and location_re(lib).fullmatch(plain(place[1])), "county office differs from survey")


ASPEN = "https://mslservices.mt.gov/ASPeN/Organizations/Organization_Detail?Organization_ID="


def profile_city(lib, location):
    # FY 2024 CITY is 20 characters wide. Accept a clipped final plural
    # only in a complete state profile matched to the survey office.
    if len(lib["city"]) == 20 and location_re(dict(lib, city=lib["city"] + "S")).fullmatch(plain(location)):
        return True
    return bool(location_re(lib).fullmatch(plain(location)))


def check_aspen(proof, lib, raw, office, aliases, record):
    """Validate a complete state profile independently of the linked library site."""
    require(proof["role"] == "state_library" and proof["sources"] == [proof["url"]]
            and lib["state"] == "MT" and office and proof["url"] == ASPEN + office["libid"],
            "ASPeN profile differs from survey ID")
    lines = [line.strip() for line in raw.splitlines() if line.strip()]
    require(len(lines) == 10 and lines[:3] == ["ASPeN: Library Directory", "Library", "-"]
            and lines[3] in {"Public", "Academic"} and lines[5] == proof["name"]
            and lines[7] == proof["location"] and lines[8:] == ["Visit Website", proof["website"]],
            "expected a single ASPeN profile with website")
    place = re.fullmatch(r"(.+) (\d{5})(?:-\d{4})?", lines[7])
    require(place and profile_city(lib, place[1]) and place[2] == office["zip"]
            and street(lines[6]) == street(office["address"]) and street(lines[6])
            and re.sub(r"\D", "", lines[4]) == office["phone"] and len(office["phone"]) == 10,
            "ASPeN address or phone differs from survey")
    if not name_re(lib).fullmatch(plain(lines[5])):
        alias = aliases.get(lib["id"], {})
        require(alias.get("url") == proof["url"] and alias.get("name") == lines[5]
                and all(alias[field] == office[field] for field in ("address", "zip")),
                "unregistered ASPeN profile name")
    site = urlsplit(proof["website"])
    require(site.scheme in {"http", "https"} and site.hostname and not site.username
            and not site.query and not site.fragment, "invalid directory website")
    if lines[3] == "Academic":
        require(record["status"] == "nothing_found" and not record["perks"]
                and all(v == "unknown" for v in record["card"].values())
                and all(p["url"] == proof["url"] for p in record["pages_read"]),
                "academic profile alone cannot establish public benefits")


NH_DOWNLOADS = "https://nh.overdrive.com/support/card"
FINGER_LAKES = "https://www.flls.org/public/"
SENECA = "https://senecafallslibrary.org/about-us/services/"
FINGER_OVERDRIVE = "https://flls.overdrive.com/support/card"
FINGER_MEMBERS = {
    "NY0149": ("Edith B. Ford Memorial (Ovid) Library", "http://ovidlibrary.org/"),
    "NY0159": ("Groton Public Library", "https://grotonpubliclibrary.net/"),
}


def check_finger_lakes(proof, lib, raw, anchors):
    """Pair a town link on the regional guide with an independently named library."""
    lines = [line for line in raw.splitlines() if line]
    require(lib["state"] == "NY" and proof["role"] == "parent" and "linked_to" in proof
            and len(lines) == 6 and lines[:2] == ["Public | Finger Lakes Library System", "Member Libraries"]
            and lines[2].casefold() == lib["county"].casefold() + " county"
            and words(lines[3]) == words(lib["city"])
            and lines[5] == "Do you live in Cayuga, Cortland, Seneca, Tioga or Tompkins County in New York? "
                            "You are eligible to receive a library card that can be used at any one of "
                            "our 33 member libraries.", "Finger Lakes county, town or service area mismatch")
    allowed = {FINGER_LAKES, "https://www.flls.org/onecard/",
               "https://www.flls.org/flls-out-of-system-interlibrary-loan/",
               "https://www.flls.org/member-libraries/"}
    require(set(proof["sources"]) <= allowed, "unexpected Finger Lakes source")
    target = proof["linked_to"]
    if target == SENECA:
        require(lib["id"] in FINGER_MEMBERS and anchors.get(target) == "vendor"
                and lines[4] == FINGER_MEMBERS[lib["id"]][1].replace("http://", "https://"),
                "missing named Finger Lakes member confirmation")
    else:
        link = lines[4]
        expected = host(target)
        if lib["id"] in {"NY0144", "NY0161"}:
            expected = "www." + expected
        scheme = "http" if lib["id"] == "NY0141" else "https"
        require(anchors.get(target) == "library" and link == f"{scheme}://{expected}/"
                and not tenant(target), "Finger Lakes link differs from verified library")


def check_seneca_list(proof, lib, raw, record):
    """This corroborates two member names only, never a local card or service claim."""
    require(lib["id"] in FINGER_MEMBERS and proof["role"] == "vendor" and proof["sources"] == [SENECA],
            "unrecognized Seneca Falls membership row")
    member, url = FINGER_MEMBERS[lib["id"]]
    county = lib["county"].title() + " County"
    require(proof["name"] == member and proof["location"] == county and raw.splitlines() == [
            "Library Cards – Seneca Falls Library", "The Libraries in the Finger Lakes Library System are:",
            county, member, url], "wrong Seneca Falls member name, county or link")
    claims = [v for v in record["card"].values() if isinstance(v, dict)]
    for p in record["perks"]:
        claims.extend([p, *p.get("additional_sources", [])])
    require(all(c["url"] != SENECA for c in claims), "membership evidence only")


def check_finger_borrowing(proof, lib, raw, record, anchors, aliases):
    """The vendor must name both the home library and the exact lending partners."""
    url = proof["url"]
    target = proof.get("linked_to")
    label = lib["name"].title()
    if lib["id"] == "NY0138":
        alias = aliases.get(lib["id"], {})
        require(alias.get("url") == target, "Powers Library needs its verified alias")
        label = alias["name"]
    lines = raw.splitlines()
    require(lib["state"] == "NY" and anchors.get(target) == "library" and proof["role"] == "vendor"
            and proof["sources"] == [url] and len(lines) == 6
            and lines[:2] == ["Support - Finger Lakes Library System - OverDrive", label]
            and lines[2:] == ["You can use your Finger Lakes Library System card to borrow titles from these partner libraries:",
                             "Four County Library System", "OWWL Library System", "Southern Tier Library System"],
            "expected the named Finger Lakes OverDrive member and partners")
    uses = [p for p in record["perks"] if p["url"] == url or
            any(c["url"] == url for c in p.get("additional_sources", []))]
    require(len(uses) == 1 and uses[0]["url"] == url and uses[0]["name"] == "OverDrive partner borrowing"
            and uses[0]["quote"] == "\n".join(lines[2:]) and uses[0]["date_read"] == proof["date_read"]
            and uses[0].get("additional_sources") == [
                {"url": url, "date_read": proof["date_read"], "quote": label}]
            and not any(isinstance(v, dict) and v["url"] == url for v in record["card"].values()),
            "expected one dated borrowing claim with the exact member citation")


PLUM_CREEK = "https://plumcreeklibrary.overdrive.com/support/card"
WABASSO = "https://wabasso.org/library/"
CAREERFORCE = "https://careerforce.mn.gov/careerforce-location/library-careerforce-corner-"


def check_careerforce(proof, lib, raw, office, record):
    """Require an exact service location, even on pages sharing program text."""
    city = lib["city"].title()
    town = city + " County" if lib["id"] == "MN0055" else city
    title = "Library CareerForce Corner in " + town
    suffix = " Library" if town != city else " Public Library"
    url = CAREERFORCE + town.lower().replace(" ", "-")
    require(office and lib["state"] == "MN" and words(lib["name"]) == words(town + suffix)
            and proof["url"] == url and proof["role"] == "vendor" and proof["sources"] == [url]
            and proof["name"] == title and proof["location"] == city + ", MN",
            "CareerForce location must identify the survey library")
    lines = [line for line in raw.splitlines() if line]
    require(len(lines) in {7, 8} and lines[:3] == [title, "Location Details", "Address"]
            and (len(lines) == 7 or re.fullmatch(r"PO Box [0-9]+", lines[4]))
            and lines[-3:-1] == [proof["location"] + " " + office["zip"], "Phone"]
            and len(office["phone"]) == 10 and re.fullmatch(
                "Main " + "-?".join(office["phone"]) + r"(?: ext: [0-9]+)?", lines[-1]),
            "CareerForce office ZIP or phone mismatch")
    expected = street(office["address"])
    if lib["id"] == "MN0052":
        expected = expected.replace(" av ", " ave ")
    if lib["id"] == "MN0054":
        expected += " st"
    if lib["id"] == "MN0064" and expected.endswith(" n"):
        number, rest = expected[:-2].split(" ", 1)
        expected = number + " n " + rest
    require(street(lines[3]) == expected, "CareerForce street mismatch")
    claims = [p for p in record["perks"] if p["url"] == url or
              any(c["url"] == url for c in p.get("additional_sources", []))]
    require(len(claims) == 1 and claims[0]["name"] == "CareerForce Corner"
            and claims[0]["type"] == "in_person_services" and claims[0]["url"] == url
            and claims[0]["date_read"] == proof["date_read"]
            and "CareerForce Corner" in claims[0]["quote"]
            and any(c["url"] == url and c["quote"].startswith(title + "\n" + lines[3] + "\n")
                    for c in claims[0].get("additional_sources", []))
            and not any(isinstance(c, dict) and c["url"] == url for c in record["card"].values()),
            "CareerForce page is only evidence for its local job service")


ARROWHEAD = "https://www.alslib.info/connect-with-your-public-library-website/"


def check_arrowhead(proof, lib, raw, office):
    """Validate the parent directory entry, including any captured homepage href."""
    lines = [line for line in raw.splitlines() if line]
    site = proof.get("website")
    require(lib["state"] == "MN" and office and proof["role"] == "parent"
            and lines[:1] == ["CONNECT WITH YOUR PUBLIC LIBRARY WEBSITE"]
            and len(lines) == (5 if site else 4), "expected one Arrowhead entry")
    name, phone, address = lines[-3:]
    require(name == proof["name"] and name_re(lib).fullmatch(plain(name))
            and location_re(lib).fullmatch(plain(proof["location"]))
            and address.endswith(", " + proof["location"] + " " + office["zip"])
            and len(office["phone"]) == 10 and re.sub(r"\D", "", phone) == office["phone"],
            "Arrowhead member name, phone or location mismatch")
    if site:
        require(lines[1] == site and site.startswith("https://") and urlsplit(site).path == "/"
                and street(address.split(",")[0]) == street(office["address"]),
                "Arrowhead website needs the listed link and survey street")


def check_listed_site(proof, lib, raw, profiles, office, rule):
    """An official website link must reach the exact tenant or government department."""
    profile = profiles.get(proof["listed_by"])
    if proof["listed_by"] == ARROWHEAD:
        require(profile and lib["state"] == "MN" and proof["role"] == "library"
                and "redirect_from" not in proof and proof["url"] == profile["website"]
                and proof["name"] == profile["name"] and proof["name"] in raw.splitlines(),
                "local homepage must match the Arrowhead link and member name")
        return
    require(profile and lib["state"] == "MT" and office and profile["url"] == ASPEN + office["libid"],
            "missing survey-matched website listing")
    site = urlsplit(profile["website"])
    name = proof["name"]
    text(name, "site name")
    require(re.search(r"(?<!\w)" + re.escape(name) + r"(?!\w)", raw)
            and len(raw) <= 1200 and "librar" in name.casefold(),
            "library name missing from site excerpt")
    phone = re.search(r"(?<!\d)" + r"\D{0,4}".join(office["phone"]) + r"(?!\d)", raw)
    place = location_re(lib).search(plain(raw))
    if proof["role"] == "parent":
        require(host(proof["url"]).endswith(".gov") and proof["sources"] == [proof["url"]]
                and name.casefold() == (lib["county"] + " County Library System").casefold()
                and place and phone and site.hostname in raw.splitlines()
                and lib["city"].casefold() + " library" in raw.casefold(),
                "county system must name the library, location, phone and listed host")
        return
    generic = {"montana", "county", "libraries", "school", "district", "system", "memorial"}
    distinct = set(member_tokens(name)) - generic
    require(proof["role"] == "library" and
            (name_re(lib).fullmatch(plain(name)) or
             ((place or phone) and distinct and distinct <= set(member_tokens(lib["name"])))),
            "listed site does not corroborate the system")
    actual = urlsplit(proof["url"])
    if "redirect_from" in proof:
        # A mixed-case state needs the full locality and the matching phone
        # on that same line, alongside the exact system name.
        if not place:
            address = street(office["address"]).split()
            forms = [address]
            if len(address) >= 4 and address[-1] in {"n", "s", "e", "w"}:
                forms.append([address[0], address[-1], *address[1:-1]])
            place = any(name_re(lib).search(plain(line)) and phone and phone.group() in line
                        and any(" " + " ".join(form + words(lib["city"]) + ["mt", office["zip"]]) + " "
                                in " " + street(line) + " " for form in forms)
                        for line in raw.splitlines())
        # The only accepted host change is the recorded www-to-apex redirect,
        # with a matching local phone and location, never across tenants.
        require(site.hostname.startswith("www.") and actual.netloc == site.netloc[4:]
                and proof["redirect_from"] == "https://" + site.netloc + "/"
                and site.path in {"", "/"} and phone and place, "unverified website redirect")
    else:
        require(actual.netloc == site.netloc, "host differs from official website")
    base = site.path.rstrip("/")
    if base.endswith("%20"):
        # The Moore municipal link has one trailing encoded space.
        require(site.hostname.endswith(".gov") and phone and len(base) > 4
                and proof["sources"] == [proof["url"]]
                and street(office["address"]) in [street(line) for line in raw.splitlines()],
                "website needs the government office address")
        base = base[:-3]
    require(actual.path.rstrip("/") == base and not actual.query and not actual.fragment,
            "listed website path differs")
    menu = set()
    if rule.get("match") == "department_menu":
        # On a county host only the reviewed links within the library
        # section can establish sibling pages. Preserve each href and title.
        require(rule["system"] == lib["id"] and phone and name_re(lib).fullmatch(plain(name))
                and name in raw.splitlines() and "redirect_from" not in proof,
                "department needs its exact name, survey phone and listed site")
        blocks = [block.splitlines() for block in raw.split("\n\n") if block.strip()]
        for source in set(proof["sources"]) - {proof["url"]}:
            label = rule["links"].get(source)
            require(label and any(lines[0].removesuffix(" >") == rule["heading"]
                                  and any(pair == (source, label) for pair in zip(lines, lines[1:]))
                                  for lines in blocks), "missing registered library menu link")
            menu.add(source)
    for source in proof["sources"]:
        page = urlsplit(source)
        require(page.scheme == "https" and page.netloc == actual.netloc
                and not page.query and not page.fragment and "%" not in page.path
                and not set(page.path.split("/")) & {".", ".."} and "\\" not in page.path
                and (page.path.rstrip("/") == base or page.path.startswith(base + "/") or source in menu),
                "source outside the listed site or department")


# Reviewed labels from regional profiles. The profile path, office contact
# and locality must agree too, including when the survey name is abbreviated.
CEF_BASE = "https://cefls.org/libraries/"
CEF_PROVIDER = "https://cefls.overdrive.com/support/card"
CEF_SHARED = {"https://cefls.org/" + path for path in (
    "digital-accessibility-resources/", "how-do-i/", "library-of-things/",
    "library-patrons/new-catalog-help/", "library-patrons/overdrive/",
    "library-patrons/reader-services/", "library-patrons/research-learning-tools/special-collections/",
)}
CEF_MEMBERS = {
    "NY0105": ("chazy", "Chazy Public Library"),
    "NY0109": ("plattsburgh-2", "Plattsburgh Public Library"),
    "NY0112": ("au-sable-forks", "Au Sable Forks Free Library"),
    "NY0113": ("crown-point", "Hammond Library in Crown Point"),
    "NY0115": ("essex", "Belden Noble Memorial Library in Essex"),
    "NY0117": ("keene-valley", "Keene Valley Library Association"),
    "NY0121": ("schroon-lake", "Schroon Lake Public Library"),
    "NY0122": ("ticonderoga", "Black Watch Memorial Library in Ticonderoga"),
    "NY0127": ("wilmington", "Wilmington E.M. Cooper Memorial Public Library"),
    "NY0129": ("akwesasne", "Akwesasne Library and Cultural Center"),
    "NY0130": ("malone", "Wead Library in Malone"),
    "NY0131": ("saranac-lake", "Saranac Lake Free Library"),
}
CEF_SITES = {
    "NY0112": ("ausableforksfreelibrary.com", "Au Sable Forks Free Library"),
    "NY0117": ("www.keenevalleylibrary.org", "Keene Valley Library"),
    "NY0122": ("townofticonderoga.gov/black-watch-memorial-library", "Black Watch Memorial Library"),
    "NY0127": ("wilmingtoncooperlibrary.org", "Wilmington E. M. Cooper Memorial Public Library"),
}


def check_cef(proof, lib, raw, office, anchors, record):
    key = lib["id"]
    slug, name = CEF_MEMBERS[key]
    profile = CEF_BASE + slug + "/"
    url = proof["url"]
    lines = [s for s in raw.splitlines() if s]
    require(office and len(office["phone"]) == 10 and lib["state"] == "NY"
            and "member_name" not in proof, "missing CEFLS office")
    if url != profile:
        require(proof.get("linked_to") == profile and anchors.get(profile) == "parent",
                "missing named CEFLS profile")
        if url == CEF_PROVIDER:
            label = {"NY0121": "Schroon Lake Public Library", "NY0130": "Malone Wead Library"}.get(key)
            require(label and proof["role"] == "vendor" and proof["sources"] == [url]
                    and lines == ["Support - Clinton Essex Franklin Library System - OverDrive", label]
                    and all(p["url"] != url for p in record["perks"])
                    and all(c["url"] != url for c in record["card"].values() if isinstance(c, dict)),
                    "CEFLS provider list only establishes membership")
            return
        require(key in CEF_SITES and proof["role"] == "library", "unexpected CEFLS site")
        site, local_name = CEF_SITES[key]
        require(url == "https://" + site + "/" and local_name in lines
                and any(re.sub(r"\D", "", line) == office["phone"] for line in lines),
                "CEFLS local name, website or phone mismatch")
        if key == "NY0117":
            require("1796 NY-73, Keene Valley, NY 12943" in lines, "Keene Valley local address")
        if key == "NY0122":
            require(proof["sources"] == [url] and "Black Watch Memorial Library - Town of Ticonderoga" in raw
                    and "Clinton, Essex, Franklin County Library System – Black Watch Memorial Library" in lines,
                    "only the named town library page is verified")
        else:
            require(any(line.endswith(office["zip"]) and cef_city(lib, line) for line in lines),
                    "local CEFLS city or ZIP mismatch")
        return

    require(proof["role"] == "parent" and "linked_to" not in proof and proof.get("name") == name
            and len(lines) >= 8 and lines[0].endswith(" : Clinton-Essex-Franklin Library System ↓")
            and lines[1:4] == [name, "Contact", "Address:"], "wrong CEFLS member profile")
    address = office["address"]
    if key == "NY0117":
        # The library calls this NY-73, the region Route 73, and PLS Main Street.
        require(address == "1796 MAIN STREET" and lines[4] == "1796 Route 73"
                and "https://www.keenevalleylibrary.org/" in sites(record).get("www.keenevalleylibrary.org", []),
                "Keene Valley needs both address forms")
    else:
        require(street(lines[4]) == street(address), "CEFLS office street mismatch")
    city = proof["location"]
    if key == "NY0129":
        require(city == "Hogansburg, New York" and lib["city"] == "AKWESASNE"
                and anchors.get("https://akwesasneculturalcenter.org/") == "library",
                "Akwesasne needs independent local confirmation")
    else:
        require(cef_city(lib, city, exact=True), "CEFLS city differs from roster")
    i = 6 if re.fullmatch(r"P\.O\. Box \d+", lines[5]) else 5
    require(re.fullmatch(re.escape(city + " " + office["zip"]) + r"(?:-\d{4})?", lines[i])
            and lines[i+1:i+2] == ["Phone:"] and len(lines) > i+2
            and re.sub(r"\D", "", lines[i+2].split(",")[0]) == office["phone"],
            "CEFLS contact block needs survey ZIP and phone")
    if key in CEF_SITES:
        require(lines[i+3:] == ["Website:", CEF_SITES[key][0]], "CEFLS site not listed")
    for perk in record["perks"]:
        if host(perk["url"]) == "cefls.org" and perk["url"] != profile:
            require(any(a["url"] == profile and a["date_read"] == proof["date_read"]
                        and (a["quote"] == name or a["quote"].startswith(name + " Contact Address: "))
                        for a in perk.get("additional_sources", [])), "missing dated CEFLS participant")


def cef_city(lib, line, *, exact=False):
    # The regional profile and the library both separate Au Sable.
    city = "Au Sable Forks" if lib["id"] == "NY0112" else lib["city"]
    pattern = location_re(dict(lib, city=city))
    return pattern.fullmatch(line) if exact else pattern.search(line)


def check_proof(proof, lib, record, folder, rules, anchors, names, aliases, office, profiles):
    linked = "linked_to" in proof
    required = {"role", "url", "date_read", "snapshot", "sources"}
    if rules.get(proof["url"], {}).get("match") in DIRECTORIES:
        require(not linked, "office directory needs a direct proof")
    if proof["role"] == "association" or rules.get(proof["url"], {}).get("role") == "association":
        require(linked and proof["role"] == "association" and "member_name" not in proof,
                "association is only a corroborating list")
    if linked and "member_name" in proof:
        required.add("member_name")
    if "listed_by" in proof:
        require(not linked and proof["role"] in {"library", "parent"}, "invalid listed site role")
        fields(proof, required | {"listed_by", "name"} |
               ({"redirect_from"} if "redirect_from" in proof and proof["role"] == "library" else set()))
    else:
        if "website" in proof:
            require(not linked and (proof["role"] == "state_library" or
                                    (proof["role"] == "parent" and proof["url"] == ARROWHEAD)),
                    "invalid website listing")
            required.add("website")
        fields(proof, required | ({"linked_to"} if linked else {"name", "location"}))
    require(proof["role"] in {"library", "parent", "state_library", "vendor", "directory", "association"},
            "invalid site role")
    key = page_key(proof)
    if host(proof["url"]).endswith(".overdrive.com"):
        require(proof["role"] == "vendor", "OverDrive is a vendor")
    require(proof["date_read"] <= datetime.now(timezone.utc).date().isoformat(),
            "future identity date")
    require(key in {(p["url"], p["date_read"]) for p in record["pages_read"]},
            "identity page absent from pages_read")
    urls = proof["sources"]
    require(isinstance(urls, list) and urls and len(urls) == len(set(urls)), "invalid identity sources")
    require(proof["url"] in urls and all(host(u) == host(proof["url"]) and
            tenant(u) == tenant(proof["url"]) for u in urls), "unrelated source in identity proof")
    for url in urls:
        parsed = urlsplit(url)
        if parsed.hostname == "mslservices.mt.gov" and parsed.path.lower().startswith("/aspen/organizations/organization_detail"):
            require(lib["state"] == "MT" and office and url == ASPEN + office["libid"]
                    and proof["role"] == "state_library" and urls == [url],
                    "ASPeN profile differs from survey ID")
        if urlsplit(url).hostname == "libs.ne.gov":
            query = {k.casefold(): v for k, v in parse_qs(urlsplit(url).query).items()}
            if "libid" in query:
                require(query["libid"] == [lib["id"]], "different library ID on shared Nebraska host")
            if "city" in query:
                require(len(query["city"]) == 1 and words(query["city"][0]) == words(lib["city"]),
                        "different city on shared Nebraska host")
    filename = proof["snapshot"]
    text(filename, "identity snapshot")
    for page in record["pages_read"]:
        if page["snapshot"] == filename:
            require(key == page_key(page), "identity snapshot belongs to a different source")
    file = folder / filename
    require(Path(filename).name == filename and filename.endswith(".txt.gz")
            and not file.is_symlink() and file.resolve().is_relative_to(folder.resolve()),
            "unsafe identity snapshot")
    with gzip.open(file, "rt", encoding="utf-8") as f:
        raw = f.read()
    rule = rules.get(proof["url"], {})
    if rule.get("match") == "department_menu":
        require("listed_by" in proof and proof["role"] == "library", "department needs a listed library site")
    if proof["url"].startswith(ASPEN):
        claims = [c for c in record["card"].values() if isinstance(c, dict)]
        for perk in record["perks"]:
            claims.extend([perk, *perk.get("additional_sources", [])])
        require(all(c["url"] != proof["url"] for c in claims), "ASPeN profile is identity only")
    if lib["state"] == "NV":
        if __package__:
            from . import nevada
        else:
            import nevada
        if nevada.check(proof, lib, raw, office, anchors, record):
            return urls
    if host(proof["url"]) == "cefls.org":
        require(proof["role"] == "parent" and proof["url"].startswith(CEF_BASE)
                and all(u == proof["url"] or u in CEF_SHARED for u in urls),
                "another CEFLS library profile or unreviewed regional page")
    if (lib["id"] in CEF_MEMBERS and
            (host(proof["url"]) == "cefls.org" or proof["url"] == CEF_PROVIDER
             or proof.get("linked_to", "").startswith(CEF_BASE))):
        check_cef(proof, lib, raw, office, anchors, record)
        return urls
    if linked and proof["url"] == WAYLAND:
        # The provider lists an old domain. Verify the current site's title,
        # survey phone and regional guide link against a separate office row.
        require(lib["id"] == "NY0096" and proof["role"] == "library"
                and proof["linked_to"] == NY_OFFICES and anchors.get(NY_OFFICES) == "directory"
                and "member_name" not in proof and office and len(office["phone"]) == 10
                and name_re(lib).search(plain(raw)) and len(raw) < 800
                and re.search(r"(?<!\d)" + r"\.?".join(office["phone"]) + r"(?!\d)", raw)
                and STLS_GUIDE + "/DigitalLibraryCard" in raw.splitlines(),
                "Wayland needs its name, office phone and Southern Tier link")
        return urls
    if proof["url"] == FINGER_LAKES:
        check_finger_lakes(proof, lib, raw, anchors)
        return urls
    if proof["url"] == SENECA and lib["id"] != "NY0150":
        require(not linked and "listed_by" not in proof, "expected direct membership entry")
        check_seneca_list(proof, lib, raw, record)
        return urls
    if proof["url"] == FINGER_OVERDRIVE:
        check_finger_borrowing(proof, lib, raw, record, anchors, aliases)
        return urls
    if proof["url"].startswith(CAREERFORCE):
        require(not linked and "listed_by" not in proof, "expected direct CareerForce location")
        check_careerforce(proof, lib, raw, office, record)
        return urls
    if proof["url"] == ARROWHEAD:
        require(not linked and "listed_by" not in proof, "expected direct Arrowhead entry")
        check_arrowhead(proof, lib, raw, office)
        return urls
    if "website" in proof:
        check_aspen(proof, lib, raw, office, aliases, record)
        return urls
    if "listed_by" in proof:
        check_listed_site(proof, lib, raw, profiles, office, rule)
        return urls
    if rule.get("match") == "office_row":
        check_office_row(proof, lib, [x.strip() for x in raw.splitlines() if x.strip()], rule, office, aliases)
        return urls
    if rule.get("match") in {"state_counties", "county_offices"}:
        check_county(proof, lib, raw, rule, office)
        return urls
    if proof["role"] == "directory":
        require(not linked and rule.get("match") == "survey_directory"
                and rule["state"] == lib["state"] and urls == [proof["url"]],
                "unregistered or unrelated directory entry")
        lines = [line.strip() for line in raw.splitlines() if line.strip()]
        require(len(lines) == 7 and lines[0] == rule["heading"]
                and lines[1] == "LIBRARY SYSTEM · " + lib["id"]
                and lines[2] == proof["name"] and name_re(lib).fullmatch(plain(lines[2]))
                and lines[3] in {"Central library · " + lib["state"], "Branch library · " + lib["state"]}
                and lines[6] == proof["location"] and location_re(lib).fullmatch(
                    plain(re.sub(r" [0-9]{5}$", "", lines[6]))) and re.search(r" [0-9]{5}$", lines[6]),
                "expected one matching system ID, name, city, state and ZIP")
        require(office and street(office["address"]) and street(lines[5]) == street(office["address"])
                and lines[6].split()[-1] == office["zip"], "directory must match the survey office address and ZIP")
        return urls
    if rule.get("match") == "program" and rule["role"] == "parent":
        require(linked and "member_name" not in proof, "regional guide requires named membership")
    if linked and rule.get("match") == "member_office":
        check_member_office(proof, lib, raw, rule, office, rules, anchors)
        return urls
    if rule.get("match") == "collection":
        publisher = (lib["id"] == "MN0065" and proof["url"] == WABASSO and proof["role"] == "library")
        require(linked or publisher, "collection statement needs membership proof")
    if linked:
        lines = [space(line) for line in raw.splitlines() if line.strip()]
        check_link(proof, lib, lines, rules, anchors, names, aliases)
        return urls
    if rule.get("match") == "state_offices":
        check_office(proof, lib, raw, rule, office, aliases)
        return urls
    if "table_section" in rule:
        require(proof["role"] == rule["role"] == "state_library" and rule["state"] == lib["state"]
                and urls == [proof["url"]], "state participation table only proves its own page")
        name, city = proof["name"], proof["location"]
        lines = [line.strip() for line in raw.splitlines() if line.strip()]
        require(name_re(lib).fullmatch(plain(name)) and words(city) == words(lib["city"])
                and lines == [rule["heading"], rule["table_section"], "LIBRARY", "CITY", name, city],
                "expected the state participation heading and one exact library and city row")
        return urls
    if rule.get("match") == "state_members":
        require(proof["role"] == rule["role"] == "state_library"
                and lib["state"] == rule["state"] and urls == [proof["url"]],
                "state membership only proves its own directory entry")
        name, city = proof["name"], proof["location"]
        require(name_re(lib).fullmatch(plain(name)) and words(city) == words(lib["city"]),
                "state membership differs from roster")
        lines = [line.strip() for line in raw.splitlines() if line.strip()]
        require(lines == [rule["heading"], rule["section"], name + ", " + city],
                "expected state heading, public section and one complete member row")
        return urls
    body = space(raw)
    for field in ("name", "location"):
        text(proof[field], field)
        require(space(proof[field]) in body, f"identity {field} absent from snapshot")
    if not name_re(lib).fullmatch(plain(space(proof["name"]))):
        if proof["role"] == "parent" and proof["url"] == "https://share.illinoisheartland.org/connect/member-libraries":
            # SHARE writes Township as Twp and separates Du Quoin.
            label = re.sub(r"\bTwp\b", "Township", proof["name"]).replace("Du Quoin", "Duquoin")
            require(lib["state"] == "IL" and office and name_re(lib).fullmatch(plain(label))
                    and location_re(lib).fullmatch(plain(proof["location"])), "unrelated SHARE participant")
            row = next((x for x in raw.splitlines() if proof["name"] in x), "")
            require(proof["location"] in row and len(office["phone"]) == 10 and re.search(
                    r"(?<![\w-])" + re.escape(street(office["address"])) + r"(?: po box [0-9]+)? "
                    + re.escape(street(proof["location"])) + " " + office["zip"] + r"\b", street(row))
                    and re.search(re.escape(office["zip"]) + r"\s+" +
                                  r"\D{0,3}".join(office["phone"]) + r"(?!\d)", row),
                    "SHARE spelling needs the survey address and phone in one row")
            return urls
        check_alias(proof, lib, raw, aliases, office)
    location = plain(space(proof["location"]))
    if (lib["state"] == "MT" and len(lib["city"]) == 20 and office and
            location_re(dict(lib, city=lib["city"] + "S")).fullmatch(location)):
        profile = profiles.get(ASPEN + office["libid"])
        require(profile and proof["role"] == "library" and name_re(lib).fullmatch(plain(proof["name"]))
                and profile["location"] == proof["location"] + " " + office["zip"]
                and profile["location"] in raw and re.search(
                    r"(?<!\d)" + r"\D{0,4}".join(office["phone"]) + r"(?!\d)", raw),
                "clipped survey town needs the state profile, office ZIP and phone")
        return urls
    if (lib["id"] == "MN0081" and proof["role"] == "library" and
            proof["url"] == "https://lakecity.lib.mn.us/about/" and location == "Lake City"):
        require(words(location) == words(lib["city"]) and lib["state"] == "MN" and
                "The Lake City Public Library serves the residents of Lake City and the surrounding area. "
                "As a member of SELCO, the regional library system, we have access to items from all "
                "libraries in Southeastern Minnesota." in body,
                "expected the joint Lake City and Minnesota service statement")
        return urls
    if not location_re(lib).fullmatch(location):
        # A lowercase postal code can be a preposition. Only accept it in
        # an uninterrupted office address with the survey street and ZIP.
        upper_code = location[:-2] + location[-2:].upper()
        require(proof["role"] == "library" and office and location_re(lib).fullmatch(upper_code)
                and location[-2:].upper() == lib["state"] and street(office["address"])
                and re.fullmatch(r"[0-9]{5}", office["zip"])
                and re.search(r"(?<![\w-])" + re.escape(street(office["address"])) + " "
                              + re.escape(street(location)) + " " + office["zip"] + r"(?:-\d{4})?(?![\w-])",
                              street(raw)), "city or state differs from roster")
    if proof["role"] != "library":
        # Avoid joining one entry's name to an unrelated city in a long directory.
        body = plain(body)
        require(any(abs(n.start() - c.start()) < 350 for n in name_re(lib).finditer(body)
                    for c in location_re(lib).finditer(body)), "partner must identify this library together")
    return urls


def digest(record):
    return hashlib.sha256(json.dumps(record, sort_keys=True, ensure_ascii=False,
                                     separators=(",", ":")).encode()).hexdigest()


def check_regional_citations(record, proof, proofs, lib):
    """Pair each guide claim with the same dated system member entry."""
    target = proof["linked_to"]
    member = next((p for p in proofs if p["url"] == SOUTHERN_TIER and p.get("linked_to") == target), None)
    require(member and member["role"] == "vendor", "missing named Southern Tier membership")
    name = member.get("member_name", lib["name"])
    for perk in record["perks"]:
        extra = perk.get("additional_sources", [])
        cited = [c for c in [perk, *extra] if c["url"] == proof["url"]]
        if cited:
            require(all(c["date_read"] == proof["date_read"] for c in cited)
                    and any(c["url"] == SOUTHERN_TIER and c["date_read"] == member["date_read"]
                            and name_re(dict(lib, name=name)).fullmatch(plain(c["quote"])) for c in extra),
                    "regional benefit needs its own dated member citation")
    for field, answer in record["card"].items():
        if isinstance(answer, dict) and answer["url"] == proof["url"]:
            require(field == "online_signup" and proof["url"] == STLS_GUIDE + "/DigitalLibraryCard"
                    and answer["date_read"] == proof["date_read"]
                    and "Reside in the STLS service area? Sign up for a digital card from home!" in answer["quote"],
                    "only regional digital signup is established")


def check_collection(record, proof, rule, proofs, lib, aliases, rules):
    """A statement about member benefits must be paired with the named member."""
    url, member = proof["url"], proof["linked_to"]
    listing = next((p for p in proofs if p["url"] == member and "linked_to" in p), None)
    require(listing and listing["role"] == "vendor", "missing collection participant proof")
    alias = aliases.get(lib["id"], {})
    label = rules[member].get("member_labels", {}).get(lib["id"])
    office_alias = (alias.get("url") == listing["linked_to"] and
                    rules.get(listing["linked_to"], {}).get("match") == "office_row")
    name = alias["name"] if office_alias else lib["name"]
    used = False
    for perk in record["perks"]:
        extra = perk.get("additional_sources", [])
        if perk["url"] != url and not any(c["url"] == url for c in extra):
            continue
        require(perk["url"] == url and perk["type"] in rule["types"] and perk["name"] == rule["service"]
                and perk["quote"] == rule["quote"] and perk["date_read"] == proof["date_read"],
                "different collection statement")
        require(any(c["url"] == member and c["date_read"] == listing["date_read"]
                    and (c["quote"] == label["name"] if label else
                         name_re(dict(lib, name=name)).fullmatch(plain(c["quote"]))) for c in extra),
                "collection perk needs a citation naming the member")
        used = True
    require(used and not any(isinstance(c, dict) and c["url"] == url for c in record["card"].values()),
            "collection statement is for member benefits only")


def check_michigan_lending(lib, record, proofs, rules, anchors, names, aliases):
    for perk in record["perks"]:
        if perk["name"] != "OverDrive partner borrowing":
            continue
        url = perk["url"]
        rule = rules.get(url, {})
        proof = next((p for p in proofs if p["url"] == url and "linked_to" in p), None)
        require(proof and rule.get("partner_statement") == perk["quote"]
                and proof["date_read"] == perk["date_read"], "expected the matching Michigan partner list")
        extra = perk.get("additional_sources", [])
        require(len(extra) == 1 and page_key(extra[0]) == page_key(proof)
                and len(extra[0]["quote"].splitlines()) == 1, "cite one dated Michigan member entry")
        # Recheck the cited label itself, even if the archive has other entries.
        check_link(proof, lib, [rule["heading"], extra[0]["quote"]], rules, anchors, names, aliases)


def check_statewide_use(record, proof, anchors, rule):
    """The state's general statement needs separate local service evidence."""
    url = proof["url"]
    service = re.compile(r"(?<!\w)" + re.escape(rule["service"]) + r"(?!\w)", re.I)
    require(not any(isinstance(c, dict) and c["url"] == url for c in record["card"].values()),
            "statewide service cannot establish local card rules")
    used = False
    for perk in record["perks"]:
        extra = perk.get("additional_sources", [])
        if perk["url"] != url and not any(c["url"] == url for c in extra):
            continue
        require(perk["url"] == url and perk["type"] == rule["type"] and
                perk["quote"] == rule["quote"] and
                perk["date_read"] == proof["date_read"], "different state program citation")
        require(any(c["url"] in anchors[proof["linked_to"]] and service.search(c["quote"])
                    for c in extra), "statewide program lacks local service citation")
        used = True
    require(used, "unused state program proof")


def check_identity(lib, record, identity, folder, legacy=None, rules=None, names=None, aliases=None,
                   *, withdrawn=(), permitted=(), office=None):
    fields(identity, {"proofs", "unresolved", "attempted"})
    require(isinstance(identity["proofs"], list), "expected identity proofs")
    expected = {p["url"] for p in record["pages_read"]}
    proven = set()
    rules = rules or {}
    anchors = {p["url"]: p["role"] for p in identity["proofs"] if "linked_to" not in p}
    member_links = {(p["url"], p["linked_to"]) for p in identity["proofs"] if "linked_to" in p}
    profiles = {p["url"]: p for p in identity["proofs"] if "website" in p}
    for proof in identity["proofs"]:
        urls = check_proof(proof, lib, record, folder, rules, anchors, names or {}, aliases or {}, office, profiles)
        url = proof["url"]
        rule = rules.get(url, {})
        if proof["role"] == "directory" or rule.get("match") in DIRECTORIES:
            identity_only = {url}
            if rule.get("match") == "office_row" and not name_re(lib).fullmatch(plain(proof["name"])):
                # Matteson uses the same shorter name in both independent directories.
                paired = lib["id"] == "IL0329" and any(
                    (u, url) in member_links and rules[u].get("match") == "member_office"
                    and rules[u]["labels"].get(lib["id"]) == proof["name"] for u in rule["vendor_urls"])
                require(paired or any(p["role"] in {"library", "parent"} and "linked_to" not in p
                            and name_re(lib).fullmatch(plain(p["name"]))
                            and location_re(lib).fullmatch(plain(p.get("location", "")))
                            for p in identity["proofs"]), "office alias lacks an independent roster-name proof")
            if rule.get("match") == "survey_directory":
                require((rule["state_url"], url) in member_links, "missing corroborating state entry")
                identity_only.add(rule["state_url"])
            require(any((vendor, url) in member_links for vendor in rule["vendor_urls"]),
                    "missing corroborating vendor entry")
            claims = [v for v in record["card"].values() if isinstance(v, dict)]
            for perk in record["perks"]:
                claims.extend([perk, *perk.get("additional_sources", [])])
            require(not any(c["url"] in identity_only for c in claims),
                    "identity directories cannot substantiate a benefit")
        if rule.get("match") == "collection" and "linked_to" in proof:
            check_collection(record, proof, rule, identity["proofs"], lib, aliases or {}, rules)
        if "linked_to" in proof and rule.get("match") == "card_acceptance":
            answer = record["card"]["reciprocal"]
            require(isinstance(answer, dict) and answer["url"] == url and answer["quote"] == rule["quote"]
                    and answer["date_read"] == proof["date_read"], "expected exact provider acceptance")
            other = [v for key, v in record["card"].items() if key != "reciprocal" and isinstance(v, dict)]
            for perk in record["perks"]:
                other.extend([perk, *perk.get("additional_sources", [])])
            require(not any(c["url"] == url for c in other), "only reciprocal cards may cite acceptance")
        if proof.get("linked_to", "").startswith(ASPEN):
            target = proof["linked_to"]
            alias = (aliases or {}).get(lib["id"], {})
            if proof["role"] == "vendor":
                require(target in profiles, "vendor needs a complete ASPeN profile")
            if alias.get("url") == target:
                require(target in profiles and profiles[target]["name"] == alias["name"],
                        "alternate participant needs its complete profile")
        if url == SOUTHERN_TIER:
            require("linked_to" in proof and all(p["url"] != url for p in record["perks"])
                    and all(c["url"] != url for c in record["card"].values() if isinstance(c, dict)),
                    "Southern Tier member list cannot establish benefits or card rules")
        if url == WAYLAND and "linked_to" in proof:
            require((SOUTHERN_TIER, NY_OFFICES) in member_links,
                    "Wayland needs independent regional membership")
        if url == FINGER_OVERDRIVE:
            require((FINGER_LAKES, proof["linked_to"]) in member_links, "missing home system link")
        if url == SENECA and lib["id"] != "NY0150":
            require((FINGER_LAKES, SENECA) in member_links, "missing matching directory link")
        if "linked_to" in proof and rule.get("match") == "statewide":
            local = {p["url"]: p["sources"] for p in identity["proofs"] if p["role"] == "library"}
            check_statewide_use(record, proof, local, rules[proof["url"]])
        if "linked_to" in proof and rule.get("match") == "program":
            if rule["role"] == "parent":
                check_regional_citations(record, proof, identity["proofs"], lib)
            required = (rule["membership_url"], proof["linked_to"])
            if rules.get(required[0], {}).get("match") != "state_members":
                require(required in member_links, "no matching program membership proof")
        require(proven.isdisjoint(urls), "duplicate identity proof")
        proven.update(urls)
    for proof in identity["proofs"]:
        if "member_name" not in proof:
            continue
        local = next(p for p in identity["proofs"] if p["url"] == proof["linked_to"])
        with gzip.open(folder / local["snapshot"], "rt", encoding="utf-8") as f:
            excerpt = space(f.read())
        if proof["url"] == SOUTHERN_TIER and lib["id"] == "NY0095":
            require("Welcome to the Savona Free Library website." in excerpt,
                    "Benedek homepage must confirm the Savona name")
        require(re.search(r"(?<!\w)" + re.escape(proof["member_name"]) + r"(?!\w)", excerpt)
                and len(excerpt) <= 1200, "alternate member name missing from the local excerpt")
    pending = identity["unresolved"]
    require(isinstance(pending, list) and sorted(expected - proven) == sorted(pending)
            and proven <= expected, "identity must cover every page URL exactly once")
    attempted = identity["attempted"]
    if attempted is not None:
        require(not expected, "attempted is only for records without content pages")
        day = "date_checked" if "date_checked" in attempted else "date_read"
        fields(attempted, {"url", day, "details"})
        page_key({"url": attempted["url"], "date_read": attempted[day]})
        require(attempted[day] <= datetime.now(timezone.utc).date().isoformat(), "future access evidence")
        text(attempted["details"], "discovery or access evidence")
    if pending or (not expected and attempted is None):
        original = digest(record)
        key = lib["id"]
        removed = sorted(url for system, url in withdrawn if system == key and url in pending)
        withdrawal = removed and digest([key, original, removed, sorted(pending)]) in permitted
        require(legacy == original or withdrawal,
                "unverified source identity on new or changed record")
        return False
    if lib["id"] == "MN0081" and "https://lakecity.lib.mn.us/about/" in anchors:
        require(any(p["url"] == "https://selco.overdrive.com/support/card" and
                    anchors.get(p.get("linked_to")) == "directory" for p in identity["proofs"]),
                "Lake City needs the corroborating office and regional member entry")
    if lib["state"] == "MI":
        check_michigan_lending(lib, record, identity["proofs"], rules, anchors, names or {}, aliases or {})
    if not expected:
        require(record["status"] in {"blocked_by_robots", "no_website", "site_unreachable"},
                "missing identity evidence for a content record")
    return True


# Invalidating this manifest reopens the original gaps. Never extend it for a
# new record. A partial identity may be improved without changing any claims.
BASELINE_SHA256 = "ad3e6b4f1921dbec6e6fb4024f04a6bfa54c76b1ed0d675acae9805383f2bc0a"


def baseline(root):
    path = root / "data/identity-baseline.json"
    require(hashlib.sha256(path.read_bytes()).hexdigest() == BASELINE_SHA256,
            "identity baseline must stay frozen at the initial audit")
    return load(path)


def identity_path(root, lib):
    return root / "data/identities" / lib["state"] / (lib["id"] + ".json")

# PR #302, a780fbe0. These hashes only allow a logged withdrawal of a
# previously merged proof and its dependents, with the entire record frozen.
WITHDRAWALS_SHA256 = "c0469b0da91bb1ea972f4ada810c5d24abe8cc95813baab308aae0d8b7bf6d80"


def withdrawal_index(root):
    path = root / "data/identity-withdrawals.json"
    require(hashlib.sha256(path.read_bytes()).hexdigest() == WITHDRAWALS_SHA256,
            "withdrawal index must stay frozen at the location review")
    return load(path)
