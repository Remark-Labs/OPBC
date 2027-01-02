# OPBC record format

Use one UTF-8 JSON object in `perks/<state>/<id>.json`, e.g. `perks/AK/AK0001.json`.
Copy the uppercase state and exact FSCSKEY from the roster. The path identifies
the library. All fields shown below are required. Use only the documented fields. Do not duplicate
keys. No file means unprocessed.

**A null roster website means the FY 2024 public-use entity file supplies no URL.** Identify the official
site from a trustworthy public directory or government source and match name,
city and state before reading it. Never bulk-label missing survey URLs as
`no_website`. If identity is unresolved, leave it pending and flag the ID in
your worker log.

## Source identity

Each system needs a companion file at `data/identities/<state>/<id>.json`.
See [Elba](../data/identities/AL/AL0039.json) for two sites and
[Adamsville](../data/identities/AL/AL0090.json) for a cooperative.
Check the candidate against public directory or government evidence. Then
confirm the roster name, city and state in the page itself. Search results,
a familiar domain, an area code or a matching library name alone cannot do this.

- `proofs` is an array. Each proof supplies `role` (`library`, `parent`,
  `state_library`, `vendor`, identity-only `directory` or corroborating
  `association`), `url`, `date_read`, `snapshot`, `name`,
  `location` and `sources`. Use a library’s municipal department as
  `library`. Establish membership before using a cooperative. A library
  directory entry by itself establishes no entitlement to a service.
- Copy the name and city with state verbatim from a single page listed
  in `pages_read`. The validator checks spelling against the roster with
  limited punctuation, capitalization and whitespace normalization.
  It accepts the state name or uppercase postal abbreviation. A lowercase
  or mixed-case postal code on a library page requires the full matching
  survey street, city, code and ZIP together. Leave a different name or
  city pending until the discrepancy is resolved.
  For partner pages, the name and address must refer to the same entry.
  A vendor must identify the actual library. A generic help page is insufficient.
- Keep the evidence as trimmed text in the library’s usual gzip directory.
  Reuse a page snapshot if it already contains both excerpts. Otherwise
  use a dedicated file such as `identity-1.txt.gz`. Retain only public
  information. Two excerpt lines from the same page can be separated by
  a blank line. Do not represent the gap as a continuous quote.
- `sources` enumerates the exact reviewed URLs this proof covers, including
  its own URL. Check the same host and organization for each. Never combine
  separate tenants, library profiles or unaffiliated links. Every distinct
  URL in `pages_read` must occur once across the proofs. Use `unresolved: []`
  and `attempted: null` for a new content record.
- With no content pages, use empty `proofs` and `unresolved` arrays. Set
  `attempted` to an object with the directory or failed access `url`,
  `date_read` and `details` documenting the match and access result.
  A retrospective check of an existing log uses `date_checked` instead
  of attributing a new visit to that date. Never visit a prohibited site.
- The initial audit lists individual unresolved URLs in older files.
  [The frozen manifest](../data/identity-baseline.json) fingerprints
  those records at the audit boundary. It permits only unchanged legacy
  content while identity proofs are collected. Never add an exception.
  Complete the proofs before amending content. An unresolved system
  cannot count as a verified read. For each correction use the
  [correction log](../data/identity-corrections.json). Record the library
  `id`, original `source` URL, `reason`, counts `removed` and `recited`, and
  `kind`. Use `wrong_library` for a different system, `location_evidence`
  when the address or place name describes another subject, and
  `source_scope` for unsupported use of a partner’s terms. A withdrawn
  location page cannot serve as that library’s identity proof. Its actual
  services may still be cited once the host is verified independently.
  Inspect the address in context. A museum, event venue or book title
  can share the library’s city, state and ZIP.

### Withdrawing a false location

Log the original proof URL as `location_evidence`. Remove the proof and
any partner proofs linked to it. Put the exact set of URLs they covered
in `unresolved`. Retain every other valid proof. Leave the entire library
record unchanged, including visits and citations, until the sources are
verified again. Keep snapshots referenced by the record. Use a separate,
verified address page to restore the match.

For records already verified at PR #302, the frozen withdrawal index
recognizes only the previously merged record, the withdrawn proof URLs
and their precise set of dependent URLs. It cannot authorize a new record
or a change to a claim. Do not edit either frozen index. Reopened records
stay out of verified counts.

