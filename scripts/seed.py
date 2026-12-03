"""Build the offline seed deterministically from checked-in authoring inputs."""

from collections import Counter
import gzip
import json
from pathlib import Path
import random

from seed_content import LANGUAGES, LOCALES, REBUSES, REGIONS, SURVEYS, TEXT
from seed_prices import products
from seed_rounds import CULTURE, FILL_CLUES, NATIONAL, NATIONAL_BOARDS, NATIONAL_REBUSES, NATURE, SPORT


DATA = Path(__file__).resolve().parents[1] / 'data'
COMMON = frozenset('AU BR CA CN DE ES FR GB GR IE IN IT JP MX NL NO NZ PL PT SE TR US'.split())
DIFFICULTIES = ('easy', 'medium', 'hard')
TOP_SCORES = (29, 22, 16, 12, 9, 7, 5)
EXCLUDED_TRIVIA = (
    'deionized water is water', 'receive a fatal dose', 'element has the highest melting point',
)


def local(value, language):
    if '|' not in value:
        return value
    return value.split('|')[LANGUAGES.index(language)]


def answer(value, points=None):
    primary, *variants = value.split('/')
    entry = {'text': primary}
    if variants:
        entry['aliases'] = variants
    if points is not None:
        entry['points'] = points
    return entry


def with_local_alias(names, language):
    name = names.get(language, names['en'])
    return '/'.join(dict.fromkeys((name, names['en'])))


def record(language, format_id, key, category, difficulty, prompt, answers,
           *, nation=False, options=None, **metadata):
    question = {
        'id': f'{language}-{format_id}-{key}', 'language': language, 'format': format_id,
        'category': TEXT[language].get(category, category), 'difficulty': difficulty,
        'national': nation, 'prompt': prompt, 'answers': answers, **metadata,
    }
    if options is not None:
        question['options'] = options
    return question


def geography(language, countries):
    terms = TEXT[language]
    for index, item in enumerate(countries):
        name = item['names'].get(language, item['names']['en'])
        city = item['capitals'].get(language, item['capitals']['en'])
        difficulty = 'easy' if item['code'] in COMMON else ('medium' if index % 3 else 'hard')
        ask_capital = index % 3 != 0
        correct = answer(with_local_alias(item['capitals' if ask_capital else 'names'], language))
        options = list(dict.fromkeys(row['capitals' if ask_capital else 'names'].get(
            language, row['capitals' if ask_capital else 'names']['en']) for row in countries
            if row['region'] == item['region'] and row['code'] != item['code']))
        options = [option for option in options if option.casefold() != correct['text'].casefold()]
        rng = random.Random(f'{language}-{item["code"]}')
        choices = [correct['text'], *rng.sample(options, 3)]
        rng.shuffle(choices)
        clue = terms['capital' if ask_capital else 'country'].format(country=name, city=city)
        key = item['code'].lower()
        yield record(language, 'millionaire', key, 'geography', difficulty, clue,
                     [correct], options=choices, source='Wikidata')
        if index % 3 != 1:
            clue = terms['country_clue' if ask_capital else 'capital_clue'].format(country=name, city=city)
            other = answer(with_local_alias(item['names' if ask_capital else 'capitals'], language))
            yield record(language, 'jeopardy', key, 'geography', difficulty, clue, [other], source='Wikidata')
        if index % 4 == 0:
            flag = ''.join(chr(0x1F1E6 + ord(letter) - ord('A')) for letter in item['code'])
            yield record(language, 'emogenius', f'flag-{key}', 'geography', difficulty, terms['flag'],
                         [answer(with_local_alias(item['names'], language))], emoji=f'🌍 {flag}', source='Wikidata')


def science(language, elements):
    terms = TEXT[language]
    for item in elements:
        number = item['number']
        symbol = item['symbol']
        name = item['names'].get(language, item['names']['en'])
        difficulty = 'easy' if number < 20 else ('medium' if number < 65 else 'hard')
        if number % 3:
            yield record(language, 'jeopardy', f'element-{number}', 'science', difficulty,
                         terms['element'].format(symbol=symbol), [answer(with_local_alias(item['names'], language))],
                         source='Wikidata')
        else:
            neighbors = elements[max(number - 7, 0): min(number + 4, len(elements))]
            pool = [element['symbol'] for element in neighbors if element['symbol'] != symbol]
            rng = random.Random(f'{language}-{number}')
            choices = [symbol, *rng.sample(pool, 3)]
            rng.shuffle(choices)
            yield record(language, 'millionaire', f'element-{number}', 'science', difficulty,
                         terms['symbol'].format(element=name), [answer(symbol)], options=choices, source='Wikidata')


