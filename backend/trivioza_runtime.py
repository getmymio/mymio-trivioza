"""Offline game state and storage for the Trivioza extension."""

from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass
from datetime import date
import gzip
import hashlib
import json
from pathlib import Path
import random
import re
import sqlite3
from threading import RLock
import time
import unicodedata
from urllib.parse import urlsplit
from uuid import uuid4


LANGUAGES = {
    'en': {'label': 'English', 'locale': 'en-GB', 'currency': 'GBP'},
    'pl': {'label': 'Polski', 'locale': 'pl-PL', 'currency': 'PLN'},
    'de': {'label': 'Deutsch', 'locale': 'de-DE', 'currency': 'EUR'},
    'fr': {'label': 'Français', 'locale': 'fr-FR', 'currency': 'EUR'},
    'it': {'label': 'Italiano', 'locale': 'it-IT', 'currency': 'EUR'},
    'sv': {'label': 'Svenska', 'locale': 'sv-SE', 'currency': 'SEK'},
    'es': {'label': 'Español', 'locale': 'es-ES', 'currency': 'EUR'},
}

FORMAT_NAMES = {
    'millionaire': ['Prize Ladder', 'Drabina nagród', 'Preisleiter', 'Paliers de prix', 'Scala dei premi', 'Prisstegen', 'Escalera de premios'],
    'pointless': ['Low Score', 'Rzadka odpowiedź', 'Seltene Antwort', 'Réponse rare', 'Risposta rara', 'Sällsynt svar', 'Respuesta rara'],
    'price': ['Price Check', 'Traf w cenę', 'Preistreffer', 'Dans le prix', 'Centra il prezzo', 'Pristräffen', 'Clava el precio'],
    'jeopardy': ['Clue Board', 'Plansza kategorii', 'Kategorienraster', 'Grille des catégories', 'Griglia delle categorie', 'Kategorirutan', 'Cuadrícula de categorías'],
    'america': ['Missing Words', 'Uzupełnij siedem', 'Fülle sieben', 'Complète les sept', 'Completa le sette', 'Fyll sju', 'Completa las siete'],
    'feud': ['Survey Board', 'Tablica ankiety', 'Umfragetafel', 'Tableau des sondages', 'Tabellone dei sondaggi', 'Enkättavlan', 'Panel de encuestas'],
    'emogenius': ['Emoji Decode', 'Odszyfruj emoji', 'Emoji-Rätsel', 'Décode les emojis', 'Decifra le emoji', 'Knäck emojikoden', 'Descifra los emojis'],
}
FORMATS = {
    identifier: {'label': names[0], 'titles': dict(zip(LANGUAGES, names, strict=True))}
    for identifier, names in FORMAT_NAMES.items()
}
THEMES = {
    'CLASSIC_TV_STUDIO': 'Classic TV Studio',
    'NEON_ARCADE': 'Neon Arcade',
    'MODERN_MINIMAL': 'Modern Minimal',
    'RETRO_90S_QUIZ': 'Retro 90s Quiz',
    'ANIME_VARIETY_SHOW': 'Anime Variety Show',
}
CATEGORIES = {
    'groceries': 'Groceries',
    'vehicles': 'Cars & Vehicles',
    'electronics': 'Electronics',
    'collectibles': 'Trading Cards & Collectibles',
    'home': 'Home & Other',
}
PRICE_MARKETS = {
    **{language: {info['locale'].split('-')[1]: info['currency']} for language, info in LANGUAGES.items()},
    'en': {'GB': 'GBP', 'US': 'USD', 'CA': 'CAD'},
    'de': {'DE': 'EUR', 'CH': 'CHF'},
    'es': {'ES': 'EUR', 'MX': 'MXN'},
}
PRICE_FIELDS = ('id', 'language', 'region', 'category', 'name', 'description', 'currency',
                'price', 'emoji', 'image', 'source', 'brand', 'shop', 'shop_url', 'observed_on')
PRICE_DISPLAY_FIELDS = ('name', 'description', 'currency', 'category', 'emoji', 'image', 'region',
                        'source', 'brand', 'shop', 'observed_on')
PRICE_OFFER_FILTER = """length(trim(brand)) > 0 AND length(trim(shop)) > 0
                        AND (source='reference' OR source LIKE 'reference:%' OR source='market:open-prices')"""
_PRICE_INSERT = f"INSERT INTO products ({','.join(PRICE_FIELDS)}) VALUES ({','.join('?' for _ in PRICE_FIELDS)})"
_PRICE_UPSERT = _PRICE_INSERT + (
    ' ON CONFLICT (id) DO UPDATE SET '
    + ','.join(f'{key}=excluded.{key}' for key in PRICE_FIELDS if key != 'id')
    + " WHERE COALESCE(excluded.observed_on, '') >= COALESCE(products.observed_on, '')"
    + ' AND (' + ' OR '.join(f'excluded.{key} IS NOT products.{key}' for key in PRICE_FIELDS if key != 'id') + ')'
)
_UNNAMED_PRICE_LABELS = {'n/a', 'none', 'unknown', 'unbranded', 'generic', 'no brand', 'no name',
                         'shop', 'supermarket', 'convenience store', 'grocery store'}
