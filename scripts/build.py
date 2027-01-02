"""Rebuild the FY 2024 roster and worker assignments from the IMLS ZIP."""
import csv
import gzip
import hashlib
import io
import json
import sys
from collections import Counter
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
SHA256 = "73910b723f23d5ab6a45d472195621d5733a26c79e089494ae1e45f908bbbb8c"


def count(value):
    return int(value) if value and int(value) >= 0 else None


def build(archive):
    if hashlib.sha256(archive.read_bytes()).hexdigest() != SHA256:
        raise ValueError("IMLS archive changed. Review source and field mapping before updating.")
    with ZipFile(archive) as source:
        raw = source.read("CSV/PLS_FY24_AE_pud24i.csv")
    rows = list(csv.DictReader(io.StringIO(raw.decode("cp1252"), newline="")))
    by_id = {row["FSCSKEY"]: row for row in rows}
    aliases = json.loads((ROOT / "data/identity-aliases.json").read_text())
    for key, alias in aliases.items():
        if alias["address"] != by_id[key]["ADDRESS"] or alias["zip"] != by_id[key]["ZIP"]:
            raise ValueError(f"Identity alias address differs from the survey for {key}")
    if __package__:
        from .identity import check_office_row, street
    else:
        from identity import check_office_row, street
    partners = json.loads((ROOT / "data/partners.json").read_text())
    for path in (ROOT / "data/identities").glob("??/*.json"):
        for proof in json.loads(path.read_text())["proofs"]:
            if proof["role"] != "directory":
                continue
            row = by_id[path.stem]
            snapshot = ROOT / "pages" / row["STABR"] / path.stem / proof["snapshot"]
            with gzip.open(snapshot, "rt", encoding="utf-8") as stream:
                lines = [line.strip() for line in stream if line.strip()]
            if partners[proof["url"]]["match"] == "office_row":
                check_office_row(proof, dict(id=path.stem, state=row["STABR"], name=row["LIBNAME"],
                                 city=row["CITY"], county=row["CNTY"]), lines, partners[proof["url"]],
                                 dict(address=row["ADDRESS"], zip=row["ZIP"], phone=row["PHONE"]), aliases)
                continue
            expected = 4 if partners[proof["url"]]["match"] == "county_offices" else 7
            if (len(lines) != expected or street(lines[-2]) != street(row["ADDRESS"]) or
                    lines[-1].split()[-1] != row["ZIP"]):
                raise ValueError(f"Directory address differs from the survey for {path.stem}")
    libraries = [
        dict(id=r["FSCSKEY"], name=r["LIBNAME"], state=r["STABR"],
             city=r["CITY"], county=r["CNTY"], website=None,
             population_served=count(r["POPU_LSA"]), branches=count(r["BRANLIB"]))
        for r in rows
    ]
    libraries.sort(key=lambda lib: lib["id"])
    if len(libraries) != 9249 or len({lib["id"] for lib in libraries}) != len(libraries):
        raise ValueError("Unexpected row count or duplicate library key")
    lines = (json.dumps(lib, ensure_ascii=False) for lib in libraries)
    (ROOT / "data/libraries.json").write_text("[\n" + ",\n".join(lines) + "\n]\n", encoding="utf-8")

    # Retain the administrative office address only for identity checks.
    offices = {k: dict(address=by_id[k]["ADDRESS"], zip=by_id[k]["ZIP"]) for k in sorted(by_id)}
    (ROOT / "data/survey-addresses.json").write_text(
        "{\n" + ",\n".join(f'{json.dumps(k)}: {json.dumps(v, ensure_ascii=False)}'
                          for k, v in offices.items()) + "\n}\n", encoding="utf-8")

    # Montana uses the survey's state-assigned ID for public ASPeN profiles.
    montana = {k: {"libid": r["LIBID"], "phone": r["PHONE"]}
               for k, r in sorted(by_id.items()) if r["STABR"] == "MT"}
    (ROOT / "data/montana-survey.json").write_text(
        json.dumps(montana, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    for state, filename in (("IL", "illinois-phones.json"), ("MI", "michigan-phones.json"),
                            ("MN", "minnesota-phones.json"), ("NH", "new-hampshire-phones.json"),
                            ("NV", "nevada-phones.json"), ("NY", "new-york-phones.json")):
        phones = {k: r["PHONE"] for k, r in sorted(by_id.items()) if r["STABR"] == state}
        (ROOT / "data" / filename).write_text(json.dumps(phones, indent=2) + "\n", encoding="utf-8")

    counts = Counter(lib["state"] for lib in libraries)
    groups = [[] for _ in range(6)]
    loads = [0] * len(groups)
    for state in sorted(counts, key=lambda code: (-counts[code], code)):
        i = loads.index(min(loads))
        groups[i].append(state)
        loads[i] += counts[state]
    for i, group in enumerate(groups, 1):
        (ROOT / f"shards/shard-{i}.txt").write_text("\n".join(sorted(group)) + "\n")
        print(i, loads[i - 1], *sorted(group))


if __name__ == "__main__":
    build(Path(sys.argv[1]))