### Name differences and shared programs

Keep diacritics in the quoted name and location. The spelling comparison
allows the survey to omit an accent. A different name requires a reviewed
entry in [identity-aliases.json](../data/identity-aliases.json) keyed by
FSCSKEY. Verify its official URL, exact public name, survey street address
and ZIP against the original administrative entity file. Keep the name,
street, city, state and ZIP on the same public page. Preserve the page’s
exact wording. The validator recognizes street abbreviations, compass
directions and first through tenth as ordinals. After the complete street
it accepts a suite, PO box (including “POB”) or “on Hwy” route note.
A leading house number written as “One” may appear as “1”. A house number such as
71-100 must remain intact. Check the street number, type, direction and
ZIP against the survey. The roster builder checks registered addresses
and ZIPs against the original survey.

A linked `name` or `name_city` proof may use `member_name` for a second
name the library itself uses. See [Potter County](../data/identities/SD/SD0084.json).
Check that the name refers to this system in context. The exact alternate
name must be present in the verified local excerpt (up to 1,200 characters)
and form an entire membership row or name cell. Keep all applicable city
and library classification checks. Only the words “public”, “free”,
“community”, “Carnegie” and “library” may differ, with “library” required
at the end. Other words must match in order. The roster name must be unique
in its state and the alternate cannot match another system there.

For Nevada, use a direct library proof or a `state_library` proof from
the public library directory. Keep the named entry, town, state, street,
ZIP and phone together. For a linked local page include the directory’s
website field and verify the local title or phone. See [Lyon County](../data/identities/NV/NV0015.json).
Preserve conflicting addresses as printed and document the evidence for a
match in [decisions](decisions.md). The [Nevada checks](../scripts/nevada.py)
require the named OverDrive entry plus the Libby guide for Silver Star.
State library borrowing needs the separate physical participant list and
card policy. Use `linked_to` for the verified library or state directory.
A directory alone cannot supply a benefit or card rule. Keep an access
review when only partner pages are available.

The Clinton-Essex-Franklin Library System (CEFLS) publishes a separate
profile for each member. A parent proof covers its own profile and reviewed
shared pages only. For the [reviewed names](../scripts/identity.py) in
`CEF_MEMBERS`, retain the profile title, member label, contact address, ZIP
and phone. Cite the dated profile alongside each regional benefit. For
[Keene Valley](../data/identities/NY/NY0117.json) and the three other linked
local sites, keep the website label from the profile and the local name and
library phone. The Ticonderoga proof covers only the town’s Black Watch
library page. The provider list for Schroon Lake and Malone confirms
membership. The regional guide must substantiate the actual formats.

For Southern Tier, register each digital guide as a `parent` program with
the exact guide heading and named provider list. The guide and provider
proofs use `linked_to` for the same independent library or office proof.
Each regional perk needs the dated member entry as an additional source.
The directory may only establish participation. The digital card guide
supports online signup for service area residents.
[Savona](../data/identities/NY/NY0095.json) needs the provider’s exact
website link plus the alternate name on the verified Benedek homepage.
[Wayland](../data/identities/NY/NY0096.json) uses an independent office
row, the local page’s library name, matching survey phone and link to the
system’s digital card guide. Preserve the link target next to its label.

For Finger Lakes Library System, a `parent` proof saves the public
guide heading, member section, county, town, exact link target and
New York service area statement. Use `linked_to` for the independently
verified library site. The parent proof covers only the public guide,
member directory, One Card and interlibrary loan pages. Preserve the
original URL scheme and host when recording a directory link.
[Ovid](../data/identities/NY/NY0149.json) and Groton require the same
domain in a second directory with the library name and county. That
directory establishes membership only. For OverDrive partner borrowing
save the named member and the complete lending statement on the same
page. Both proofs must point to the same verified library.

For Minnesota’s Arrowhead Library System, a `parent` proof saves the
directory heading and a single entry with the library name, phone and
full address. Check the name, town, state, ZIP and phone against the survey.
To use its homepage link as `website`, save the exact link target directly
above the name and match the survey street too. The local `listed_by` proof
must reproduce the same library name on the exact linked homepage. See
[International Falls](../data/identities/MN/MN0021.json). A digital
collection listing alone cannot establish regional card eligibility.

