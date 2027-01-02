# Library roster

Downloaded **2027-01-01 UTC** from the Institute of Museum and Library Services
[Public Libraries Survey](https://www.imls.gov/research-evaluation/surveys/public-libraries-survey-pls).
**FY 2024** was the latest posted survey. The [CSV archive](https://www.imls.gov/sites/default/files/2026-06/pls_fy2024_csv.zip)
contains the public-use administrative entity file `CSV/PLS_FY24_AE_pud24i.csv`
(Windows-1252). We use that file alone. See the archive README and
[IMLS data documentation](https://www.imls.gov/sites/default/files/2026-06/PublicLibrariesSurvey_FiscalYear2024_DataDocumentationandUsersGuide.pdf)
for counts, imputation and definitions.

| Output | Survey field | Meaning |
| --- | --- | --- |
| id | FSCSKEY | IMLS system identifier, retained as text |
| name | LIBNAME | Survey name |
| state, city, county | STABR, CITY, CNTY | Physical location of the administrative entity |
| website | unavailable | null for all 9,249 records |
| population_served | POPU_LSA | Legal service area population, including survey imputations |
| branches | BRANLIB | Branches only, excluding central libraries and bookmobiles |

[Survey addresses](../data/survey-addresses.json) keeps the same file’s
physical office `ADDRESS` and five-character `ZIP` fields by `FSCSKEY`.
These fields support identity verification only. The build regenerates
the extract alongside the roster. Validation checks its SHA-256 digest,
all roster IDs, each alias address and each survey directory match offline.

The [Illinois office phone extract](../data/illinois-phones.json)
contains the administrative entity `PHONE` by `FSCSKEY` for 623 systems.
It supports the state directory comparison together with the survey
address, town, ZIP and county. The build regenerates the extract and
validation checks its digest and IDs. Do not treat a phone as a website
or as proof of access to any service.

The [Michigan phone extract](../data/michigan-phones.json) contains
the same FY2024 `PHONE` field for all 396 Michigan systems. The build
and validation apply the same ID and digest checks as for Illinois.
Use the [Michigan directory](https://publiclibraries.com/state/michigan/)
for corroboration only. Preserve a single complete administrative office
row and match a separate named participant on the service provider’s site.

The [Minnesota phone extract](../data/minnesota-phones.json) contains the
same survey field for all 140 systems. The build regenerates these numbers
and the validator checks their IDs and digest. Where an office row is used,
match the [Minnesota directory](https://publiclibraries.com/state/minnesota/)
against the survey office and confirm membership separately.

The [New Hampshire phone extract](../data/new-hampshire-phones.json)
contains the administrative survey’s `PHONE` for all 222 systems. Rebuild
it with the same pinned archive. Use the [New Hampshire directory](https://publiclibraries.com/state/new-hampshire/)
to verify the office and the [state provider list](https://nh.overdrive.com/support/card)
to confirm membership. The [state reader guide](https://nhsl.libguides.com/nhdbpatron/account)
documents formats, card requirements and loan limits. Read January 2, 2027.

The [Nevada phone extract](../data/nevada-phones.json) contains the
administrative survey’s `PHONE` for all 21 systems. The roster build
regenerates it and validation checks the digest and IDs. Read the
[public library directory](https://nsla.nv.gov/find-a-library-directory)
and [Silver Star guide](https://nsla.nv.gov/c.php?g=1483467&p=11161924)
on January 2, 2027. The [OverDrive directory](https://silverstarcoop.overdrive.com/support/card),
[state borrowing list](https://nsla.nv.gov/c.php?g=1324954&p=11302847)
and [card policy](https://nsla.nv.gov/library-cards-and-policies/library-card-application)
were read January 1. Their participation rules differ.

The [New York phone extract](../data/new-york-phones.json) preserves the
same administrative survey field for all 759 systems. The build and
validator check the IDs and source data. The [New York directory](https://publiclibraries.com/state/new-york/)
and [Southern Tier member list](https://stls.overdrive.com/support/card)
were read on January 2, 2027. Match the directory row to the survey
office and cite the guide for the benefit itself.

The [Montana extract](../data/montana-survey.json) keeps the same file’s
state-assigned `LIBID` and `PHONE` for all 84 Montana systems. The builder
regenerates it and validation checks its digest and IDs. Use the state ID
for ASPeN organization profiles. The administrative entity layout in the
IMLS guide gives `CITY` a width of 20 characters. Preserve that value in
the roster even when the verified site gives a longer town name.

Negative survey codes become JSON null (40 populations, 5 branch counts).
Zero remains zero. Source SHA-256 is
`73910b723f23d5ab6a45d472195621d5733a26c79e089494ae1e45f908bbbb8c`.

To reproduce the roster and assignments from the repository root:

```sh
curl -fLSs https://www.imls.gov/sites/default/files/2026-06/pls_fy2024_csv.zip -o /tmp/pls_fy2024_csv.zip
python3 scripts/build.py /tmp/pls_fy2024_csv.zip
python3 scripts/validate.py
```

If the checksum changes, review the new release before replacing any data.
