"""Refresh optional authoring inputs. The installed extension never runs this."""

import html
import json
from pathlib import Path
import re
import time
from collections import defaultdict
from urllib.parse import urlencode
from urllib.request import Request, urlopen


DATA = Path(__file__).resolve().parents[1] / 'data'
LANGUAGES = ('en', 'pl', 'de', 'fr', 'it', 'sv', 'es')
CONTACT = 'TriviozaSeeder/1.0 (https://github.com/getmymio/mymio-trivioza)'
WD = 'https://www.wikidata.org'
CONTINENTS = {
    'Q15': 'africa', 'Q48': 'asia', 'Q46': 'europe', 'Q49': 'north-america',
    'Q18': 'south-america', 'Q55643': 'oceania', 'Q538': 'oceania',
}


def fetch(url, **query):
    request = Request(f'{url}?{urlencode(query)}', headers={'User-Agent': CONTACT, 'Accept': 'application/json'})
    with urlopen(request, timeout=45) as response:
        return json.load(response)


def sparql(query):
    rows = fetch('https://query.wikidata.org/sparql', query=query, format='json')['results']['bindings']
    return [{key: cell['value'].rsplit('/', 1)[-1] if cell['type'] == 'uri' else cell['value']
             for key, cell in row.items()} for row in rows]


def labels(ids):
    result = {}
    ids = sorted(set(ids))
    for index in range(0, len(ids), 50):
        batch = fetch(f'{WD}/w/api.php', action='wbgetentities', format='json', formatversion=2,
                      ids='|'.join(ids[index:index + 50]), props='labels', languages='|'.join(LANGUAGES))
        for identifier, entity in batch['entities'].items():
            result[identifier] = {lang: value['value'] for lang, value in entity.get('labels', {}).items()}
    return result


def country_facts():
    rows = sparql("""
        SELECT DISTINCT ?country ?capital ?code ?continent WHERE {
          ?country wdt:P463 wd:Q1065; wdt:P297 ?code; wdt:P36 ?capital; wdt:P30 ?continent.
        }
    """)
    grouped = defaultdict(list)
    for row in rows:
        if row['code'] not in {'ID', 'YE', 'PS', 'IL'} and row['continent'] in CONTINENTS:
            grouped[row['code']].append(row)
    countries = [items[0] for items in grouped.values()
                 if len({item['capital'] for item in items}) == len({item['continent'] for item in items}) == 1]
    names = labels(identifier for row in countries for identifier in (row['country'], row['capital']))
    return [
        {'code': row['code'], 'qid': row['country'], 'capital_qid': row['capital'],
         'region': CONTINENTS[row['continent']], 'names': names[row['country']], 'capitals': names[row['capital']]}
        for row in sorted(countries, key=lambda item: item['code'])
        if 'en' in names[row['country']] and 'en' in names[row['capital']]
    ]


def element_facts():
    rows = sparql("""
        SELECT DISTINCT ?element ?number ?symbol WHERE {
          ?element wdt:P31 wd:Q11344; wdt:P1086 ?number; wdt:P246 ?symbol.
          FILTER(1 <= ?number && ?number <= 118)
        }
    """)
    rows = [row for row in rows if re.fullmatch(r'[A-Z][a-z]?', row['symbol'])]
    names = labels(row['element'] for row in rows)
    return [
        {'number': int(row['number']), 'symbol': row['symbol'], 'qid': row['element'], 'names': names[row['element']]}
        for row in sorted(rows, key=lambda item: int(item['number']))
        if 'en' in names[row['element']]
    ]


def trivia():
    questions = {}
    for index, category in enumerate((9, 17, 21, 23)):
        if index:
            time.sleep(5.2)
        data = fetch('https://opentdb.com/api.php', amount=25, category=category, type='multiple')
        if data['response_code'] != 0:
            raise ValueError(f'Open Trivia DB rejected category {category}')
        for item in data['results']:
            prompt = html.unescape(item['question']).strip()
            answer = html.unescape(item['correct_answer']).strip()
            options = [answer, *(html.unescape(option).strip() for option in item['incorrect_answers'])]
            if len({option.casefold() for option in options}) == 4 and not re.search(r'[<>]', prompt + ''.join(options)):
                questions[prompt] = {
                    'category': html.unescape(item['category']), 'difficulty': item['difficulty'], 'prompt': prompt,
                    'answer': answer, 'options': options, 'source': 'Open Trivia DB',
                }
    return sorted(questions.values(), key=lambda item: item['prompt'])


def main():
    inputs = {'countries': country_facts(), 'elements': element_facts(), 'open_trivia_db': trivia()}
    if len(inputs['countries']) < 120 or len(inputs['elements']) != 118 or not inputs['open_trivia_db']:
        raise ValueError('A source returned incomplete coverage')
    (DATA / 'facts.json').write_text(json.dumps(inputs, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print({name: len(rows) for name, rows in inputs.items()})


if __name__ == '__main__':
    main()