A Montana ASPeN organization profile must match the state-assigned
`LIBID` in the [survey extract](../data/montana-survey.json). It establishes
identity only. To verify the listed website, save the directory heading,
library classification, phone, name, street, city/state/ZIP, “Visit Website”
label and its exact link target as in [Boulder](../data/identities/MT/MT0007.json).
Record that target in `website`. Check the phone and full office address
against the survey and register any alternate name. Academic membership
alone cannot support public access. A public member row must give the
matching name, city and public classification. Preserve a separate provider
entry for a district whose roster name differs from the state listing.

For a local proof using this profile, replace `location` with `listed_by`
pointing at the profile. Save the site name and corroborating local text.
Use the linked path and its descendants on HTTPS. A shortened title must
retain distinctive name words and match a local phone or location. Record
an observed www-to-apex redirect in `redirect_from` only when the phone
and location both match. A county system proof on its government page
must also name the local library and give the listed host. Keep a local
access review whenever the state profile is the only identity anchor.

For a county library page with sibling URLs, register a `department_menu`
in [partners.json](../data/partners.json) under the exact state-listed
URL. Include the `system` ID, county role `parent`, state, menu heading
and a `links` map of reviewed URLs to their visible labels. The local
proof must carry the full library name and matching survey phone. In the
excerpt keep the menu heading at the start of its own block and put each
link target immediately before its label. Separate blocks with blank
lines. Only the named department can use these links. See
[Sidney-Richland](../data/identities/MT/MT0064.json).

Montana directory comparisons allow three narrow variations.

- If a 20-character survey town loses its final “s”, keep the full
  spelling in the state profile and local contact evidence. Require
  the exact system name, same full location, ZIP and phone locally.
- For a recorded www redirect with a mixed-case postal abbreviation,
  the local line must include the name, street, town, state, ZIP and
  survey phone. A final cardinal direction in the survey address may
  precede the street name on that line.
- Keep a trailing encoded space in the state listing. A municipal
  `.gov` page without that one space needs the matching street and
  phone on the page and can cover only its own URL.

A member list can establish participation alongside a separate local proof.
See [Centerville](../data/identities/SD/SD0006.json). Check the program and
the jurisdiction before registering its exact page in
[partners.json](../data/partners.json). For that page alone, use `linked_to`
in place of `name` and `location`. Point it at an independently verified
local proof in the same record or the specific directory proof allowed
below. Keep the official program heading on its own
line in the dated snapshot, plus the evidence below.

- `card_acceptance` covers only the reciprocal answer. Register the
  lending system ID as `provider` and its exact policy sentence as `quote`.
  Its verified local site and own reciprocal answer must confirm the
  same URL and quote. The sentence must name the unique beneficiary
  library. Link to that library’s own proof and keep the direction of
  acceptance explicit. See [Harlem](../data/identities/MT/MT0036.json).
- `name_city` requires the full member name followed by its city on the next
  line of the member list. Do not join unrelated rows.
- `name` requires the full name on its own line. It must be unique in the
  state's roster. Use a list whose jurisdiction and membership are clear.
  A vendor list registered with `county_suffix: true` can append the survey
  county in parentheses, for example `Wells Public Library (Faribault Co.)`.
  Keep the entire line. The county must match the same roster entry.
  A registered `city_prefix: true` permits the exact roster city and a
  spaced hyphen before the full library name, as in `Chester - Hamilton
  Memorial Library`. Retain the whole entry.
- `joined_name_city` requires the full library name and town concatenated
  on one line in a program provider’s table. Keep the column heading in
  the snapshot. Use the provider role `vendor` for the program operator,
  including a public agency such as Massachusetts DCR.
- `statewide` requires an official state library page and an independently
  verified local site. The primary benefit quote must explicitly describe
  statewide access. The URL, type, service and quote must match the
  state record. Include a separate citation from the linked local library
  naming the service. Never use a statewide benefit to infer local card rules.
