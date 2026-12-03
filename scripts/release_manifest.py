"""Publish checksums through the release's CDN as an alternative to REST metadata."""

import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / 'dist'


def main():
    version = json.loads((ROOT / 'mymio-extension.json').read_text(encoding='utf-8'))['version']
    tag = f'v{version}'
    assets = []
    for name in ('trivioza.zip', 'mymio-trivioza-host.zip'):
        path = DIST / name
        with path.open('rb') as file:
            digest = hashlib.file_digest(file, 'sha256').hexdigest()
        assets.append({
            'name': name,
            'browser_download_url': f'https://github.com/getmymio/mymio-trivioza/releases/download/{tag}/{name}',
            'size': path.stat().st_size,
            'digest': f'sha256:{digest}',
        })
    metadata = {'tag_name': tag, 'draft': False, 'prerelease': False, 'assets': assets}
    (DIST / 'trivioza-release.json').write_text(json.dumps(metadata, indent=2) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
