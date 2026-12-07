"""Refresh dated grocery offers from named retailers using Open Prices."""

from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
import json
from urllib.parse import urlencode
from urllib.request import Request, urlopen


OPEN_PRICES = 'market:open-prices'
PRICE_API = 'https://prices.openfoodfacts.org/api/v1/prices'
AGENT = 'Trivioza/0.1 (+https://github.com/getmymio/mymio-trivioza)'
STORE_PROOFS = {'RECEIPT', 'PRICE_TAG'}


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


def _groceries(language, region, currency):
    params = {
        'size': 60,
        'order_by': '-date,-id',
        'price__isnull': 'false',
        'date__isnull': 'false',
        'currency': currency,
        'location__osm_address_country_code': region,
    }
    response = _read(f'{PRICE_API}?{urlencode(params)}')
    offers = {}
    for row in response.get('items', []):
        location = row.get('location') or {}
        proof = row.get('proof') or {}
        if (
            location.get('osm_address_country_code') != region or row.get('currency') != currency
            or location.get('osm_tag_key') != 'shop' or proof.get('type') not in STORE_PROOFS
            or row.get('price_per') or row.get('duplicate_of') or row.get('price_is_discounted')
            or row.get('receipt_quantity') not in (None, 1)
        ):
            continue
        product = row.get('product') or {}
        name = product.get('product_name')
        brands = product.get('brands')
        shop = location.get('osm_brand') or location.get('osm_name')
        code = row.get('product_code')
        location_id = row.get('location_id')
        observed_on = row.get('date')
        price = _cents(row.get('price'))
        if not (name and brands and isinstance(brands, str) and shop and isinstance(code, str)
                and code.isascii() and code.isdigit() and location_id and observed_on and price):
            continue
        identifier = f'{OPEN_PRICES}:{region}:{code}:{location_id}'
        offers.setdefault(identifier, {
            'id': identifier,
            'language': language,
            'region': region,
            'currency': currency,
            'category': 'groceries',
            'name': name,
            'description': product.get('quantity'),
            'brand': brands.partition(',')[0],
            'shop': shop,
            'shop_url': location.get('website_url'),
            'observed_on': observed_on,
            'source': OPEN_PRICES,
            'price': price,
            'emoji': '🛒',
        })
    return list(offers.values())


def refresh(game, _database):
    # The host passes the database path. The game owns the connection and serializes writes.
    markets = game.catalog()['price_markets']
    offers, failed = [], []
    with ThreadPoolExecutor(max_workers=6) as pool:
        jobs = {
            pool.submit(_groceries, language, region, currency): region
            for language, regions in markets.items()
            for region, currency in regions.items()
        }
        for job, region in jobs.items():
            try:
                offers.extend(job.result())
            except (OSError, ValueError, TypeError, AttributeError, KeyError):
                failed.append(region)
    saved = game.save_market_offers(offers)
    return {
        'saved': {OPEN_PRICES: saved} if saved else {},
        'unavailable': [OPEN_PRICES] if failed else [],
        'failed_regions': sorted(failed),
    }