- `office_row` identifies a system in a state directory. Keep the state
  heading, table header and exactly one intact row from the page. Use the
  row’s library name and town in `name` and `location`. The office street,
  town, ZIP, county and phone must all match the survey. County names
  may differ in spacing or capitalization, as in De Witt and Dewitt.
  A registered alternate name normally needs an independent local or
  parent listing under the survey name. See the Matteson exception below.
  The directory cannot substantiate a perk or card rule.
  Require a separate named provider entry from `vendor_urls` and preserve
  any local access review. See [Goose Creek](../data/identities/IL/IL0136.json).
  On Illinois SHARE, the forms “Du Quoin” and “Twp” require the full
  survey office address and phone in the same member row.
  In Michigan, an independently matched office can also support the
  survey town followed by the full library name on Download Destination.
  On Southwest Michigan’s list, MI0220 prints Saint Joseph as St. Joseph
  before the full name. Traverse’s MI0342 uses the full name with the
  suffix “Main Library”. These labels identify the system for membership
  only. See [Clawson](../data/identities/MI/MI0036.json).
- For Michigan OverDrive partner borrowing, cite the **home collection’s**
  full reciprocal borrowing statement and partner list. It must match
  that provider’s statement in the [Michigan record](../perks/_state/MI.json).
  Give one additional citation for the specific member on the same dated
  page. Preserve both in its snapshot. A reciprocal list does not establish
  which formats are in the home collection.
  For Minnesota, preserve the survey ZIP and full office phone when the
  direction follows the street type in Pine Island or Brownsdale. Require
  the phone directly after the address on Comfrey’s municipal library page.
  [Lake City](../data/identities/MN/MN0081.json) names its town and
  southeastern Minnesota in adjoining sentences. Its proof also requires
  the independent office row and SELCO membership.
- For New Hampshire Downloadable Books, combine the state reader guide
  with the exact entry in the provider list. Patten Library requires the
  independently matched [North Haverhill office](../data/identities/NH/NH0221.json).
  Only the exact municipality can be omitted from that system’s name and
  no other New Hampshire system may have Patten in its name. Chichester’s
  municipal “Town Library” label requires the full survey address and
  the office phone immediately following the ZIP.

- Minnesota `member_labels` in the partner registry bind a reviewed provider
  spelling to a single survey ID and verified local page. Preserve the
  entire entry, including any county or combined label. Check each county
  against the survey. A different spelling on the local page still needs
  its own proof. Collection citations must reproduce the provider’s exact
  entry and date. See [Owatonna](../data/identities/MN/MN0085.json).
- Plum Creek’s shared e-book statement comes from the verified Wabasso
  city page. Its use for other libraries requires the exact member entry
  and an independent office or library proof. On the Plum Creek list,
  Luverne follows the Rock County name and Hendricks is omitted before
  Siverson. Match the remaining words exactly and verify the town in the
  office row. For Jackson and Marshall retain the complete headquarters
  label including “Part of” and the system name. Meinders requires the
  city shown in the roster prefix, the street and state in its location
  line, and the ten-digit survey phone on the same FAQ.
- For Minnesota CareerForce, save one location heading and the office
  block from “Location Details” through the telephone. Match the library
  town or county, street, ZIP and phone to the survey. The location
  citation must include the heading and street. It supports only that
  office’s job-search assistance. Keep the library access finding separate.
- `member_office` links a partner’s shortened participant name to an
  independent `office_row` using `linked_to`. Register the exact label by
  survey ID, the heading, and the allowed URLs in `data/partners.json`.
  Preserve the participant name, street, city, state, ZIP and phone in
  one consecutive block. The phone must match all ten survey digits.
  The office directory must give the full survey street, town and county.
  On the Museum Adventure Pass list only, IL0146 prints Dundee for East
  Dundee and IL0329 omits South from 801 School Avenue. Matteson Public
  Library is the same shortened name in both listings for IL0329. These
  two reviewed variations apply only to those entries. See
  [Matteson](../data/identities/IL/IL0329.json). Membership establishes
  identity. Cite the benefit separately from the program’s own terms.
- `collection` links an operator’s benefit statement to a particular
  participant list. Register the operator’s exact statement, service
  name, types and allowed `membership_urls`. Match the state record.
  Point the operator proof’s `linked_to` at the list and the list’s
  proof at an independent library or office proof. Each perk needs the
  exact dated operator statement and an additional citation naming this
  library on that list. A card prompt, login message or navigation label
  cannot establish available formats. See [Arcola](../data/identities/IL/IL0016.json).
