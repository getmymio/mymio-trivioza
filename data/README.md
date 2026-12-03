# Trivioza offline data

The release includes `seed.json.gz`, which contains 5,522 localized rounds and 825 product records. The seven language pools have 777 or more rounds each. The eleven markets cover GBP, USD, CAD, PLN, EUR, CHF, SEK and MXN. Trivioza seeds its own SQLite database from this compressed file without connecting to a content service.

## Origins and permissions

- The structured country, capital, and chemical-element facts and entity labels in `facts.json` come from [Wikidata](https://www.wikidata.org/wiki/Wikidata:Data_access). They are available under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). The snapshot keeps the item identifiers for attribution and review. The seeder excludes multiple or unresolved capital entries and compares language labels directly.
- The separately identified English questions marked `Open Trivia DB` are from the [Open Trivia DB API](https://opentdb.com/api_config.php). The original contributor pool and the HTML-decoded, reordered version distributed here are available under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). This attribution applies to the Open Trivia DB records in both `facts.json` and `seed.json.gz`.
- Trivioza contributors authored the other localized prompts, rebuses, numerical questions, survey-style boards, national packs, and product scenarios. The scored answers in the survey boards are editorial game weights. The rarity values for countries and elements are deterministic gameplay ranks.
- The national toggle adds local question and clue packs, regional answer boards, and local emoji idioms. Price Check uses the selected market and currency.
- The bundled amounts in the Price Guess catalog are reference scenarios. The products and currency multipliers support offline gameplay. Prices imported through the optional market refresh have their own source label.

## TV references

`tv-references.json` contains informational programme-title references. Each entry links to a supporting source. When a local reference could not be verified, the control page uses the localized Trivioza format label. The Polish archive entry for *Cena jest właściwa* documents the Polish-language title used for RTL’s broadcast listing. The catalog includes TV references for historical as well as current productions. Their respective owners retain the programme titles, logos, music, and broadcast artwork.

## Rebuild

Emoji Decode includes offline country flags from [flag-icons 7.6.0](https://github.com/lipis/flag-icons). The sprite carries the MIT license. After changing flag clues, regenerate it with `python scripts/seed_flags.py`.

Run `python scripts/seed.py` from the repository root to regenerate a deterministic archive from the checked-in content. `python scripts/seed_sources.py` explicitly refreshes the optional Wikidata and Open Trivia DB authoring snapshot. Review upstream changes before including a refreshed snapshot in a release.