_PRICE_DATA_PROVIDERS = {'open food facts', 'open prices', 'scryfall', 'cardmarket', 'pokémon tcg api', 'dummyjson'}
TIMERS = (10, 15, 20, 30, 45, 60)
DIFFICULTIES = ('easy', 'medium', 'hard')
PRIZES = (120, 250, 450, 700, 1100, 1750, 2800, 4600, 7300, 11600, 18500, 29500, 47000, 75000, 120000)
SAFE_STEPS = (5, 10)
PRICE_PROMPTS = {
    'en': 'How much does this item cost?',
    'pl': 'Ile kosztuje ten produkt?',
    'de': 'Was kostet dieser Artikel?',
    'fr': 'Combien coûte cet article ?',
    'it': 'Quanto costa questo articolo?',
    'sv': 'Vad kostar den här varan?',
    'es': '¿Cuánto cuesta este producto?',
}
DEFAULT_CONFIG = {
    'format': 'millionaire',
    'language': 'en',
    'region': None,
    'theme': 'CLASSIC_TV_STUDIO',
    'difficulty': 'progressive',
    'seconds': 20,
    'show_timer': True,
    'mode': 'guided',
    'national': True,
    'categories': list(CATEGORIES),
    'pacing': {'intro': 3, 'reveal': 4, 'scoreboard': 5},
}

ARTICLES = {
    'en': {'a', 'an', 'the'},
    'pl': set(),
    'de': {'der', 'die', 'das', 'ein', 'eine'},
    'fr': {'le', 'la', 'les', 'un', 'une', 'des', 'l'},
    'it': {'il', 'lo', 'la', 'i', 'gli', 'le', 'un', 'uno', 'una', 'l'},
    'sv': {'en', 'ett', 'den', 'det', 'de'},
    'es': {'el', 'la', 'los', 'las', 'un', 'una', 'unos', 'unas'},
}
SPECIAL_LETTERS = str.maketrans({'ł': 'l', 'ø': 'o', 'æ': 'ae', 'œ': 'oe', 'đ': 'd'})
PRICE_MARKERS = {
    '$': {'USD', 'CAD', 'MXN'}, '£': {'GBP'}, '€': {'EUR'}, 'kr': {'SEK'}, 'zł': {'PLN'}, 'zl': {'PLN'},
    'us$': {'USD'}, 'ca$': {'CAD'}, 'c$': {'CAD'}, 'mx$': {'MXN'},
    **{code.lower(): {code} for code in ('PLN', 'SEK', 'EUR', 'GBP', 'USD', 'CAD', 'CHF', 'MXN')},
}
PRICE_MARKERS_PATTERN = '|'.join(re.escape(marker) for marker in PRICE_MARKERS)
PRICE_MARKER = re.compile(PRICE_MARKERS_PATTERN, re.IGNORECASE)
PRICE_INPUT = re.compile(rf"(?i)^(?P<before>(?:(?:{PRICE_MARKERS_PATTERN})\s*){{0,2}})"
                         rf"(?P<number>[0-9][0-9.,'\s]*?)"
                         rf"(?P<after>(?:\s*(?:{PRICE_MARKERS_PATTERN})){{0,2}})$")
PRICE_GROUPS = re.compile(r"^[0-9]{1,3}(?P<separator>[ .,'])[0-9]{3}(?:(?P=separator)[0-9]{3})*$")
OPTION_INPUT = re.compile(r'(?i)^(?:option\s+)?([abcd1-4])\s*[.)!]?$')
CHAT_PREFIX = re.compile(r'(?i)^!(?:answer|guess)\s+')
MAX_ANSWERS = 2000


SCHEMA = """
CREATE TABLE IF NOT EXISTS metadata (key TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS questions (
    id TEXT PRIMARY KEY, language TEXT NOT NULL, format TEXT NOT NULL, category TEXT NOT NULL,
    difficulty TEXT NOT NULL, national INTEGER NOT NULL, prompt TEXT NOT NULL,
    options TEXT, emoji TEXT, hint TEXT
);
CREATE TABLE IF NOT EXISTS answers (
    question_id TEXT NOT NULL REFERENCES questions(id) ON DELETE CASCADE,
    slot INTEGER NOT NULL, text TEXT NOT NULL, aliases TEXT NOT NULL, points INTEGER,
    PRIMARY KEY (question_id, slot)
);
CREATE INDEX IF NOT EXISTS question_pool ON questions(language, format, national, category, difficulty);
CREATE TABLE IF NOT EXISTS products (
    id TEXT PRIMARY KEY, language TEXT NOT NULL, region TEXT NOT NULL, category TEXT NOT NULL,
    name TEXT NOT NULL, description TEXT NOT NULL, currency TEXT NOT NULL,
    price INTEGER NOT NULL CHECK (price > 0), emoji TEXT NOT NULL, image TEXT, source TEXT NOT NULL,
    brand TEXT, shop TEXT, shop_url TEXT, observed_on TEXT
);
CREATE INDEX IF NOT EXISTS product_pool ON products(language, region, category);
CREATE TABLE IF NOT EXISTS matches (
    id INTEGER PRIMARY KEY, opened_ms INTEGER NOT NULL, closed_ms INTEGER, format TEXT NOT NULL, config TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS rounds (
    match_id INTEGER NOT NULL REFERENCES matches(id), number INTEGER NOT NULL, question_id TEXT NOT NULL,
    outcome TEXT NOT NULL, guesses INTEGER NOT NULL, finished_ms INTEGER NOT NULL, winners TEXT NOT NULL,
    PRIMARY KEY(match_id, number)
);
CREATE TABLE IF NOT EXISTS leaderboard (
    format TEXT NOT NULL, viewer TEXT NOT NULL, name TEXT NOT NULL,
    points INTEGER NOT NULL, wins INTEGER NOT NULL,
    PRIMARY KEY (format, viewer)
);
"""


