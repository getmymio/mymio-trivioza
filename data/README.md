# Trivioza offline data

The release includes a local quiz bank in `seed.json.gz`. It covers seven languages and eleven markets using GBP, USD, CAD, PLN, EUR, CHF, SEK and MXN. Trivioza seeds its SQLite database without a network connection.

## Origins and permissions

- The structured country, capital, and chemical-element facts and entity labels in `facts.json` come from [Wikidata](https://www.wikidata.org/wiki/Wikidata:Data_access). They are available under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). The snapshot keeps the item identifiers for attribution and review. The seeder excludes multiple or unresolved capital entries and compares language labels directly.
- The separately identified English questions marked `Open Trivia DB` are from the [Open Trivia DB API](https://opentdb.com/api_config.php). The original contributor pool and the HTML-decoded, reordered version distributed here are available under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). This attribution applies to the Open Trivia DB records in both `facts.json` and `seed.json.gz`.
- Trivioza contributors authored the other localized prompts, rebuses, numerical questions, survey-style boards, and national packs. The scored answers in the survey boards are editorial game weights. The rarity values for countries and elements are deterministic gameplay ranks.
- The national toggle adds local question and clue packs, regional answer boards, and local emoji idioms. Price Check uses the selected market and currency.

## Price Check

- The offline [retail snapshot](retail-offers.json) records the product or variant, brand, shop, product-page URL, currency and observation date per offer. Each amount comes from the listed shop in the selected market and is stored in minor currency units. Gameplay uses the saved price even if the listing later changes.
- The optional grocery refresh uses named-store observations backed by receipts or shelf price tags in [Open Prices](https://openfoodfacts.github.io/open-prices/guides/data/). That database is available under the [Open Database License](https://openfoodfacts.github.io/open-prices/guides/data/#license). Trivioza caches these observations separately from the bundled shop listings.

## TV references

`tv-references.json` contains informational programme-title references. Each entry links to a supporting source. When a local reference could not be verified, the control page uses the localized Trivioza format label. The Polish archive entry for *Cena jest właściwa* documents the Polish-language title used for RTL’s broadcast listing. The catalog includes TV references for historical as well as current productions. Their respective owners retain the programme titles, logos, music, and broadcast artwork.

## Rebuild

Emoji Decode includes offline country flags from [flag-icons 7.6.0](https://github.com/lipis/flag-icons). The sprite carries the MIT license. After changing flag clues, regenerate it with `python scripts/seed_flags.py`.

Run `python scripts/seed.py` from the repository root to regenerate a deterministic archive from the checked-in content. `python scripts/seed_sources.py` explicitly refreshes the optional Wikidata and Open Trivia DB authoring snapshot. Review upstream changes before including a refreshed snapshot in a release.
