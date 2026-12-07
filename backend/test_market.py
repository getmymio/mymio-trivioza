from contextlib import closing
import gzip
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

import market
from trivioza_runtime import Game


def observation(**patch):
    return {
        'currency': 'PLN', 'product_code': '5901234567890', 'location_id': 42,
        'date': '2026-12-04', 'price': '4.35',
        'price_per': None, 'duplicate_of': None, 'price_is_discounted': False,
        'proof': {'type': 'RECEIPT'},
        'product': {'product_name': 'Chocolate bar', 'brands': 'Example Brand', 'quantity': '100 g'},
        'location': {'osm_address_country_code': 'PL', 'osm_tag_key': 'shop', 'osm_brand': 'Example Retailer',
                     'website_url': 'https://shop.example/chocolate'},
        **patch,
    }


class MarketRefreshTests(unittest.TestCase):
    def test_single_merchants_skus_and_observations_are_required(self):
        unnamed = {**observation()['location'], 'osm_brand': None}
        unbranded = {**observation()['product'], 'brands': None}
        wrong_region = {**observation()['location'], 'osm_address_country_code': 'DE'}
        market_average = {**observation()['location'], 'osm_tag_key': 'landuse'}
        offer_rows = [
            observation(),
            observation(date='2026-12-03', price='4.50'),
            observation(location_id=43, price='5.10', location={**unnamed, 'osm_name': 'Another Shop'}),
            observation(product_code='5901234567891', location=unnamed),
            observation(product_code='5901234567892', product=unbranded),
            observation(product_code='5901234567893', location=wrong_region),
            observation(product_code='5901234567894', price_is_discounted=True),
            observation(product_code='5901234567895', price_per='KILOGRAM'),
            observation(product_code='5901234567896', location=market_average),
            observation(product_code='5901234567897', proof={'type': 'SHOP_IMPORT'}),
            observation(product_code='5901234567898', date=None),
            observation(product_code='5901234567899', currency='EUR'),
        ]
        with patch.object(market, '_read', return_value={'items': offer_rows}) as read:
            offers = market._groceries('pl', 'PL', 'PLN')
        params = parse_qs(urlsplit(read.call_args.args[0]).query)
        self.assertEqual(params['location__osm_address_country_code'], ['PL'])
        self.assertEqual(params['currency'], ['PLN'])
        self.assertEqual([(row['shop'], row['price']) for row in offers],
                         [('Example Retailer', 435), ('Another Shop', 510)])
        self.assertEqual(offers[0]['brand'], 'Example Brand')
        self.assertEqual(offers[0]['description'], '100 g')
        self.assertEqual(offers[0]['observed_on'], '2026-12-04')

    def test_refresh_persists_newer_offers_and_keeps_cache_when_unavailable(self):
        def read(items):
            def fetch(url):
                region = parse_qs(urlsplit(url).query)['location__osm_address_country_code'][0]
                if region == 'PL':
                    return {'items': items}
                if region == 'US':
                    raise OSError('Temporary outage')
                return {'items': []}
            return fetch

        with tempfile.TemporaryDirectory() as directory:
            directory = Path(directory)
            database = directory / 'test.db'
            seed = directory / 'seed.json.gz'
            seed.write_bytes(gzip.compress(json.dumps({'questions': [], 'products': []}).encode()))
            with closing(Game(database, seed)) as game:
                with patch.object(market, '_read', side_effect=read([observation()])):
                    result = market.refresh(game, database)
                self.assertEqual(result['saved'], {market.OPEN_PRICES: 1})
                self.assertEqual(result['unavailable'], [market.OPEN_PRICES])
                self.assertEqual(result['failed_regions'], ['US'])
                self.assertEqual(game.catalog()['languages']['pl']['regions'], {'PL': 'PLN'})
                self.assertEqual(game.catalog()['languages']['pl']['price_categories'], {'PL': {'groceries': 1}})
                with patch.object(market, '_read', side_effect=read([observation()])):
                    self.assertEqual(market.refresh(game, database)['saved'], {})
                with patch.object(market, '_read', side_effect=read([observation(date='2026-12-03', price='3.85')])):
                    self.assertEqual(market.refresh(game, database)['saved'], {})
                with patch.object(market, '_read', side_effect=read([observation(date='2026-12-05', price='4.75')])):
                    self.assertEqual(market.refresh(game, database)['saved'], {market.OPEN_PRICES: 1})
                with patch.object(market, '_read', side_effect=OSError):
                    self.assertEqual(market.refresh(game, database)['saved'], {})
                game.command('configure', {'language': 'pl', 'format': 'price'})
                game.command('start')
                game.command('open')
                self.assertTrue(game.accept_chat('viewer', 'Player', '4,75'))
                game.command('lock')
                state = game.command('reveal')
                self.assertEqual(state['winners'][0]['points'], 1500)
                self.assertEqual(state['question']['product']['observed_on'], '2026-12-05')
                self.assertEqual(state['question']['product']['price'], 475)


if __name__ == '__main__':
    unittest.main()
