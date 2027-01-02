"""Keep Nevada's office directory, digital membership and borrowing lists distinct."""
import re

if __package__:
    from .identity import host, location_re, name_re, plain, street
    from .validate import require
else:
    from identity import host, location_re, name_re, plain, street
    from validate import require

STATE = "https://nsla.nv.gov/"
DIRECTORY = STATE + "find-a-library-directory"
DIGITAL = "https://silverstarcoop.overdrive.com/support/card"
GUIDE = STATE + "c.php?g=1483467&p=11161924"
PHYSICAL = STATE + "c.php?g=1324954&p=11302847"
POLICY = STATE + "library-cards-and-policies/library-card-application"
LEARNING = STATE + "databases-librarystaff/LinkedInLearning"
LICENSE = STATE + "databases-librarystaff/home"
VEGAS = "https://lasvegas.overdrive.com/support/members"
OFFER = "Get access to free eBooks and eAudiobooks with any Nevada Library Cooperative library card with the Libby app."

# State-listed URL and the local page checked against that entry.
LISTED = {
    "NV0004": ("http://www.churchillcountylibrary.org/", "https://churchillcountylibrary.org/become-a-patron"),
    "NV0005": ("https://www.pahrumplibrary.org/", "https://www.pahrumplibrary.org/apply-card"),
    "NV0012": ("http://hendersonlibraries.com/", "https://hendersonlibraries.com/homebound"),
    "NV0015": ("http://www.lyon-county.org/index.aspx?NID=238", "https://www.lyon-county.org/248/Yerington"),
}
LYON = {"https://www.lyon-county.org/" + p for p in
        ("238/Library", "248/Yerington", "620/Online-Resources", "m/faq?cat=23")}


def directory(proof, lib, lines, office):
    key = lib["id"]
    name, location = proof["name"], proof["location"]
    require(lines[:2] == ["Nevada State Library, Archives & Public Records", "Public Libraries"]
            and len(lines) >= 6 and location_re(lib).fullmatch(location)
            and proof["sources"] == [DIRECTORY] and proof["role"] == "state_library",
            "expected Nevada public library directory entry")
    if key == "NV0005":
        require(lines[2] == "Pahrump Library District" and lines[4] == name, "wrong Pahrump office")
    else:
        require(lines[2] == name, "Nevada directory name missing")
    if key == "NV0015":
        require(name == "Lyon County Library" and lib["name"] == name.upper() + " SYSTEM"
                and "Yerington Branch Library" in lines, "expected Lyon County system and office")
    else:
        require(name_re(lib).fullmatch(plain(name)), "Nevada directory entry differs from roster")
    if key in LISTED:
        require(lines[3] == "Website: " + LISTED[key][0], "Nevada directory site mismatch")
    if key == "NV0027":
        # The directory disagrees with the survey street and ZIP. Both list
        # the same county system, town and phone. Do not infer a local URL.
        require(len(lines) == 8 and lines[3:6] == ["Silverpeak Library", "220 Montezuma St", "P.O. Box 128"]
                and lines[-2] == location + " 89407", "expected Silverpeak entry")
    else:
        i = -4 if re.fullmatch(r"P\.?O\.? Box \d+", lines[-3]) else -3
        require(street(lines[i]) == street(office["address"]) and lines[-2] == location + " " + office["zip"],
                "Nevada office street or ZIP mismatch")
    if key == "NV0012":
        require(lines[4] == "Paseo Verde Library", "wrong Henderson office")
    else:
        require(len(office["phone"]) == 10 and lines[-1].startswith("Phone: ")
                and re.sub(r"\D", "", lines[-1].split(" Ext.")[0]) == office["phone"],
                "Nevada office phone mismatch")


def listed(proof, lib, lines, office):
    key = lib["id"]
    require(proof["url"] == LISTED[key][1] and proof["role"] == "library", "unexpected Nevada library site")
    if key == "NV0015":
        require(not set(proof["sources"]) - LYON and lines[:3] == [
                "Yerington Branch Library", "Physical Address", "20 Nevin Way"]
                and lines[3:4] == ["Yerington, NV 89447"], "unrelated Lyon County page")
    elif key == "NV0012":
        require(any("contact Henderson Libraries at" in row for row in lines), "missing Henderson name")
    else:
        require(lines and name_re(lib).search(plain(lines[0])), "state-listed site needs the library name")
    if key in {"NV0012", "NV0015"}:
        require(any(re.sub(r"\D", "", line) == office["phone"] for line in lines),
                "state-listed site needs the library phone")