- `survey_directory` is for an identity-only `directory` entry. See
  [Adair County](../data/identities/MO/MO0015.json). Keep the state heading,
  FSCSKEY line, full system name, location label, location name, street and
  city/state/ZIP on seven nonempty lines from the same system entry.
  Use only a central or branch location at the administrative office’s
  survey street, city, state and ZIP. Never infer a system benefit from a
  branch. Keep the original ZIP in `location`. Both the build and offline
  validation compare the address to the administrative entity, allowing
  common written forms such as East and E. Directions must agree.
  The directory can reproduce survey data,
  so it cannot independently establish participation. Require the unique
  system name on the state library or statewide library association list
  (`state_url`) and on the specific provider page used for each offer.
  An `association` proof is only valid as this second directory check.
  See [Pike County](../data/identities/KY/KY0093.json). Register these pages in `vendor_urls`.
  Each proof uses `linked_to` with the directory URL. One provider’s list
  cannot establish membership in another provider’s program.
  For name lists, an initial “St.” may stand for “Saint” in the survey
  name. The uniqueness check counts both forms together within the state.
  Cite the vendor’s actual offer. Neither directory can support card terms
  or benefits. Keep the local access review open for partner-only records.
- A state library’s `state_counties` directory identifies a library with
  the state heading, the “Public Libraries in … County” heading and one
  complete “Library Name, Town” line. The county, name and town must match
  the survey. “Twp” may stand for “Township” on this list. Preserve the
  original spelling. See [Muncie](../data/identities/IN/IN0138.json).
- For `county_offices`, use an official county government library directory.
  Save the county heading, full system name, physical street and city with
  state and ZIP from one listing. Match the survey county, name and entire
  office address. Keep the ZIP in `location`. See
  [York Township](../data/identities/IN/IN0094.json).
  Neither type of directory establishes a benefit. Link a separately
  registered provider entry naming the system to the directory. Any state
  program description must link to the same proof and require this exact
  membership list. Keep the local review open for partner-only systems.
- A registered `state_offices` page from a state library can identify a
  system using five lines from a single entry. Keep the directory heading,
  county and “Main Office” label, full library name, physical street and
  city/state/ZIP. Preserve the ZIP in `location`. The county, street, city,
  state and five-digit ZIP must match the survey. A trailing PO box or
  ZIP+4 extension is allowed. Register a different official name at this
  URL in the alias list. Only a trailing “ - Main Library” may be omitted
  when matching that name on the provider page. Require the named vendor
  membership entry and link any program description to the same office
  proof. The directory cannot support card or benefit claims. Keep the
  local review open for partner-only evidence. See
  [Franklin County](../data/identities/KY/KY0034.json).
  For a statewide office list organized by participant instead of county,
  register its exact `office_section` as the second line in place of the
  county main office label. Retain only the library name, street and
  city/state/ZIP from the corresponding row, omitting contact names.
  Match the full survey office address and check alternate names against
  the provider. See [Vernon Township](../data/identities/IN/IN0198.json).
- A state library’s `name_city` list registered with `table_section`
  can establish identity directly. Save exactly the state program heading,
  section title, LIBRARY and CITY column headings, then one complete name
  and town pair in order. Preserve the town in `location`. See
  [Brookings](../data/identities/SD/SD0004.json). Keep the actual program
  terms in the citation snapshot. A provider in the table’s `vendor_urls`
  must separately name the system on its own page. Check statewide name
  uniqueness and link the provider proof to the table. A program using
  this provider requires its own registered page and the same provider
  membership proof. Keep a local access review open for partner-only cases.
- `state_members` is a state library’s public membership list with the
  state in its heading. Save exactly the heading, the public library
  section heading and a single complete “Library Name, Town” row. Use
  the verbatim town in `location`. Check the row in its original section.
  Both fields must match the roster. This establishes only the registered
  directory URL and can anchor the specific `program` pages that reference
  it in `membership_url`. Point their `linked_to` directly at the directory.
  Keep a separate local access review when a local source is unavailable.
  A confirmed member can still have an unread local website.
- `program` is for a state library's explanation of a specific shared
  program. It also requires the registered membership page for that program
  to name the same local library. A program description cannot be its own
  membership evidence.

When an official state library maintains both a member list and a public
directory, its directly verified profile can supply the name, city and
state for that state program. Register the exact `directory_prefix` and
`entry_type` on the `name_city` rule. Require a numeric profile ID and
the matching classification on the line immediately after the member city.
See [Ronan](../data/identities/MT/MT0058.json). A state profile alone
cannot count as a local read or clear a local access exception.