def numbers(language):
    terms = TEXT[language]
    amounts = (2, 3, 4, 5, 7, 9, 11, 12, 16, 20, 25, 32, 48, 64)
    for kind, factor in (('minutes', 60), ('grams', 1000), ('seconds', 60), ('distance', 1000), ('fraction', 1)):
        for index, amount in enumerate(amounts):
            shown, correct = (amount * 4, amount) if kind == 'fraction' else (amount, amount * factor)
            prompt = terms[kind].format(number=shown)
            yield record(language, 'jeopardy', f'{kind}-{amount}', 'math',
                         DIFFICULTIES[index // 5], prompt, [answer(str(correct))])
    for index, (share, players) in enumerate(((2, 3), (6, 5), (7, 4), (8, 11), (12, 8), (27, 9), (36, 7))):
        prompt = terms['split'].format(total=share * players, groups=players)
        yield record(language, 'jeopardy', f'share-{index}', 'math',
                     DIFFICULTIES[index % 3], prompt, [answer(str(share))])


def boards(language, countries, elements):
    translations = {
        'en': 'Name an element with atomic number between {low} and {high}, inclusive.',
        'pl': 'Podaj pierwiastek o liczbie atomowej od {low} do {high} włącznie.',
        'de': 'Nenne ein Element mit einer Ordnungszahl von {low} bis einschließlich {high}.',
        'fr': 'Citez un élément dont le numéro atomique est compris entre {low} et {high} inclus.',
        'it': 'Indica un elemento con numero atomico compreso tra {low} e {high}, estremi inclusi.',
        'sv': 'Nämn ett grundämne med atomnummer från {low} till och med {high}.',
        'es': 'Nombra un elemento con número atómico entre {low} y {high}, ambos incluidos.',
    }
    for index, (region, name) in enumerate(REGIONS.items()):
        regional = [item for item in countries if item['region'] == region]
        ranked = sorted(regional, key=lambda item: (item['code'] not in COMMON, item['code']))
        scores = [round(100 * (1 - offset / (len(ranked) - 1)) ** 2) for offset in range(len(ranked))]
        answers = [answer(with_local_alias(item['names'], language), score)
                   for item, score in zip(ranked, scores)]
        prompt = TEXT[language]['find'].format(region=local(name, language))
        yield record(language, 'pointless', region, 'geography', DIFFICULTIES[index % 3], prompt, answers, source='Wikidata')
    for index, low in enumerate(range(1, 112, 10)):
        high = min(low + 9, 118)
        relevant = [item for item in elements if low <= item['number'] <= high]
        answers = [answer(with_local_alias(item['names'], language) + '/' + item['symbol'],
                          round(100 * (1 - offset / (len(relevant) - 1)) ** 2))
                   for offset, item in enumerate(relevant)]
        yield record(language, 'pointless', f'atoms-{low}', 'science', DIFFICULTIES[index % 3],
                     translations[language].format(low=low, high=high), answers, source='Wikidata')
    for index, ((description, *answers), fill) in enumerate(zip(SURVEYS, FILL_CLUES, strict=True)):
        entries = answers[LANGUAGES.index(language)].split(';')
        for kind in ('america', 'feud'):
            yield record(language, kind, index, 'survey', DIFFICULTIES[index % 3],
                         local(fill if kind == 'america' else description, language),
                         [answer(item, points) for item, points in zip(entries, TOP_SCORES)])
    rarity = (100, 80, 60, 40, 25, 12, 0)
    for index, (description, fill, entries) in enumerate(NATIONAL_BOARDS.get(language, ())):
        for kind, weights in (('america', TOP_SCORES), ('feud', TOP_SCORES), ('pointless', rarity)):
            yield record(language, kind, f'national-{index}', 'local', DIFFICULTIES[index],
                         fill if kind == 'america' else description,
                         [answer(item, points) for item, points in zip(entries.split(';'), weights, strict=True)],
                         nation=True)


def culture(language):
    for category, dataset in (('culture', CULTURE), ('animals', NATURE), ('sport', SPORT)):
        for index, (description, choice) in enumerate(dataset):
            yield record(language, 'jeopardy', f'{category}-{index}', category, DIFFICULTIES[index % 3],
                         local(description, language), [answer(local(choice, language))])
    for index, (category, emojis, choices) in enumerate(REBUSES):
        yield record(language, 'emogenius', f'word-{index}', category, DIFFICULTIES[index % 3],
                     TEXT[language]['rebuses'], [answer(local(choices, language))], emoji=emojis)
    for index, (emojis, choices) in enumerate(NATIONAL_REBUSES.get(language, ())):
        yield record(language, 'emogenius', f'national-{index}', 'phrases', DIFFICULTIES[index],
                     TEXT[language]['rebuses'], [answer(choices)], emoji=emojis, nation=True)
    for index, row in enumerate(NATIONAL[language]):
        prompt, expected, *incorrect = row.split('|')
        correct = answer(expected)
        choices = [correct['text'], *incorrect]
        random.Random(f'{language}-{index}').shuffle(choices)
        yield record(language, 'millionaire' if incorrect else 'jeopardy', f'national-{index}', 'local',
                     DIFFICULTIES[index % 3], prompt, [correct], nation=language != 'en',
                     options=choices if incorrect else None)


def normalize_trivia(rows):
    for index, question in enumerate(rows):
        if any(fragment in question['prompt'].casefold() for fragment in EXCLUDED_TRIVIA):
            continue
        options = question['options'].copy()
        random.Random(index).shuffle(options)
        yield record('en', 'millionaire', f'otdb-{index}', question['category'], question['difficulty'],
                     question['prompt'], [{'text': question['answer']}], options=options,
                     source=question['source'], license='CC BY-SA 4.0')


def validate(questions, catalog):
    ids = [question['id'] for question in questions]
    if len(set(ids)) != len(ids):
        raise ValueError('The seed contains duplicate question identifiers')
    if len({item['id'] for item in catalog}) != len(catalog) or len(catalog) < 500:
        raise ValueError('Catalog does not cover at least 500 unique products')
    if len({item['currency'] for item in catalog}) < 7 or min(item['price'] for item in catalog) <= 0:
        raise ValueError('Catalog lacks currency coverage')
    games = {'millionaire', 'pointless', 'jeopardy', 'america', 'feud', 'emogenius', 'price'}
    for language in LANGUAGES:
        rows = [question for question in questions if question['language'] == language]
        if len([row for row in rows if row['format'] != 'price']) < 500 or {row['format'] for row in rows} != games:
            raise ValueError(f'Question coverage is incomplete for {language}')
        if {row['difficulty'] for row in rows} != set(DIFFICULTIES):
            raise ValueError(f'The seed lacks difficulty coverage in {language}')
        for format_id in games - {'price'}:
            local_difficulties = {row['difficulty'] for row in rows if row['format'] == format_id and row['national']}
            if language != 'en' and local_difficulties != set(DIFFICULTIES):
                raise ValueError(f'The local pool is incomplete for {language} / {format_id}')
        jeopardy = Counter(row['category'] for row in rows if row['format'] == 'jeopardy' and not row['national'])
        if len([total for total in jeopardy.values() if total >= 5]) < 5:
            raise ValueError(f'Jeopardy lacks general topics in {language}')
        for row in rows:
            accepted = [item['text'].casefold() for item in row['answers']]
            if not all(accepted) or len(set(accepted)) != len(accepted):
                raise ValueError(f"Malformed answers in {row['id']}")
            if row['format'] == 'millionaire':
                options = [option.casefold() for option in row['options']]
                if len(set(options)) != 4 or accepted[0] not in options:
                    raise ValueError(f"Bad multiple-choice round {row['id']}")
            if row['format'] in {'feud', 'america'} and len(accepted) != 7:
                raise ValueError(f"Survey board requires seven answers in {row['id']}")
            if row['format'] == 'america' and '___' not in row['prompt']:
                raise ValueError(f"The missing-words clue needs a blank in {row['id']}")
            if row['format'] == 'emogenius' and not 2 <= len(row['emoji'].split()) <= 6:
                raise ValueError(f"An emoji clue needs two to six symbols in {row['id']}")


def main():
    facts = json.loads((DATA / 'facts.json').read_text(encoding='utf-8'))
    countries, elements = facts['countries'], facts['elements']
    catalog = list(products())
    questions = [
        question for language in LANGUAGES for series in (
            geography(language, countries), science(language, elements), numbers(language),
            boards(language, countries, elements), culture(language),
        ) for question in series
    ]
    questions.extend(normalize_trivia(facts['open_trivia_db']))
    for item in catalog:
        language = item['language']
        if item['region'] != LOCALES[language][0]:
            continue
        questions.append(record(language, 'price', item['id'], item['category'], 'medium',
                                f"{TEXT[language]['price']} {item['name']}", [answer(str(item['price']))],
                                product_id=item['id'], emoji=item['emoji']))
    validate(questions, catalog)
    compressed = gzip.compress(json.dumps({'questions': questions, 'products': catalog},
                                          ensure_ascii=False, separators=(',', ':')).encode('utf-8'),
                               compresslevel=9, mtime=0)
    (DATA / 'seed.json.gz').write_bytes(compressed)
    print(f'{len(questions)} questions, {len(catalog)} products, {len(compressed)} compressed bytes')
    print(Counter(question['language'] for question in questions))
    print(Counter(item['currency'] for item in catalog))


if __name__ == '__main__':
    main()
