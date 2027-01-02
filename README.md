# Open Patron Benefits Census

A Remark Labs project documenting what a public library card gets you in the
United States. The census covers benefits such as museum passes, borrowed tools,
streaming, classes and research databases. Each published benefit needs a
verbatim sentence and a link to its source.

<!-- coverage:start -->
**Data as of 2027-01-02 UTC** · 9,249 systems listed · 3,633 records · 1,187 libraries read · 65,100 local perks documented.

State and DC research covers 152 of 204 topics with 1376 documented benefits.

Precision and recall are **not yet measured**. See the [audit plan](docs/ACCURACY.md)
and [checkpoint counts](docs/PROGRESS.md). Missing records are pending. A record
counts as read after a substantive local review with source identity evidence.
2,151 records still need identity checks. Their 36,720 local perks are included in the inventory above.
Partner-only findings, unresolved identities and access failures are excluded from reads.
<!-- coverage:end -->

The [roster](data/libraries.json) is a JSON array sorted by IMLS identifier,
with one library per line. It includes every FY 2024 administrative entity in
the 50 states, DC and participating territories. A system can have many outlets.
**IMLS supplies no website addresses.** A null website requires research before
assigning a status. See [sources and reproduction](docs/SOURCES.md).

## Contributing

1. Read the [worker instructions](docs/WORKERS.md), [record format](docs/SCHEMA.md)
   and [perk taxonomy](data/taxonomy.json).
2. Work in your assigned [shard](shards/). Keep quoted evidence and source
   snapshots together. Document judgment calls in [decisions](docs/decisions.md).
3. Run the same offline checks as the pull request workflow using Python 3.11+
   with no external packages.

```sh
python3 -m unittest discover -s tests
python3 scripts/validate.py
```

Submit changes by pull request. Never push directly to main.