def normalize_answer(value: str, language: str, *, drop_articles: bool = True) -> str:
    value = unicodedata.normalize('NFKD', value.casefold().translate(SPECIAL_LETTERS))
    value = ''.join(letter for letter in value if not unicodedata.combining(letter))
    tokens = re.findall(r'[^\W_]+', value)
    if drop_articles and len(tokens) > 1:
        without = [token for token in tokens if token not in ARTICLES.get(language, set())]
        tokens = without or tokens
    return ' '.join(tokens)


def _distance(left: str, right: str) -> int:
    """Levenshtein distance for normalized, bounded chat strings."""
    previous = list(range(len(right) + 1))
    for index, first in enumerate(left, start=1):
        current = [index]
        for cell, second in enumerate(right, start=1):
            current.append(min(current[-1] + 1, previous[cell] + 1, previous[cell - 1] + (first != second)))
        previous = current
    return previous[-1]


def _answer_choices(answers: list[dict], language: str) -> dict[str, int]:
    choices = {}
    for index, answer in enumerate(answers):
        for option in [answer['text'], *answer.get('aliases', [])]:
            normalized = normalize_answer(option, language)
            if normalized:
                choices.setdefault(normalized, index)
    return choices


def _lookup_answer(guess: str, choices: dict[str, int]) -> int | None:
    exact = choices.get(guess)
    if exact is not None:
        return exact
    closest: dict[int, int] = {}
    for expected, index in choices.items():
        size = len(expected)
        tolerance = 0 if size < 5 else 1 if size < 10 else 2
        if tolerance and abs(len(guess) - size) <= tolerance:
            distance = _distance(guess, expected)
            if distance <= tolerance:
                closest[index] = min(closest.get(index, distance), distance)
    if not closest:
        return None
    best = min(closest.values())
    matches = [index for index, distance in closest.items() if distance == best]
    return matches[0] if len(matches) == 1 else None


def parse_price(value: str, *, currency: str | None = None) -> int | None:
    """Return minor units from a single plausible, localized number."""
    token = PRICE_INPUT.fullmatch(value.strip())
    if not token:
        return None
    markers = [PRICE_MARKERS[marker.casefold()] for marker in PRICE_MARKER.findall(f"{token['before']} {token['after']}")]
    if markers:
        possibilities = set.intersection(*markers)
        if not possibilities or currency is not None and currency not in possibilities:
            return None
    number = ' '.join(token['number'].split())
    if len(number) > 18:
        return None
    decimal = re.search(r'[,.]([0-9]{1,2})$', number)
    whole = number[:decimal.start()] if decimal else number
    if decimal and number[decimal.start()] in whole:
        return None
    if not whole.isdigit() and not PRICE_GROUPS.fullmatch(whole):
        return None
    major = int(re.sub(r'[^0-9]', '', whole))
    fractional = int(decimal[1].ljust(2, '0')) if decimal else 0
    amount = major * 100 + fractional
    return amount if 0 <= amount <= 100_000_000_000 else None


def _mask(text: str) -> str:
    words = []
    for word in text.split():
        first = True
        output = []
        for character in word:
            if character.isalnum():
                output.append(character.upper() if first else '_')
                first = False
            elif character in '-–—':
                output.append('-')
        if output:
            words.append(' '.join(output))
    return ' / '.join(words)


def _label(value: str) -> str:
    return ''.join(character for character in value[:64] if unicodedata.category(character)[0] != 'C').strip()


def _retail_text(value, limit: int) -> str:
    return ' '.join(value.split())[:limit] if isinstance(value, str) else ''


def _retail_url(value) -> str | None:
    if not isinstance(value, str) or len(value) > 1600 or re.search(r'\s|[\x00-\x1f\x7f]', value):
        return None
    try:
        parsed = urlsplit(value)
        if parsed.scheme == 'https' and parsed.hostname and not parsed.username and not parsed.password:
            return value
    except ValueError:
        pass
    return None


def _observed_date(value) -> str | None:
    if isinstance(value, str):
        try:
            observed = date.fromisoformat(value)
            if observed.isoformat() == value:
                return value
        except ValueError:
            pass
    return None


def _price_offer(product: dict, *, market: bool = False) -> tuple | None:
    """Validate a named merchant's observed offer before it enters the play pool."""
    language = _retail_text(product.get('language'), 10)
    region = _retail_text(product.get('region'), 10)
    category = _retail_text(product.get('category'), 40)
    currency = _retail_text(product.get('currency'), 10)
    source = _retail_text(product.get('source'), 150)
    identifier = _retail_text(product.get('id'), 180)
    name = _retail_text(product.get('name'), 180)
    brand = _retail_text(product.get('brand'), 100)
    shop = _retail_text(product.get('shop'), 150)
    price = product.get('price')
    observed = _observed_date(product.get('observed_on'))
    if (
        PRICE_MARKETS.get(language, {}).get(region) != currency or category not in CATEGORIES
        or not identifier or not name or not brand or not shop
        or brand.casefold() in _UNNAMED_PRICE_LABELS
        or shop.casefold() in _UNNAMED_PRICE_LABELS | _PRICE_DATA_PROVIDERS
        or type(price) is not int or not 0 < price < 1_000_000_000
    ):
        return None
    if (market and (source != 'market:open-prices' or not observed or category != 'groceries')) or (
        not market and source != 'reference' and not source.startswith('reference:')
    ):
        return None
    return (
        identifier, language, region, category, name, _retail_text(product.get('description'), 240),
        currency, price, _retail_text(product.get('emoji'), 20) or '🛍️', _retail_url(product.get('image')), source,
        brand, shop, _retail_url(product.get('shop_url')), observed,
    )


