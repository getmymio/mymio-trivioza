"""Validate the checked-in snapshot of branded retail offers."""

from datetime import date
import json
from pathlib import Path
from urllib.parse import urlsplit

from seed_content import LOCALES


SNAPSHOT = Path(__file__).resolve().parents[1] / 'data' / 'retail-offers.json'
MARKETS = {
    **{(language, region): currency for language, (region, currency) in LOCALES.items()},
    ('en', 'US'): 'USD',
    ('en', 'CA'): 'CAD',
    ('de', 'CH'): 'CHF',
    ('es', 'MX'): 'MXN',
}
CATEGORIES = {'groceries', 'vehicles', 'electronics', 'collectibles', 'home'}


def validate_products(catalog):
    identifiers = set()
    markets = set()
    categories = set()
    for offer in catalog:
        market = (offer['language'], offer['region'])
        link = urlsplit(offer['shop_url'])
        observed = offer['observed_on']
        if (
            offer['id'] in identifiers or MARKETS.get(market) != offer['currency']
            or offer['category'] not in CATEGORIES
            or type(offer['price']) is not int or offer['price'] <= 0
            or not all(offer[field].strip() for field in ('id', 'name', 'brand', 'shop'))
            or not offer['source'].startswith('reference:')
            or link.scheme != 'https' or not link.hostname or link.username or link.password
            or date.fromisoformat(observed).isoformat() != observed
        ):
            raise ValueError(f"Invalid retail offer {offer['id']}")
        identifiers.add(offer['id'])
        markets.add(market)
        categories.add(offer['category'])
    if markets != set(MARKETS) or categories != CATEGORIES:
        raise ValueError('The retail snapshot must cover all supported markets and product categories')


def products():
    return json.loads(SNAPSHOT.read_text(encoding='utf-8'))
