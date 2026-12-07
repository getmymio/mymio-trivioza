"""Build the archive consumed by the Mymio Extensions manager."""

from collections import Counter
import gzip
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from seed_prices import products, validate_products


ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "mymio-extension.json"
PRIVATE = ("backend/trivioza_runtime.py", "backend/market.py", "data/seed.json.gz",
           "data/tv-references.json", "data/README.md")
LANGUAGES = {"en", "pl", "de", "fr", "it", "sv", "es"}


def main():
    site = ROOT / "site"
    for entry in ("site/index.html", "site/overlay/index.html", "site/flags.svg", *PRIVATE):
        if not (ROOT / entry).is_file():
            raise SystemExit(f"The release is missing {entry}")
    with gzip.open(ROOT / "data/seed.json.gz", "rt", encoding="utf-8") as source:
        data = json.load(source)
    counts = Counter(row["language"] for row in data["questions"])
    if set(counts) != LANGUAGES or min(counts.values()) < 500:
        raise SystemExit("The offline bank needs at least 500 questions in each of the seven languages.")
    validate_products(data["products"])
    if data["products"] != products():
        raise SystemExit("Rebuild data/seed.json.gz from the current retail snapshot with scripts/seed.py.")
    target = ROOT / "dist" / "trivioza.zip"
    target.parent.mkdir(exist_ok=True)
    with ZipFile(target, "w", compression=ZIP_DEFLATED, compresslevel=6) as archive:
        archive.write(MANIFEST, MANIFEST.name)
        for name in PRIVATE:
            path = ROOT / name
            if path.is_symlink():
                raise SystemExit(f"Release files must be regular files: {name}")
            archive.write(path, name)
        for path in sorted(site.rglob("*")):
            if path.is_symlink():
                raise SystemExit(f"Release files must be regular files: {path}")
            if path.is_file():
                archive.write(path, path.relative_to(ROOT).as_posix())
    print(f"Mymio package built at {target.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
