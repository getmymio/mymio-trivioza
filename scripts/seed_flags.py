"""Build the offline flag symbols used by Emoji Decode from pinned MIT assets."""

import base64
import gzip
import hashlib
import io
import json
from pathlib import Path
import re
import tarfile
from urllib.request import urlopen
from xml.etree import ElementTree as ET


ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = 'https://registry.npmjs.org/flag-icons/-/flag-icons-7.6.0.tgz'
INTEGRITY = 'hir/PsXwr0EESyizKrXJzmkzpLIMf+1vlNKLqAfvdh+bsU94a7LYWTiubkHKqptGoCPzOUGcm6c4PfC9/BaGSQ=='
SVG = 'http://www.w3.org/2000/svg'
FLAGS = re.compile('[\U0001F1E6-\U0001F1FF]{2}')
BASE = 0x1F1E6 - ord('a')


def flag_symbol(code, image):
    source = ET.fromstring(image)
    names = {node.get('id'): f'{code}-{node.get("id")}' for node in source.iter() if node.get('id')}
    references = re.compile(r'#(' + '|'.join(re.escape(name) for name in names) + r')(?![\w-])') if names else None
    for node in source.iter():
        if node.tag.rsplit('}', 1)[-1] in {'script', 'foreignObject', 'image', 'style'}:
            raise ValueError(f'Unexpected SVG element in flag {code}: {node.tag}')
        for attr, value in node.attrib.items():
            if attr == 'id':
                node.set(attr, names[value])
            elif references:
                node.set(attr, references.sub(lambda match: '#' + names[match[1]], value))
    symbol = ET.Element(f'{{{SVG}}}symbol', {'id': f'flag-{code}', 'viewBox': source.attrib['viewBox']})
    symbol.extend(source)
    return symbol


def main():
    with gzip.open(ROOT / 'data' / 'seed.json.gz', 'rt', encoding='utf-8') as file:
        questions = json.load(file)['questions']
    codes = set()
    for question in questions:
        clues = question.get('emoji') or ''
        text = ' '.join(clues) if isinstance(clues, list) else clues
        codes.update(''.join(chr(ord(character) - BASE) for character in pair) for pair in FLAGS.findall(text))
    with urlopen(ARCHIVE, timeout=20) as response:
        data = response.read(8 * 1024 * 1024)
    if base64.b64encode(hashlib.sha512(data).digest()).decode() != INTEGRITY:
        raise SystemExit('The flag archive did not match its pinned checksum.')
    ET.register_namespace('', SVG)
    ET.register_namespace('xlink', 'http://www.w3.org/1999/xlink')
    sheet = ET.Element(f'{{{SVG}}}svg')
    with tarfile.open(fileobj=io.BytesIO(data), mode='r:gz') as archive:
        license_text = archive.extractfile('package/LICENSE').read().decode('utf-8').strip()
        sheet.append(ET.Comment(f'\nflag-icons 7.6.0 · https://github.com/lipis/flag-icons\n{license_text}\n'))
        for code in sorted(codes):
            image = archive.extractfile(f'package/flags/4x3/{code}.svg').read()
            sheet.append(flag_symbol(code, image))
    ET.ElementTree(sheet).write(ROOT / 'site' / 'flags.svg', encoding='utf-8', xml_declaration=True)
    print(f'Bundled {len(codes)} offline flag symbols.')


if __name__ == '__main__':
    main()
