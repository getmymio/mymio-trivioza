from pathlib import Path
import sqlite3
import tempfile
import unittest
from unittest.mock import patch

import market
from trivioza_runtime import SCHEMA


class MarketRefreshTests(unittest.TestCase):
    def test_market_cache_converts_prices_and_keeps_old_rows_during_outage(self):
        class Game:
            def catalog(self):
                return {'languages': {'en': {'regions': {'US': 'USD', 'GB': 'GBP'}},
                                      'pl': {'regions': {'PL': 'PLN'}}}}

            def reload_product_catalog(self):
                pass

        with tempfile.TemporaryDirectory() as directory:
            database = Path(directory) / 'test.db'
            connection = sqlite3.connect(database)
            try:
                connection.executescript(SCHEMA)
                with connection:
                    connection.execute('INSERT INTO products VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)', (
                        'offline', 'en', 'GB', 'groceries', 'Tea', '', 'GBP', 450, '🫖', None, 'offline'
                    ))
                with (
                    patch.object(market, '_scryfall', return_value=[('card-1', 'Card', 'EUR', '3.50')]),
                    patch.object(market, '_pokemon', side_effect=OSError),
                    patch.object(market, '_groceries', return_value=[]),
                    patch.object(market, '_demo', return_value=[]),
                    patch.object(market, '_rates', return_value={
                        'PLN': (market.Decimal('4.20'), '2026-12-03'),
                        'USD': (market.Decimal('1.13'), '2026-12-03'),
                    }),
                ):
                    result = market.refresh(Game(), database)
                self.assertEqual(result['saved'], {market.SCRYFALL: 2})
                self.assertIn(market.POKEMON, result['unavailable'])
                self.assertEqual(connection.execute(
                    "SELECT price FROM products WHERE currency='PLN'"
                ).fetchone(), (1470,))
                with (
                    patch.object(market, '_scryfall', return_value=[('card-2', 'Card two', 'EUR', '4.00')]),
                    patch.object(market, '_pokemon', return_value=[]),
                    patch.object(market, '_groceries', return_value=[]),
                    patch.object(market, '_demo', return_value=[]),
                    patch.object(market, '_rates', return_value={
                        'USD': (market.Decimal('1.13'), '2026-12-04'),
                    }),
                ):
                    self.assertEqual(market.refresh(Game(), database)['saved'], {market.SCRYFALL: 1})
                self.assertEqual(connection.execute(
                    'SELECT currency, price FROM products WHERE source=? ORDER BY currency', (market.SCRYFALL,)
                ).fetchall(), [('PLN', 1470), ('USD', 452)])
                with (
                    patch.object(market, '_scryfall', side_effect=OSError),
                    patch.object(market, '_pokemon', return_value=[]),
                    patch.object(market, '_groceries', return_value=[]),
                    patch.object(market, '_demo', return_value=[]),
                    patch.object(market, '_rates', return_value={}),
                ):
                    self.assertEqual(market.refresh(Game(), database)['saved'], {})
                self.assertEqual(connection.execute('SELECT COUNT(*) FROM products').fetchone(), (3,))
            finally:
                connection.close()


if __name__ == '__main__':
    unittest.main()