def check(proof, lib, raw, office, anchors, record):
    """Handle only the reviewed state, directory-linked and vendor proofs."""
    key, url = lib["id"], proof["url"]
    target = proof.get("linked_to")
    lines = [line for line in raw.splitlines() if line]
    if url in {DIRECTORY, DIGITAL, PHYSICAL}:
        require(not any(p["url"] == url for p in record["perks"]) and
                not any(isinstance(c, dict) and c["url"] == url for c in record["card"].values()),
                "Nevada lists cannot establish benefits or card terms")
    if url == DIRECTORY:
        require("linked_to" not in proof and office, "Nevada directory must be direct")
        directory(proof, lib, lines, office)
        return True
    if key in LISTED and url == LISTED[key][1]:
        require(target == DIRECTORY and anchors.get(target) == "state_library" and "member_name" not in proof,
                "missing Nevada directory")
        listed(proof, lib, lines, office)
        return True
    if host(url) != "nsla.nv.gov" and url not in (VEGAS, DIGITAL):
        return False
    require((target == DIRECTORY and anchors.get(target) == "state_library") or anchors.get(target) == "library",
            "Nevada partner needs a local or directory proof")
    require("member_name" not in proof and proof["role"] == (
            "vendor" if url in (VEGAS, DIGITAL) else "state_library"), "incorrect Nevada partner role")
    sources = {url}
    if url == VEGAS:
        require(key == "NV0008" and lines == [
            "Member libraries - Las Vegas-Clark County Library District - OverDrive", "Partner libraries",
            "You can use your Las Vegas-Clark County Library District card to borrow titles from these partner libraries:",
            "Henderson Libraries"], "expected directional Henderson partner statement")
    elif url == LEARNING:
        sources.add(LICENSE)
        require(key == "NV0018" and lines and lines[0].startswith("LinkedIn Learning for Public Libraries - Statewide")
                and lines[1:] == ["Participating Nevada Public Libraries", "North Las Vegas Library District"],
                "missing North Las Vegas license entry")
    elif url == DIGITAL:
        require(len(lines) == 2 and lines[0] == "Support - Nevada Library Cooperative - OverDrive"
                and (name_re(lib).fullmatch(plain(lines[1])) or
                     (key == "NV0027" and lines[1] == "Esmeralda County Libraries- Silver Peak Library")),
                "wrong Silver Star participant")
        for p in record["perks"]:
            if any(a["url"] == DIGITAL for a in p.get("additional_sources", [])):
                require(any(a["url"] == GUIDE and a["quote"] == OFFER for a in [p, *p["additional_sources"]]),
                        "Silver Star needs both participant and offer")
            for a in p.get("additional_sources", []):
                if a["url"] == DIGITAL:
                    require(a["quote"] == lines[1] and a["date_read"] == proof["date_read"],
                            "cite only the matching Silver Star entry")
    elif url == GUIDE:
        require(lines and lines[0].startswith("Libby - Nevada Library Cooperative - Nevada State Library")
                and "Silver Star eLibrary" in lines and OFFER in lines, "missing Silver Star offer")
        for p in record["perks"]:
            citations = [p, *p.get("additional_sources", [])]
            if any(a["url"] in (GUIDE, DIGITAL) for a in citations):
                require(any(a["url"] == DIGITAL for a in citations) and any(
                    a["url"] == GUIDE and a["quote"] == OFFER and a["date_read"] == proof["date_read"]
                    for a in citations), "Silver Star needs both participant and offer")
    elif url == PHYSICAL:
        sources.add(POLICY)
        label = {"NV0002": "Beatty Library", "NV0007": "MyBrary (Elko/Eureka County Library)"}.get(key)
        require(len(lines) == 3 and lines[:2] == [
            "Library Cards & Policies: Nevada Library Cooperative Libraries", "Nevada Library Cooperative"]
            and (lines[2] == label if label else name_re(lib).fullmatch(plain(lines[2]))),
            "wrong Nevada physical borrowing participant")
        for p in record["perks"]:
            if p["url"] == POLICY:
                require("check out material from the NSL" in p["quote"] and any(
                    a["url"] == PHYSICAL and a["date_read"] == proof["date_read"]
                    and lines[2] in a["quote"].splitlines() for a in p.get("additional_sources", [])),
                    "borrowing needs its own named participant")
    else:
        raise ValueError("unreviewed Nevada partner source")
    require(set(proof["sources"]) == sources, "unrelated Nevada partner page")
    return True