The source link establishes attribution only. Each card or perk claim
still requires its own supporting sentence. A library describing another
library's program or a vendor's general instructions cannot establish a perk.

## Example

This fictional example shows the complete structure. It is not census data.

```json
{
  "status": "done",
  "card": {
    "residents": {
      "details": "Free for town residents",
      "quote": "Town residents can get a free library card.",
      "url": "https://library.example/cards",
      "date_read": "2026-01-31"
    },
    "non_residents": "unknown",
    "non_resident_fee": "unknown",
    "statewide": "unknown",
    "reciprocal": "unknown",
    "online_signup": "unknown"
  },
  "perks": [
    {
      "type": "library_of_things",
      "name": "Drill",
      "details": "Tool loan",
      "limits": "Seven days",
      "restrictions": "Adult cardholders",
      "quote": "Adult cardholders can borrow a drill for seven days.",
      "url": "https://library.example/tools",
      "date_read": "2026-01-31"
    }
  ],
  "pages_read": [
    {"url": "https://library.example/cards", "date_read": "2026-01-31", "snapshot": null},
    {"url": "https://library.example/tools", "date_read": "2026-01-31", "snapshot": "tools.txt.gz"}
  ]
}
```

## Status and evidence

- `done` requires at least one supported perk. All other statuses require `perks: []`.
- `no_website` means no public library site could be identified after checking reliable sources. Use an empty page list and all six card values set to `"unknown"`.
- `site_unreachable` means a known site was down or timed out twice.
- `blocked_by_robots` means robots rules prevented the review.
- `nothing_found` requires at least one page read and no supported perks. It does not assert that a library offers none.

Use the literal string `"unknown"` for each unsupported card fact. Otherwise
provide an object with nonblank details, an exact supporting sentence, the
HTTP(S) page URL and UTC reading date (YYYY-MM-DD). Include fee amount,
currency and period when stated. A negative claim also requires evidence.

Each perk field is a nonblank string. Choose a [taxonomy](../data/taxonomy.json)
key for `type` and use canonical service spelling for `name` when available.
Classify by the benefit actually described. For instance, use Libby under
magazines for magazine access. Record distinct supported benefits separately.
Avoid duplicates across pages. Use `other` only for an explicitly supported
benefit outside the named types. Use `"unknown"` for unstated limits or
restrictions. Omit a perk if the page provides no supporting sentence.
Quote the sentence verbatim without adding quotation marks to the value.

### Additional evidence for a perk

Keep the full service sentence in `quote`. Include nearby supporting sentences
there if they form one continuous excerpt. If another passage or page supplies
a price, restriction or other detail, a perk may also have a nonempty
`additional_sources` array. Each entry contains exactly `quote`, `url` and
`date_read`. For example, a fee schedule can supply an exact price row
alongside the required sentence establishing the service. Preserve the row's
label and units. Omit any detail without evidence.

Every extra quotation must match a saved page for that URL and date, including
when the source is the same page. Do not splice separate parts of a page into
a single quotation or repeat the same citation. Check every cited passage in
a precision review and count the perk once.

## Pages and snapshots

List each successfully read content page once per URL and UTC date, including
pages without findings. Exclude robots files, failed requests and redirects.
Every citation must match a page by URL and date. For every page supporting a
perk, save the main text (including the exact sentence) as gzip-compressed
UTF-8 in `pages/<state>/<id>/<snapshot>`. Use a unique basename ending in
`.txt.gz` per page, e.g. `2026-01-31-02.txt.gz`. Use JSON null for unsaved pages.
Remove menus, scripts, footers, cookie notices and unrelated material.
Save no credentials, private data or raw HTML. Reuse the same snapshot for all
perks on that page. Keep every quoted card sentence when trimming a saved
page. The validator checks all quotes against that snapshot after normalizing
whitespace. A page cited only for card rules can still have a null snapshot.
Save its evidence when available so it can be checked offline.
Reviewers still check that quotes are full sentences and support the claims.

Run `python3 scripts/validate.py` from the project root. It checks local files
only and does not contact library sites.

## Coordinator records