def _migrate_price_offers(connection: sqlite3.Connection) -> None:
    with connection:
        connection.execute('BEGIN IMMEDIATE')
        columns = {row['name'] for row in connection.execute('PRAGMA table_info(products)')}
        for column in ('brand', 'shop', 'shop_url', 'observed_on'):
            if column not in columns:
                connection.execute(f'ALTER TABLE products ADD COLUMN {column} TEXT')
        connection.execute(f'DELETE FROM products WHERE NOT COALESCE(({PRICE_OFFER_FILTER}), 0)')


def _load_seed(connection: sqlite3.Connection, seed: Path) -> None:
    compressed = seed.read_bytes()
    checksum = hashlib.sha256(compressed).hexdigest()
    stored = connection.execute("SELECT value FROM metadata WHERE key='seed_sha256'").fetchone()
    if stored and stored[0] == checksum:
        return
    data = json.loads(gzip.decompress(compressed))
    question_rows = []
    answer_rows = []
    for question in data['questions']:
        question_rows.append((
            question['id'], question['language'], question['format'], question['category'],
            question['difficulty'], int(question['national']), question['prompt'],
            json.dumps(question.get('options', []), ensure_ascii=False),
            question.get('emoji'), question.get('hint'),
        ))
        for slot, answer in enumerate(question['answers']):
            answer_rows.append((question['id'], slot, answer['text'],
                                json.dumps(answer.get('aliases', []), ensure_ascii=False), answer.get('points')))
    product_rows = [offer for product in data['products'] if (offer := _price_offer(product))]
    with connection:
        connection.execute('DELETE FROM questions')
        connection.execute("DELETE FROM products WHERE source <> 'market:open-prices'")
        connection.executemany('INSERT INTO questions VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)', question_rows)
        connection.executemany('INSERT INTO answers VALUES (?, ?, ?, ?, ?)', answer_rows)
        connection.executemany(_PRICE_INSERT, product_rows)
        connection.execute("INSERT OR REPLACE INTO metadata VALUES ('seed_sha256', ?)", (checksum,))


@dataclass(frozen=True)
class Guess:
    user: str
    name: str
    choice: int | None


