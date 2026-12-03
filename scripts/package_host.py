"""Build the companion Mymio source install from the pinned public host."""

from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[1]
BASE = '3687ee26cde5833ed62211516ec608dd95be280a'


def main():
    if len(sys.argv) != 2:
        raise SystemExit('Usage: python scripts/package_host.py <clean Mymio checkout>')
    sdk = Path(sys.argv[1]).resolve(strict=True)

    def git(*args, capture=False):
        return subprocess.run(['git', '-C', str(sdk), *args], check=True, capture_output=capture, text=True).stdout

    if git('rev-parse', 'HEAD', capture=True).strip() != BASE:
        raise SystemExit(f'The host checkout must be pinned to {BASE}.')
    if git('status', '--porcelain', capture=True).strip():
        raise SystemExit('Use a clean host checkout. The builder applies the reviewed host patch to its index.')
    patch = ROOT / 'host' / 'mymio-trivioza-host.patch'
    git('apply', '--index', '--check', str(patch))
    git('apply', '--index', str(patch))
    tree = git('write-tree', capture=True).strip()
    destination = ROOT / 'dist' / 'mymio-trivioza-host.zip'
    destination.parent.mkdir(exist_ok=True)
    git('archive', '--format=zip', '--prefix=mymio-trivioza-host/', '-o', str(destination), tree)
    print(f'Companion Mymio install archived at {destination.relative_to(ROOT)}')


if __name__ == '__main__':
    main()
