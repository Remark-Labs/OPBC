"""Per-library attribution, checked offline against the roster and saved text."""
import gzip
import hashlib
import json
import re
import unicodedata
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit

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


def words(s):
    s = unicodedata.normalize("NFKD", s.casefold().replace("&", " and "))
    return re.findall(r"[a-z0-9]+", "".join(c for c in s if not unicodedata.combining(c)))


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


def check_proof(proof, lib, record, folder):
    fields(proof, {"role", "url", "date_read", "snapshot", "name", "location", "sources"})
    require(proof["role"] in {"library", "parent", "state_library", "vendor"}, "invalid site role")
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
        body = space(f.read())
    for field in ("name", "location"):
        text(proof[field], field)
        require(space(proof[field]) in body, f"identity {field} absent from snapshot")
    require(name_re(lib).fullmatch(space(proof["name"])), "library name differs from roster")
    require(location_re(lib).fullmatch(space(proof["location"])), "city or state differs from roster")
    if proof["role"] != "library":
        # Avoid joining one entry's name to an unrelated city in a long directory.
        require(any(abs(n.start() - c.start()) < 350 for n in name_re(lib).finditer(body)
                    for c in location_re(lib).finditer(body)), "partner must identify this library together")
    return urls


def digest(record):
    return hashlib.sha256(json.dumps(record, sort_keys=True, ensure_ascii=False,
                                     separators=(",", ":")).encode()).hexdigest()


def check_identity(lib, record, identity, folder, legacy=None):
    fields(identity, {"proofs", "unresolved", "attempted"})
    require(isinstance(identity["proofs"], list), "expected identity proofs")
    expected = {p["url"] for p in record["pages_read"]}
    proven = set()
    for proof in identity["proofs"]:
        urls = check_proof(proof, lib, record, folder)
        require(proven.isdisjoint(urls), "duplicate identity proof")
        proven.update(urls)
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
        require(legacy is not None and legacy == digest(record),
                "unverified source identity on new or changed record")
        return False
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