Use `perks/_state/<code>.json` for the 50 states and DC, with snapshots in
`pages/_state/<code>/`. Required keys are `coverage`, `perks` and `pages_read`.
Coverage maps each of `databases`, `park_passes`, `shared_ebooks` and
`reciprocal_cards` to `pending`, `documented` or `not_found`. Only use
`not_found` after reviewing relevant official sources and logging the search.
It means no supported offer was found. Never infer that no program exists.
Keep incomplete files pending until all four topics have been reviewed.

Use the same page and perk fields as local records. Add `topic` (one coverage
key) and `scope` (the geographic or participating-library boundary) to each
state perk. Every documented topic needs a perk. Assign regional benefits only
to participating areas. Do not propagate state benefits to local files.

For access exceptions the coordinator maintains `data/reviews/<id>.json`.
Include the matching `status`, source `url`, initial `date_read`, `details` and
`retries`. For verified `no_website`, cite an authoritative directory, detail
the independent checks and use an empty retry list. For `site_unreachable`,
use the failed official URL and record failures as objects with `url`,
`date_read` and `details`, at most one retry entry per subsequent UTC day.
Never count a rate limit, challenge or robots denial as an outage. If recovered,
replace the provisional record with the actual review and remove the exception
file in the same PR. Git history preserves prior attempts. Blocked sites remain
open for review without circumventing restrictions.

A coordinator review matching `nothing_found` or `done` with an empty `retries` list
flags a title-only, navigation-only or otherwise incomplete read. Reference the
local page in `url` and describe the gap in `details`. A `done` flag applies when
an official partner explicitly names this library and documents a benefit but
the local site still needs review. General statewide availability is insufficient.
An open flag excludes the record from read counts and condition 2. Keep the original
worker file so another worker does not accidentally duplicate the investigation.

If an official program names the system and confirms a benefit, preserve
that benefit under `done` even when the local library has no website.
For these partner-only records, include `local_status` in the coordinator
review when the local result is known. Use `blocked_by_robots` for an
explicit exclusion or `nothing_found` for an incomplete visit. Both stay
open. Use `no_website` only after independently confirming the missing
local site with the directory and search evidence described above. This
resolves the local website question while keeping it outside the read count.
A partner listing alone never establishes that a local website is missing.
Keep the source naming the library and the service terms with the perk.
For an unreachable site with independent program evidence, set the record
and review status to `done` and the review's `local_status` to
`site_unreachable`. Preserve the original failure URL, date and retry history.
The system remains provisional for conditions 1 and 2 until the same two
later UTC retry days are documented. It never counts as a local read from
partner evidence alone. If the site recovers, review it and retain the
supported partner benefits when replacing the record and clearing the flag.

## Retired services

Boundless (formerly Axis 360) closed in December 2025. Exclude it as a current
digital service even when an older library page still promotes it. Preserve
verbatim references in evidence for another supported service. Record a
replacement only when a source establishes access for the library in question.

## Common service boundaries

Use the following keys when a record documents these services, even if its
source groups them under a broader heading.

| Type | Include | Keep separate |
| --- | --- | --- |
| `interlibrary_loan` | Requests fulfilled by a different library through the home library, including consortium delivery | In-person reciprocal cards, local holds and purchase suggestions |
| `public_computers_and_wifi` | Public terminals, on-site laptops, guest computer passes, internet and Wi-Fi | Take-home devices and hotspots, equipment for creative work |
| `document_services` | Printing, faxing, copying and ordinary document scanning, including remote print jobs | 3D printers, studio equipment and archival digitization |
| `borrowing_holds_and_fines` | Local borrowing terms, renewals, hold management and waived late fees | Eligibility and registration fees belong in `card`. Keep unrelated delivery services separate. |
| `delivery_and_pickup` | Home or postal delivery of loans, mobile libraries, smart lockers, curbside and drive-through collection or returns | Routine desk pickup and holds stay under circulation. Requests to other libraries stay under interlibrary loan. Free books for families to keep are gifts. |
| `accessible_reading_and_technology` | Adapted formats, talking book libraries, screen readers, magnifiers and support using assistive devices | Ordinary audiobooks and general computer access keep their own types. A delivery service with an eligibility restriction remains delivery. |

Use the actual service name. If one sentence supports more than one distinct
benefit, cite it for each. A question, menu heading or mention of a service
that is unavailable does not establish access.