class Game:
    """Serialized control and Twitch input for one game's SQLite file."""

    def __init__(self, database: Path, seed: Path, *, clock=None, rng=None):
        database = Path(database)
        database.parent.mkdir(parents=True, exist_ok=True)
        self._lock = RLock()
        self._clock = clock or time.time
        self._rng = rng or random.Random()
        self._db = sqlite3.connect(database, check_same_thread=False)
        self._db.row_factory = sqlite3.Row
        self._closed = False
        self._revision = 0
        try:
            self._db.execute('PRAGMA journal_mode=WAL')
            self._db.execute('PRAGMA foreign_keys=ON')
            self._db.executescript(SCHEMA)
            _migrate_price_offers(self._db)
            _load_seed(self._db, Path(seed))
            self._stats = {'questions': self._db.execute('SELECT count(*) FROM questions').fetchone()[0]}
            self._reload_products()
            self._config = deepcopy(DEFAULT_CONFIG)
            stored = self._db.execute("SELECT value FROM metadata WHERE key='config'").fetchone()
            if stored:
                self._config = self._valid_config(json.loads(stored[0]))
            with self._db:
                self._db.execute('UPDATE matches SET closed_ms=? WHERE closed_ms IS NULL', (self._now(),))
        except BaseException:
            self._db.close()
            raise
        self._reset()

    def _reload_products(self):
        self._stats['products'] = 0
        self._languages = deepcopy(LANGUAGES)
        groups = self._db.execute(
            f"""SELECT language, region, currency, category, count(*) AS count, min(id) AS sample
                FROM products WHERE {PRICE_OFFER_FILTER}
                GROUP BY language, region, currency, category ORDER BY region, category"""
        ).fetchall()
        for row in groups:
            language, region, currency, category, count, sample = row
            metadata = self._languages[language]
            metadata.setdefault('regions', {})[region] = currency
            metadata.setdefault('price_categories', {}).setdefault(region, {})[category] = count
            product = self._db.execute('SELECT * FROM products WHERE id=?', (sample,)).fetchone()
            fields = (*PRICE_DISPLAY_FIELDS, 'price', 'shop_url')
            metadata.setdefault('price_examples', {}).setdefault(region, {})[category] = {
                field: product[field] for field in fields
            }
            self._stats['products'] += count

    def save_market_offers(self, products: list[dict]) -> int:
        offers = [offer for product in products if (offer := _price_offer(product, market=True))]
        with self._lock:
            with self._db:
                before = self._db.total_changes
                self._db.executemany(_PRICE_UPSERT, offers)
                saved = self._db.total_changes - before
            if saved:
                self._reload_products()
                self._revision += 1
            return saved

    def _reset(self):
        self._phase = 'idle'
        self._round = 0
        self._question = None
        self._round_id = None
        self._deadline = None
        self._advance_at = None
        self._started_at = None
        self._hint_stage = 0
        self._match_id = None
        self._attempts: dict[str, Guess] = {}
        self._choices = {}
        self._matched: dict[str, int | None] = {}
        self._solved: set[int] = set()
        self._strikes = 0
        self._played: set[str] = set()
        self._board = []
        self._ladder: dict[str, int] = {}
        self._winners = []
        self._complete = False

    def _now(self) -> int:
        return int(self._clock() * 1000)

    def close(self) -> None:
        with self._lock:
            if not self._closed:
                try:
                    self._finish_match('interrupted')
                finally:
                    self._db.close()
                    self._closed = True

    def catalog(self) -> dict:
        with self._lock:
            return {
                'formats': deepcopy(FORMATS),
                'languages': deepcopy(self._languages),
                'price_markets': deepcopy(PRICE_MARKETS),
                'themes': THEMES.copy(),
                'categories': CATEGORIES.copy(),
                'timers': list(TIMERS),
                'config': deepcopy(self._config),
                'stats': self._stats.copy(),
            }

    def _valid_config(self, patch: dict) -> dict:
        if not isinstance(patch, dict) or patch.keys() - DEFAULT_CONFIG.keys():
            raise ValueError('Choose a supported game setting.')
        result = deepcopy(self._config)
        if patch.get('language', result['language']) != result['language']:
            result['region'] = None
        result.update(patch)
        enums = {
            'format': tuple(FORMATS), 'language': tuple(LANGUAGES), 'theme': tuple(THEMES),
            'difficulty': (*DIFFICULTIES, 'progressive'), 'mode': ('autopilot', 'guided'),
        }
        if any(result[key] not in options for key, options in enums.items()):
            raise ValueError('Choose a supported game, language, theme, difficulty and mode.')
        region = result['region']
        if region is not None and (not isinstance(region, str) or region not in PRICE_MARKETS[result['language']]):
            raise ValueError('Choose a price region for the selected language.')
        if type(result['seconds']) is not int or result['seconds'] not in TIMERS or type(result['national']) is not bool:
            raise ValueError('Choose a supported timer and question pool.')
        if type(result['show_timer']) is not bool:
            raise ValueError('Choose whether to display the answer timer.')
        categories = result['categories']
        if not isinstance(categories, list) or not categories or len(categories) > len(CATEGORIES) or any(
            not isinstance(category, str) or category not in CATEGORIES for category in categories
        ):
            raise ValueError('Select at least one supported product category.')
        result['categories'] = list(dict.fromkeys(categories))
        pacing = patch.get('pacing', result['pacing'])
        if not isinstance(pacing, dict) or pacing.keys() - DEFAULT_CONFIG['pacing'].keys() or any(
            type(seconds) is not int or not 1 <= seconds <= 30 for seconds in pacing.values()
        ):
            raise ValueError('Set each pacing delay to between 1 and 30 seconds.')
        result['pacing'] = {**self._config['pacing'], **pacing}
        return result

    def _configure(self, payload: dict):
        if self._phase != 'idle':
            raise RuntimeError('Stop the current show before changing its settings.')
        config = self._valid_config(payload.get('config', payload))
        with self._db:
            self._db.execute("INSERT OR REPLACE INTO metadata VALUES ('config', ?)",
                             (json.dumps(config, ensure_ascii=False),))
        self._config = config

    def _pool(self, format_id: str) -> list[sqlite3.Row]:
        language = self._config['language']
        national = int(self._config['national'] and language != 'en')
        return self._db.execute(
            'SELECT * FROM questions WHERE language=? AND format=? AND national<=? ORDER BY id',
            (language, format_id, national),
        ).fetchall()

    def _as_question(self, row: sqlite3.Row) -> dict:
        question = dict(row)
        question['options'] = json.loads(question['options'])
        question['answers'] = [
            {'text': answer['text'], 'aliases': json.loads(answer['aliases']), 'points': answer['points']}
            for answer in self._db.execute('SELECT * FROM answers WHERE question_id=? ORDER BY slot', (row['id'],))
        ]
        return question

    def _make_board(self) -> list[dict]:
        categories: dict[str, list] = {}
        for question in self._pool('jeopardy'):
            categories.setdefault(question['category'], []).append(question)
        candidates = [category for category, questions in categories.items() if len(questions) >= 5]
        if len(candidates) < 5:
            raise RuntimeError('This language needs at least five complete category columns.')
        daily_double = self._rng.randrange(25)
        board = []
        selected = self._rng.sample(candidates, k=5)
        national = [category for category in candidates if any(question['national'] for question in categories[category])]
        if national and not any(category in national for category in selected):
            selected[-1] = self._rng.choice(national)
        for column, category in enumerate(selected):
            choices = categories[category].copy()
            self._rng.shuffle(choices)
            cells = []
            for row, difficulty in enumerate(('easy', 'easy', 'medium', 'medium', 'hard')):
                if self._config['difficulty'] != 'progressive':
                    difficulty = self._config['difficulty']
                index = next((index for index, question in enumerate(choices)
                              if question['difficulty'] == difficulty), 0)
                question = choices.pop(index)
                cells.append({'id': f'{column + 1}-{row + 1}', 'points': (row + 1) * 200, 'used': False,
                              'daily_double': column * 5 + row == daily_double, 'question': question})
            board.append({'category': category, 'cells': cells})
        return board

    def _difficulty(self) -> str:
        difficulty = self._config['difficulty']
        if difficulty != 'progressive':
            return difficulty
        return DIFFICULTIES[min(self._round // 5, 2)]

    def _next_question(self) -> dict:
        format_id = self._config['format']
        if format_id == 'price':
            language = self._config['language']
            preferred_region = LANGUAGES[language]['locale'].split('-')[1]
            available_regions = self._languages[language].get('regions', {})
            default_region = (
                preferred_region if preferred_region in available_regions
                else next(iter(available_regions), preferred_region)
            )
            region = self._config['region'] or default_region
            categories = self._config['categories']
            placeholders = ','.join('?' for _ in categories)
            candidates = self._db.execute(
                f"""SELECT * FROM products WHERE language=? AND region=? AND category IN ({placeholders})
                    AND {PRICE_OFFER_FILTER} ORDER BY id""",
                (language, region, *categories),
            ).fetchall()
            if not candidates:
                raise RuntimeError('No branded shop prices match these settings. Choose an available market or category, or refresh retail prices.')
            tiers = len(DIFFICULTIES)
            if len(candidates) >= tiers:
                ordered = sorted(candidates, key=lambda item: item['price'])
                tier = DIFFICULTIES.index(self._difficulty())
                candidates = ordered[tier * len(ordered) // tiers:(tier + 1) * len(ordered) // tiers]
        else:
            candidates = self._pool(format_id)
            preferred = [row for row in candidates if row['difficulty'] == self._difficulty()]
            candidates = preferred or candidates
        if not candidates:
            raise RuntimeError('No questions match this language and pool. Try a different category or region.')
        fresh = [row for row in candidates if row['id'] not in self._played]
        if not fresh:
            self._played.difference_update(row['id'] for row in candidates)
            fresh = candidates
        if format_id == 'price':
            product = dict(self._rng.choice(fresh))
            return {'id': product['id'], 'prompt': PRICE_PROMPTS[product['language']], 'options': [], 'product': product}
        if self._config['national'] and self._config['language'] != 'en':
            # Space local questions out so adding one national set doesn't hide
            # the general question bank or make the toggle invisible in a short show.
            local_turn = self._round % 4 == 0
            matching = [row for row in fresh if bool(row['national']) == local_turn]
            fresh = matching or fresh
        return self._as_question(self._rng.choice(fresh))

    def _set_phase(self, phase: str, *, duration: int | None = None):
        self._phase = phase
        self._advance_at = None if duration is None else self._now() + duration * 1000

    def _new_question(self, question: dict):
        self._round += 1
        self._question = question
        self._round_id = uuid4().hex
        self._played.add(question['id'])
        self._attempts.clear()
        self._choices = _answer_choices(question.get('answers', []), self._config['language'])
        self._matched.clear()
        self._solved.clear()
        self._strikes = 0
        self._deadline = None
        self._started_at = None
        self._hint_stage = 0
        self._winners = []
        self._set_phase('intro', duration=self._config['pacing']['intro'])

    def _start(self):
        if self._phase != 'idle':
            raise RuntimeError('Stop the current show before starting a new one.')
        self._reset()
        if self._config['format'] == 'jeopardy':
            board = self._make_board()
            first = None
        else:
            board = []
            first = self._next_question()
        with self._db:
            row = self._db.execute(
                'INSERT INTO matches(opened_ms, format, config) VALUES (?, ?, ?)',
                (self._now(), self._config['format'], json.dumps(self._config, ensure_ascii=False)),
            )
            self._match_id = row.lastrowid
        self._board = board
        if first is None:
            self._set_phase('board', duration=self._config['pacing']['intro'])
        else:
            self._new_question(first)

    def _all_tiles(self):
        return [cell for column in self._board for cell in column['cells']]

    def _finish_match(self, outcome: str | None = None):
        if self._match_id is not None:
            with self._db:
                now = self._now()
                if outcome and self._question and self._phase in ('intro', 'open', 'locked'):
                    self._db.execute('INSERT OR IGNORE INTO rounds VALUES (?, ?, ?, ?, ?, ?, ?)',
                                     (self._match_id, self._round, self._question['id'], outcome,
                                      len(self._attempts), now, '[]'))
                self._db.execute('UPDATE matches SET closed_ms=? WHERE id=? AND closed_ms IS NULL',
                                 (now, self._match_id))

    def _choose(self, identifier: str):
        if self._phase != 'board':
            raise RuntimeError('The category board is not open.')
        cell = next((candidate for candidate in self._all_tiles() if candidate['id'] == identifier), None)
        if not cell or cell['used']:
            raise ValueError('Choose an unused category tile.')
        question = self._as_question(cell['question'])
        question['points'] = cell['points']
        question['daily_double'] = cell['daily_double']
        cell['used'] = True
        self._new_question(question)

    def _next(self, *, skip=False):
        if self._phase == 'idle':
            self._start()
            return
        if self._complete:
            raise RuntimeError('This show is complete. Stop it to start a new match.')
        if skip and self._phase == 'board':
            self._choose(next(cell['id'] for cell in self._all_tiles() if not cell['used']))
            return
        if self._phase not in ('reveal', 'scoreboard') and not skip:
            raise RuntimeError('Finish the current question before moving on.')
        format_id = self._config['format']
        board_complete = format_id == 'jeopardy' and all(cell['used'] for cell in self._all_tiles())
        ladder_complete = format_id == 'millionaire' and self._round >= len(PRIZES)
        next_question = None if format_id == 'jeopardy' or ladder_complete else self._next_question()
        if skip and self._phase in ('intro', 'open', 'locked'):
            self._record('skipped', [], [])
        self._deadline = None
        self._started_at = None
        if board_complete or ladder_complete:
            self._scoreboard()
        elif format_id == 'jeopardy':
            self._question = None
            self._winners = []
            self._set_phase('board', duration=self._config['pacing']['intro'])
        else:
            self._new_question(next_question)

    def _open(self):
        if self._phase != 'intro':
            raise RuntimeError('Select a question before opening chat.')
        self._started_at = self._now()
        self._deadline = self._started_at + self._config['seconds'] * 1000
        self._set_phase('open')

    def _close_chat(self):
        if self._phase != 'open':
            raise RuntimeError('Chat is not accepting answers right now.')
        self._deadline = None
        self._set_phase('locked', duration=1)

    def _make_winner(self, guess: Guess, points: int, detail: str = '') -> dict:
        return {'name': guess.name, 'points': points, 'detail': detail}

    def _winning_guesses(self) -> tuple[list[dict], list[tuple[Guess, int, int]]]:
        format_id = self._config['format']
        question = self._question
        guesses = list(self._attempts.values())
        answers = question.get('answers', [])
        valid = [guess for guess in guesses if guess.choice is not None]
        awards = []
        winners = []

        def award(guess, points, detail='', win=True):
            awards.append((guess, points, int(win)))
            if win:
                winners.append(self._make_winner(guess, points, detail))

        if format_id == 'millionaire':
            for guess in guesses:
                old = self._ladder.get(guess.user, 0)
                correct = guess.choice is not None and normalize_answer(question['options'][guess.choice], self._config['language']) == normalize_answer(answers[0]['text'], self._config['language'])
                new = min(old + 1, len(PRIZES)) if correct else max([step for step in SAFE_STEPS if step <= old], default=0)
                self._ladder[guess.user] = new
                gain = (PRIZES[new - 1] if new else 0) - (PRIZES[old - 1] if old else 0)
                if correct or gain:
                    award(guess, gain, answers[0]['text'], win=correct)
        elif format_id == 'price':
            price = question['product']['price']
            eligible = [guess for guess in valid if guess.choice <= price]
            if eligible:
                closest = max(guess.choice for guess in eligible)
                for guess in eligible:
                    if guess.choice == closest:
                        award(guess, 1500 if closest == price else 750, self._price_text(price, question['product']['currency']))
        elif format_id == 'pointless':
            points = [answer['points'] if answer['points'] is not None else 100 for answer in answers]
            if valid:
                best = min(points[guess.choice] for guess in valid)
                for guess in valid:
                    if points[guess.choice] == best:
                        award(guess, 100 + (100 - best) * 2 + (500 if best == 0 else 0), answers[guess.choice]['text'])
        elif format_id == 'jeopardy' and valid:
            value = question['points'] * (2 if question['daily_double'] else 1)
            award(valid[0], value, answers[valid[0].choice]['text'])
        elif format_id in ('america', 'feud'):
            scored = set()
            for guess in valid:
                if guess.choice not in scored:
                    answer = answers[guess.choice]
                    award(guess, answer['points'] if answer['points'] is not None else 100, answer['text'])
                    scored.add(guess.choice)
        elif format_id == 'emogenius':
            for guess in valid:
                award(guess, 300, answers[guess.choice]['text'])
        return winners, awards

    def _record(self, outcome: str, winners: list, awards: list):
        with self._db:
            self._db.execute(
                'INSERT INTO rounds VALUES (?, ?, ?, ?, ?, ?, ?)',
                (self._match_id, self._round, self._question['id'], outcome, len(self._attempts),
                 self._now(), json.dumps(winners, ensure_ascii=False)),
            )
            self._db.executemany(
                'INSERT INTO leaderboard VALUES (?, ?, ?, ?, ?) ON CONFLICT(format, viewer) DO UPDATE SET '
                'name=excluded.name, points=points+excluded.points, wins=wins+excluded.wins',
                [(self._config['format'], guess.user, guess.name, points, wins) for guess, points, wins in awards],
            )

    def _reveal(self):
        if self._phase != 'locked':
            raise RuntimeError('Lock chat before revealing the answer.')
        ladder_backup = self._ladder.copy()
        try:
            winners, awards = self._winning_guesses()
            self._record('revealed', winners, awards)
        except Exception:
            self._ladder = ladder_backup
            raise
        self._winners = winners
        self._set_phase('reveal', duration=self._config['pacing']['reveal'])

    def _scoreboard(self):
        self._set_phase('scoreboard', duration=self._config['pacing']['scoreboard'])
        self._complete = (self._config['format'] == 'millionaire' and self._round >= len(PRIZES)) or (
            self._config['format'] == 'jeopardy' and all(cell['used'] for cell in self._all_tiles())
        )
        if self._complete:
            self._finish_match()

    def command(self, action: str, payload: dict | None = None) -> dict:
        with self._lock:
            payload = {} if payload is None else payload
            if not isinstance(payload, dict):
                raise ValueError('Choose a valid host action.')
            if action == 'configure':
                self._configure(payload)
            elif action == 'start':
                self._start()
            elif action == 'next':
                self._next()
            elif action == 'choose':
                self._choose(payload.get('tile', payload.get('id')))
            elif action == 'open':
                self._open()
            elif action == 'lock':
                self._close_chat()
            elif action == 'reveal':
                self._reveal()
            elif action == 'scoreboard':
                if self._phase != 'reveal':
                    raise RuntimeError('Reveal the answer before showing scores.')
                self._scoreboard()
            elif action == 'skip':
                self._next(skip=True)
            elif action == 'stop':
                self._finish_match('stopped')
                self._reset()
            else:
                raise ValueError('Choose a supported host action.')
            self._revision += 1
            return self.snapshot()

    def accept_chat(self, user_id: str, display: str, message: str, received_ms: int | None = None) -> bool:
        with self._lock:
            stamp = self._now() if received_ms is None else received_ms
            if (self._phase != 'open' or self._deadline is None or type(stamp) is not int or
                    not self._started_at <= stamp < self._deadline):
                return False
            if not isinstance(user_id, str) or not isinstance(message, str) or not isinstance(display, str):
                return False
            if not user_id or len(user_id) > 128 or user_id in self._attempts or len(self._attempts) >= MAX_ANSWERS:
                return False
            display = _label(display) or 'Viewer'
            text = CHAT_PREFIX.sub('', message.strip())
            if not text or len(text) > 80 or text.startswith(('!', '/')):
                return False
            format_id = self._config['format']
            if format_id == 'millionaire':
                match = OPTION_INPUT.fullmatch(text)
                if not match:
                    return False
                choice = 'abcd'.index(match[1].lower()) if match[1].isalpha() else int(match[1]) - 1
            elif format_id == 'price':
                choice = parse_price(text, currency=self._question['product']['currency'])
                if choice is None:
                    return False
            else:
                text = normalize_answer(text, self._config['language'])
                if not text:
                    return False
                if text not in self._matched:
                    self._matched[text] = _lookup_answer(text, self._choices)
                choice = self._matched[text]
            self._attempts[user_id] = Guess(user_id, display, choice)
            if format_id == 'jeopardy' and choice is not None:
                self._close_chat()
            elif format_id in ('america', 'feud'):
                if choice is not None:
                    self._solved.add(choice)
                    if len(self._solved) == len(self._question['answers']):
                        self._close_chat()
                elif format_id == 'feud':
                    self._strikes += 1
                    if self._strikes == 3:
                        self._close_chat()
            self._revision += 1
            return True

    def tick(self) -> bool:
        with self._lock:
            now = self._now()
            if self._phase == 'open' and self._deadline is not None:
                if now >= self._deadline:
                    self._close_chat()
                    self._revision += 1
                    return True
                if self._config['format'] == 'emogenius':
                    elapsed = now - self._started_at
                    total = self._deadline - self._started_at
                    stage = 2 if elapsed * 4 >= total * 3 else 1 if elapsed * 2 >= total else 0
                    if stage != self._hint_stage:
                        self._hint_stage = stage
                        self._revision += 1
                        return True
                return False
            if (self._config['mode'] != 'autopilot' or self._advance_at is None or
                    self._complete or now < self._advance_at):
                return False
            if self._phase == 'board':
                self._choose(next(cell['id'] for cell in self._all_tiles() if not cell['used']))
            elif self._phase == 'intro':
                self._open()
            elif self._phase == 'locked':
                self._reveal()
            elif self._phase == 'reveal':
                self._scoreboard()
            elif self._phase == 'scoreboard':
                self._next()
            else:
                return False
            self._revision += 1
            return True

    def _leaderboard(self) -> list:
        return [dict(row) for row in self._db.execute(
            'SELECT name, points, wins FROM leaderboard WHERE format=? ORDER BY points DESC,wins DESC,name,viewer LIMIT 10',
            (self._config['format'],),
        )]

    @staticmethod
    def _price_text(price: int, currency: str) -> str:
        amount = price / 100
        return f'{amount:.2f} {currency}'

    def _public_question(self) -> dict | None:
        if not self._question:
            return None
        question = self._question
        format_id = self._config['format']
        revealed = self._phase in ('reveal', 'scoreboard')
        safe = {key: question[key] for key in ('prompt', 'options', 'emoji', 'points', 'daily_double') if key in question}
        safe['id'] = self._round_id
        answers = question.get('answers', [])
        if format_id == 'price':
            product = question['product']
            safe['product'] = {key: product[key] for key in PRICE_DISPLAY_FIELDS}
            if revealed:
                safe['answer'] = self._price_text(product['price'], product['currency'])
                safe['product']['price'] = product['price']
                safe['product']['shop_url'] = product['shop_url']
        elif format_id in ('america', 'feud'):
            safe['slots'] = [
                {
                    'mask': _mask(answer['text']) if format_id == 'america' else '',
                    **({'answer': answer['text'], 'points': answer['points']} if index in self._solved or revealed else {}),
                }
                for index, answer in enumerate(answers)
            ]
        elif format_id == 'emogenius':
            if self._hint_stage >= 1 or revealed:
                safe['category'] = question.get('category')
            if self._hint_stage >= 2 and answers:
                safe['mask'] = _mask(answers[0]['text'])
        else:
            safe['category'] = question.get('category')
        if revealed and answers:
            safe['answer'] = answers[0]['text']
            safe['answers'] = [{'text': answer['text'], 'points': answer['points']} for answer in answers]
        return safe

    def snapshot(self) -> dict:
        with self._lock:
            count = len(self._attempts)
            poll = [0, 0, 0, 0]
            if count and self._config['format'] == 'millionaire':
                for guess in self._attempts.values():
                    poll[guess.choice] += 1
                percentages, remainder = zip(*(divmod(votes * 100, count) for votes in poll))
                poll = list(percentages)
                for slot in sorted(range(4), key=lambda index: remainder[index], reverse=True)[:100 - sum(poll)]:
                    poll[slot] += 1
            return {
                'phase': self._phase,
                'revision': self._revision,
                'round': self._round,
                'question': deepcopy(self._public_question()),
                'poll': poll,
                'answered': count,
                'deadline_ms': self._deadline,
                'board': [{'category': column['category'],
                           'cells': [{key: cell[key] for key in ('id', 'points', 'used')} for cell in column['cells']]}
                          for column in self._board],
                'leaderboard': self._leaderboard(),
                'config': deepcopy(self._config),
                'format_title': FORMATS[self._config['format']]['titles'][self._config['language']],
                'winners': deepcopy(self._winners),
                'strikes': self._strikes,
                'busts': sum(guess.choice is None for guess in self._attempts.values())
                         if self._phase in ('reveal', 'scoreboard') and self._config['format'] == 'pointless' else 0,
                'ladder': {'step': min(self._round, len(PRIZES)), 'prizes': list(PRIZES), 'safe': list(SAFE_STEPS)},
                'complete': self._complete,
                'stats': self._stats.copy(),
            }
