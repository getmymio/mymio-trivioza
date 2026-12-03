"""Fetch optional reference prices. Live rounds never call external services."""

from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
import json
import re
import sqlite3
from contextlib import closing
from urllib.parse import urlencode
from urllib.request import Request, urlopen


OPEN_PRICES = 'market:open-prices'
SCRYFALL = 'market:scryfall'
POKEMON = 'market:pokemon-tcg'
DUMMYJSON = 'demo:dummyjson'
REGION_LANGUAGE = {'GB': 'en', 'US': 'en', 'CA': 'en', 'PL': 'pl', 'DE': 'de', 'FR': 'fr',
                   'IT': 'it', 'SE': 'sv', 'ES': 'es', 'MX': 'es', 'CH': 'de'}
CARD_NAMES = ('Black Lotus', 'Sol Ring', 'Lightning Bolt', 'Birds of Paradise', 'Snapcaster Mage')
DUMMY_CATEGORIES = {'groceries': 'groceries', 'vehicle': 'vehicles', 'motorcycle': 'vehicles',
                    'laptops': 'electronics', 'smartphones': 'electronics', 'tablets': 'electronics'}
AGENT = 'Trivioza/0.1 (+https://github.com/getmymio/mymio-trivioza)'


def _read(url):
    request = Request(url, headers={'Accept': 'application/json', 'User-Agent': AGENT})
    with urlopen(request, timeout=8) as response:
        return json.loads(response.read(4 * 1024 * 1024 + 1), parse_float=Decimal)


def _cents(value):
    try:
        cents = Decimal(str(value)) * 100
        if cents.is_finite() and 0 < cents < 1_000_000_000:
            return max(1, int(cents.to_integral_value(rounding=ROUND_HALF_UP)))
    except (InvalidOperation, ValueError):
        pass
    return 0


def _text(value, length):
    return ' '.join(str(value or '').split())[:length]


def _product(source, identifier, language, region, currency, price, category, name, description):
    slug = re.sub(r'[^a-zA-Z0-9_-]+', '-', str(identifier))[:70]
    return {
        'id': f'{source}:{region}:{slug}', 'language': language, 'region': region, 'currency': currency,
        'price': price, 'category': category, 'name': _text(name, 100), 'description': _text(description, 220),
        'emoji': {'groceries': '🛒', 'collectibles': '🃏', 'vehicles': '🚙',
                  'electronics': '💻', 'home': '📦'}[category],
        'image': None, 'source': source,
    }


def _groceries(regions):
    response = _read('https://prices.openfoodfacts.org/api/v1/prices?size=60&order_by=-date&price__isnull=false')
    products = {}
    for row in response.get('items', []):
        region = (row.get('location') or {}).get('osm_address_country_code')
        market = regions.get(region)
        if not market or market[1] != row.get('currency') or row.get('price_per') or row.get('duplicate_of'):
            continue
        product = row.get('product') or {}
        name = product.get('product_name') or row.get('product_name')
        identifier, price = row.get('product_code'), _cents(row.get('price'))
        if name and identifier and price:
            date = row.get('date')
            sample = _product(OPEN_PRICES, identifier, market[0], region, market[1], price,
                              'groceries', name, f'Open Prices · {date}' if date else 'Open Prices')
            products.setdefault(sample['id'], sample)
    return list(products.values())


def _scryfall():
    query = '(' + ' or '.join(f'!"{name}"' for name in CARD_NAMES) + ') eur>0'
    data = _read('https://api.scryfall.com/cards/search?' + urlencode({'q': query}))
    return [(card.get('id'), card.get('name'), 'EUR', (card.get('prices') or {}).get('eur'))
            for card in data.get('data', [])][:25]


def _pokemon():
    params = urlencode({'pageSize': 5, 'select': 'id,name,cardmarket', 'q': 'set.id:base1'})
    data = _read('https://api.pokemontcg.io/v2/cards?' + params)
    return [(card.get('id'), card.get('name'), 'EUR', ((card.get('cardmarket') or {}).get('prices') or {}).get('avg7'))
            for card in data.get('data', [])]


def _rates():
    data = _read('https://api.frankfurter.dev/v2/providers/ecb/rates?base=EUR&quotes=USD,GBP,PLN,SEK,MXN,CAD,CHF')
    return {**{quote['quote']: (Decimal(str(quote['rate'])), quote['date']) for quote in data},
            'EUR': (Decimal(1), '')}


def _cards(source, claims, rates, markets):
    rows = []
    for identifier, name, currency, raw in claims:
        price = _cents(raw)
        if not (identifier and name and price) or currency != 'EUR':
            continue
        for region, (lang, local) in markets.items():
            rate, date = rates.get(local, (Decimal(0), ''))
            converted = _cents(Decimal(price) * rate / 100)
            if converted:
                label = 'Scryfall' if source == SCRYFALL else 'Pokémon TCG API · Cardmarket'
                detail = f'{label} · ECB {date}' if local != currency else label
                rows.append(_product(source, identifier, lang, region, local, converted, 'collectibles', name, detail))
    return rows


def _demo():
    data = _read('https://dummyjson.com/products?limit=40&select=id,title,category,price')
    return [_product(DUMMYJSON, row['id'], 'en', 'US', 'USD', _cents(row['price']),
                     DUMMY_CATEGORIES.get(row['category'], 'home'), row['title'], 'DummyJSON · demonstration price')
            for row in data.get('products', []) if _cents(row.get('price')) and row.get('id') and row.get('title')]


def refresh(game, database):
    markets = {}
    for lang, metadata in game.catalog()['languages'].items():
        for region, currency in metadata.get('regions', {}).items():
            if REGION_LANGUAGE.get(region) == lang:
                markets[region] = lang, currency
    feeds = {OPEN_PRICES: lambda: _groceries(markets), SCRYFALL: _scryfall, POKEMON: _pokemon,
             DUMMYJSON: _demo, 'exchange-rates': _rates}
    results, unavailable = {}, []
    with ThreadPoolExecutor(max_workers=4) as pool:
        jobs = {source: pool.submit(fetch) for source, fetch in feeds.items()}
        for source, job in jobs.items():
            try:
                results[source] = job.result()
            except (OSError, ValueError, TypeError, AttributeError, KeyError):
                unavailable.append(source)
    rates = results.pop('exchange-rates', {'EUR': (Decimal(1), '')})
    for source in (SCRYFALL, POKEMON):
        if source in results:
            results[source] = _cards(source, results[source], rates, markets)
    for source, products in results.items():
        if not products:
            unavailable.append(source)
    saved = {}
    fields = ('id', 'language', 'region', 'category', 'name', 'description', 'currency', 'price', 'emoji', 'image', 'source')
    with closing(sqlite3.connect(database, timeout=8)) as connection, connection:
        for source, rows in results.items():
            if rows:
                products = {row['id']: tuple(row[field] for field in fields) for row in rows}
                refreshed_markets = {(source, row['language'], row['region'], row['currency']) for row in rows}
                connection.executemany(
                    'DELETE FROM products WHERE source=? AND language=? AND region=? AND currency=?',
                    refreshed_markets,
                )
                connection.executemany('INSERT INTO products VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)', products.values())
                saved[source] = len(products)
    game.reload_product_catalog()
    return {'saved': saved, 'unavailable': unavailable}
