from pathlib import Path
from collections import Counter
from contextlib import closing
import gzip
import json
import random
import sqlite3
import tempfile
import unittest

from trivioza_runtime import FORMATS, LANGUAGES, Game, PRIZES, SCHEMA, normalize_answer, parse_price


SEED = Path(__file__).resolve().parents[1] / 'data' / 'seed.json.gz'


def question(identifier, format_id, prompt, answers, *, category='History', options=None, emoji=None,
             national=False, language='en', difficulty='medium'):
    return {
        'id': identifier, 'format': format_id, 'language': language, 'national': national,
        'category': category, 'difficulty': difficulty, 'prompt': prompt,
        'answers': [{'text': item, 'points': points} for item, points in answers],
        'options': options or [], 'emoji': emoji,
    }


class EngineTest(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        root = Path(self.temporary.name)
        self.database = root / 'trivioza.db'
        self.seed = root / 'seed.json.gz'
        self.time = 15000
        questions = [
            question('ladder', 'millionaire', 'Which is an animal?', [('Dog', None)],
                     options=['Rock', 'Dog', 'Tree', 'Chair']),
            question('rare', 'pointless', 'Name a fruit', [('Apple', 95), ('Plum', 15), ('Apricot', 0)]),
            question('seven', 'america', 'Something you can find in a market',
                     [(name, 100) for name in ('Apples', 'Cake', 'Socks', 'Milk', 'Juice', 'Glasses', 'Bread')]),
            question('rank', 'feud', 'Name food served cold',
                     [(name, points) for name, points in [('Ice cream', 55), ('Salad', 20), ('Fruit', 15), ('Yogurt', 6), ('Custard', 4)]]),
            question('emoji', 'emogenius', 'Decode this phrase', [('Space Invaders', None)], emoji='🚀 👾', category='Games'),
        ]
        for column in range(5):
            for row in range(5):
                questions.append(question(f'tile-{column}-{row}', 'jeopardy', 'What is the clue answer?',
                                 [('France', None)], category=f'Category {column}', difficulty=('easy', 'medium', 'hard')[row % 3]))
        self.products = []
        for identifier, region, currency, price in (('camera', 'GB', 'GBP', 12000), ('camera-us', 'US', 'USD', 13500)):
            self.products.append({
                'id': identifier, 'language': 'en', 'category': 'electronics', 'region': region,
                'currency': currency, 'price': price, 'name': 'Lumix DMC-FS16', 'description': 'Digital camera',
                'emoji': '📷', 'brand': 'Panasonic', 'shop': 'Test Camera Shop',
                'shop_url': 'https://retail.example/lumix', 'observed_on': '2026-12-04', 'source': 'reference',
            })
        self.seed.write_bytes(gzip.compress(json.dumps({'questions': questions, 'products': self.products}).encode()))
        self.game = self.new_game()

    def new_game(self):
        return Game(self.database, self.seed, clock=lambda: self.time, rng=random.Random(0))

    def tearDown(self):
        self.game.close()
        self.temporary.cleanup()

    def open(self, format_id, **config):
        self.game.command('configure', {'format': format_id, **config})
        self.game.command('start')
        if format_id == 'jeopardy':
            self.game.command('choose', {'tile': '1-1'})
        return self.game.command('open')

    def reveal(self):
        if self.game.snapshot()['phase'] == 'open':
            self.game.command('lock')
        return self.game.command('reveal')

    def test_localized_digit_grouping_and_fuzzy_matching(self):
        self.assertEqual(normalize_answer('L’Étoile, ŁÓDŹ!', 'fr'), 'etoile lodz')
        for value in ('12.500', '12,500', '12500zł', '£12500', '12 500', "CHF12'500", '12,500.00', '12.500,00'):
            self.assertEqual(parse_price(value), 1250000, value)
        self.assertEqual(parse_price('12,50'), 1250)
        self.assertIsNone(parse_price('12,50,0'))
        self.assertIsNone(parse_price('12 or 13'))
        self.assertIsNone(parse_price('£120 CAD'))
        self.assertIsNone(parse_price('12500zł', currency='EUR'))
        self.assertEqual(parse_price('MXN $125', currency='MXN'), 12500)

    def test_millionaire_poll_stays_public_without_answer_and_protects_safe_step(self):
        initial = self.open('millionaire')
        self.assertNotIn('answer', initial['question'])
        public_id = initial['question']['id']
        self.assertNotEqual(public_id, self.game._question['id'])
        for round_no in range(5):
            self.assertTrue(self.game.accept_chat('1', 'Ada', 'B'))
            self.assertFalse(self.game.accept_chat('1', 'Ada', 'A'))
            self.assertTrue(self.game.accept_chat('2', 'Sam', '4'))
            self.assertEqual(self.game.snapshot()['poll'], [0, 50, 0, 50])
            self.game.command('lock')
            self.assertNotIn('answer', self.game.snapshot()['question'])
            self.assertEqual(self.game.command('reveal')['question']['answer'], 'Dog')
            if round_no < 4:
                self.game.command('next')
                self.game.command('open')
                self.assertNotEqual(self.game.snapshot()['question']['id'], public_id)
        self.assertEqual(self.game.snapshot()['leaderboard'][0]['points'], PRIZES[4])
        self.game.command('next')
        self.game.command('open')
        self.game.accept_chat('1', 'Ada', '1')
        self.assertEqual(self.reveal()['leaderboard'][0]['points'], PRIZES[4])

    def test_pointless_awards_zero_obscurity_and_counts_a_bust(self):
        self.open('pointless')
        self.game.accept_chat('1', 'Ada', 'Apricot')
        self.game.accept_chat('2', 'Sam', 'Apple')
        self.game.accept_chat('3', 'Lee', 'Rhinoceros')
        result = self.reveal()
        self.assertEqual(result['busts'], 1)
        self.assertEqual(result['winners'], [{'name': 'Ada', 'points': 800, 'detail': 'Apricot'}])

    def test_price_region_uses_own_currency_and_never_rewards_overbid(self):
        initial = self.open('price', region='US')
        self.assertEqual(initial['question']['product']['currency'], 'USD')
        self.assertEqual(initial['question']['product']['brand'], 'Panasonic')
        self.assertEqual(initial['question']['product']['shop'], 'Test Camera Shop')
        self.assertEqual(initial['question']['product']['observed_on'], '2026-12-04')
        self.assertNotIn('price', initial['question']['product'])
        self.assertNotIn('shop_url', initial['question']['product'])
        self.assertFalse(self.game.accept_chat('1', 'Ada', '£135'))
        self.assertTrue(self.game.accept_chat('1', 'Ada', '$135'))
        self.game.accept_chat('2', 'Sam', '$136')
        self.game.accept_chat('3', 'Lee', '$134')
        result = self.reveal()
        self.assertEqual(result['question']['product']['price'], 13500)
        self.assertEqual(result['question']['product']['shop_url'], 'https://retail.example/lumix')
        self.assertEqual(result['winners'][0]['name'], 'Ada')
        self.assertEqual(result['winners'][0]['points'], 1500)

    def test_price_difficulty_changes_the_market_price_tier(self):
        with closing(sqlite3.connect(self.database)) as database, database:
            database.executemany('INSERT INTO products VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)', (
                ('low-camera', 'en', 'US', 'electronics', 'Compact camera', '', 'USD',
                 3_500, '📷', None, 'reference', 'Fujifilm', 'Test Camera Shop', None, None),
                ('high-camera', 'en', 'US', 'electronics', 'Studio camera', '', 'USD',
                 65_000, '📷', None, 'reference', 'Panasonic', 'Test Camera Shop', None, None),
            ))
        for difficulty, expected in (('easy', 3_500), ('medium', 13_500), ('hard', 65_000)):
            with self.subTest(difficulty=difficulty):
                self.open('price', region='US', difficulty=difficulty)
                self.assertEqual(self.reveal()['question']['product']['price'], expected)
                self.game.command('stop')

    def test_jeopardy_board_has_twenty_five_tiles_and_first_correct_gets_points(self):
        initial = self.open('jeopardy')
        self.assertEqual([cell['points'] for cell in initial['board'][0]['cells']], [200, 400, 600, 800, 1000])
        self.assertEqual(sum(len(column['cells']) for column in initial['board']), 25)
        self.assertNotIn('daily_double', initial['board'][0]['cells'][0])
        self.assertTrue(self.game.accept_chat('1', 'Ada', 'frnce'))
        self.assertEqual(self.game.snapshot()['phase'], 'locked')
        self.assertNotIn('answer', self.game.snapshot()['question'])
        self.assertFalse(self.game.accept_chat('2', 'Sam', 'France'))
        winners = self.reveal()['winners']
        self.assertEqual([item['name'] for item in winners], ['Ada'])
        self.assertIn(winners[0]['points'], (200, 400))

    def test_skip_from_category_board_selects_an_available_clue(self):
        self.game.command('configure', {'format': 'jeopardy'})
        self.assertEqual(self.game.command('start')['phase'], 'board')
        state = self.game.command('skip')
        self.assertEqual(state['phase'], 'intro')
        self.assertEqual(state['board'][0]['cells'][0]['used'], True)

    def test_clue_board_has_one_bonus_and_stops_after_all_tiles(self):
        self.game.command('configure', {'format': 'jeopardy'})
        board = self.game.command('start')['board']
        cells = [tile for column in board for tile in column['cells']]
        bonuses = 0
        for index, tile in enumerate(cells):
            if index:
                self.game.command('next')
            chosen = self.game.command('choose', {'tile': tile['id']})['question']
            bonuses += int(chosen['daily_double'])
            self.game.command('open')
            self.game.accept_chat('1', 'Ada', 'France')
            result = self.reveal()['winners'][0]
            self.assertEqual(result['points'], tile['points'] * (2 if chosen['daily_double'] else 1))
        self.assertEqual(bonuses, 1)
        self.assertTrue(self.game.command('scoreboard')['complete'])
        with self.assertRaises(RuntimeError):
            self.game.command('next')

    def test_survey_slots_flip_individually_and_feud_ends_after_three_strikes(self):
        initial = self.open('america')
        slots = initial['question']['slots']
        self.assertEqual(len(slots), 7)
        self.assertEqual(slots[0]['mask'], 'A _ _ _ _ _')
        self.assertNotIn('answer', slots[1])
        self.game.accept_chat('1', 'Ada', 'apples')
        self.assertEqual(self.game.snapshot()['question']['slots'][0]['answer'], 'Apples')
        self.assertNotIn('answer', self.game.snapshot()['question']['slots'][1])
        self.game.command('stop')
        self.open('feud')
        self.game.accept_chat('1', 'Ada', 'ice cream')
        for viewer in ('a', 'b', 'c'):
            self.game.accept_chat(viewer, 'Viewer', 'Burger')
        state = self.game.snapshot()
        self.assertEqual(state['strikes'], 3)
        self.assertEqual(state['phase'], 'locked')
        self.assertEqual(self.game.command('reveal')['winners'][0]['points'], 55)

    def test_timed_emoji_hints_and_autopilot_use_every_phase(self):
        self.game.command('configure', {
            'format': 'emogenius', 'mode': 'autopilot', 'seconds': 20,
            'pacing': {'intro': 1, 'reveal': 2, 'scoreboard': 3},
        })
        self.game.command('start')
        self.time += 1
        self.assertTrue(self.game.tick())
        initial = self.game.snapshot()
        self.assertEqual(initial['phase'], 'open')
        self.assertNotIn('category', initial['question'])
        self.time += 10
        self.assertTrue(self.game.tick())
        self.assertEqual(self.game.snapshot()['question']['category'], 'Games')
        self.time += 5
        self.assertTrue(self.game.tick())
        self.assertEqual(self.game.snapshot()['question']['mask'], 'S _ _ _ _ / I _ _ _ _ _ _ _')
        self.game.accept_chat('1', 'Ada', 'space invadrs')
        for seconds, phase in [(5, 'locked'), (1, 'reveal'), (2, 'scoreboard'), (3, 'intro')]:
            self.time += seconds
            self.assertTrue(self.game.tick())
            self.assertEqual(self.game.snapshot()['phase'], phase)

    def test_persistent_leaderboard_and_history_do_not_require_host_database(self):
        self.open('millionaire')
        self.game.accept_chat('1', 'Ada', 'B')
        self.reveal()
        self.game.close()
        self.game = self.new_game()
        self.assertEqual(self.game.snapshot()['leaderboard'][0]['points'], PRIZES[0])
        self.assertEqual(self.game.snapshot()['phase'], 'idle')
        with closing(sqlite3.connect(self.database)) as database:
            self.assertEqual(database.execute('select outcome,guesses from rounds').fetchone(), ('revealed', 1))
            self.assertIsNotNone(database.execute('select closed_ms from matches').fetchone()[0])

    def test_stopped_and_interrupted_rounds_are_recorded_without_awards(self):
        self.open('millionaire')
        self.game.accept_chat('1', 'Ada', 'B')
        self.game.command('stop')
        self.open('millionaire')
        self.game.accept_chat('1', 'Ada', 'B')
        self.game.close()
        with closing(sqlite3.connect(self.database)) as database:
            self.assertEqual(database.execute('SELECT outcome,guesses FROM rounds ORDER BY match_id').fetchall(),
                             [('stopped', 1), ('interrupted', 1)])
            self.assertEqual(database.execute('SELECT count(*) FROM leaderboard').fetchone()[0], 0)
            self.assertEqual(database.execute('SELECT count(*) FROM matches WHERE closed_ms IS NULL').fetchone()[0], 0)

    def test_optional_market_region_survives_offline_seed_updates(self):
        self.game.save_market_offers([{
            'id': 'market-tea', 'language': 'en', 'region': 'CA', 'category': 'groceries',
            'name': 'Yorkshire Tea 80 bags', 'brand': 'Taylors of Harrogate', 'shop': 'Test Grocer',
            'currency': 'CAD', 'price': 619, 'source': 'market:open-prices', 'observed_on': '2026-12-03',
        }])
        language = self.game.catalog()['languages']['en']
        self.assertEqual(language['regions']['CA'], 'CAD')
        self.assertEqual(language['price_categories']['CA'], {'groceries': 1})
        self.assertEqual(language['price_examples']['CA']['groceries']['shop'], 'Test Grocer')
        self.assertEqual(self.game.snapshot()['stats']['products'], 3)
        self.game.close()
        source = gzip.decompress(self.seed.read_bytes())
        self.seed.write_bytes(gzip.compress(source, mtime=0))
        self.game = self.new_game()
        self.assertEqual(self.game.catalog()['languages']['en']['regions']['CA'], 'CAD')
        self.assertEqual(self.game.snapshot()['stats']['products'], 3)

    def test_legacy_generic_prices_retire_without_erasing_history_or_settings(self):
        legacy = self.database.with_name('legacy.db')
        old_schema = SCHEMA.replace(',\n    brand TEXT, shop TEXT, shop_url TEXT, observed_on TEXT', '')
        with closing(sqlite3.connect(legacy)) as database, database:
            database.executescript(old_schema)
            database.executemany('INSERT INTO products VALUES (?,?,?,?,?,?,?,?,?,?,?)', [
                (str(index), 'en', 'GB', 'electronics', 'Camera', '', 'GBP', 10000, '', None, source)
                for index, source in enumerate(('reference', 'market:open-prices', 'market:scryfall',
                                                'market:pokemon-tcg', 'demo:dummyjson'))
            ])
            config = {'format': 'price', 'language': 'en', 'region': 'CA', 'seconds': 45}
            database.execute("INSERT INTO metadata VALUES ('config', ?)", (json.dumps(config),))
            database.execute("INSERT INTO matches VALUES (1, 1, 2, 'price', '{}')")
            database.execute("INSERT INTO rounds VALUES (1, 1, '0', 'revealed', 1, 2, '[]')")
            database.execute("INSERT INTO leaderboard VALUES ('price', 'u', 'Ada', 100, 1)")
        with closing(Game(legacy, self.seed)) as game:
            state = game.snapshot()
            self.assertEqual(state['stats']['products'], 2)
            self.assertEqual(state['config']['region'], 'CA')
            self.assertEqual(state['config']['seconds'], 45)
            self.assertEqual(state['leaderboard'], [{'name': 'Ada', 'points': 100, 'wins': 1}])
            with self.assertRaisesRegex(RuntimeError, 'No branded shop prices'):
                game.command('start')
            self.assertEqual(game.snapshot()['phase'], 'idle')
            game.command('configure', {'region': 'GB'})
            self.assertEqual(game.command('start')['question']['product']['shop'], 'Test Camera Shop')
        with closing(sqlite3.connect(legacy)) as database:
            self.assertEqual(database.execute('SELECT question_id, outcome FROM rounds WHERE match_id=1').fetchone(),
                             ('0', 'revealed'))
            self.assertEqual(database.execute('SELECT shop FROM products ORDER BY id').fetchall(),
                             [('Test Camera Shop',), ('Test Camera Shop',)])

    def test_chat_receipt_must_be_inside_the_answer_window(self):
        self.open('millionaire')
        opened = int(self.time * 1000)
        self.assertFalse(self.game.accept_chat('1', 'Ada', 'B', opened - 1))
        self.assertFalse(self.game.accept_chat('1', 'Ada', 'B', opened + 20_000))
        self.time += 20
        self.assertTrue(self.game.accept_chat('1', 'Ada', 'B', opened + 19_999))
        self.game.command('lock')
        self.assertFalse(self.game.accept_chat('2', 'Sam', 'B', opened + 250))

    def test_guided_timer_locks_without_revealing(self):
        self.open('millionaire', seconds=10)
        self.time += 10
        self.assertTrue(self.game.tick())
        self.time += 180
        self.assertFalse(self.game.tick())
        state = self.game.snapshot()
        self.assertEqual(state['phase'], 'locked')
        self.assertNotIn('answer', state['question'])

    def test_timer_visibility_is_saved_without_changing_the_answer_deadline(self):
        self.assertTrue(self.game.catalog()['config']['show_timer'])
        with self.assertRaisesRegex(ValueError, 'display the answer timer'):
            self.game.command('configure', {'show_timer': 'false'})
        self.game.command('configure', {'show_timer': False, 'seconds': 10})
        self.game.close()
        self.game = self.new_game()
        self.assertFalse(self.game.catalog()['config']['show_timer'])
        state = self.open('millionaire')
        self.assertFalse(state['config']['show_timer'])
        self.assertEqual(state['deadline_ms'], int(self.time * 1000) + 10_000)
        self.time += 10
        self.assertTrue(self.game.tick())
        self.assertEqual(self.game.snapshot()['phase'], 'locked')


@unittest.skipUnless(SEED.is_file(), 'The release seed archive is generated separately.')
class SeedSmokeTest(unittest.TestCase):
    def test_national_rounds_show_up_at_every_difficulty_and_mix_with_general_rounds(self):
        seed = json.loads(gzip.decompress(SEED.read_bytes()))
        national = {row['id'] for row in seed['questions'] if row['national']}
        local_clue_topics = {row['language']: row['category'] for row in seed['questions']
                             if row['national'] and row['format'] == 'jeopardy'}
        with tempfile.TemporaryDirectory() as folder, closing(Game(Path(folder) / 'trivioza.db', SEED)) as game:
            for language in LANGUAGES.keys() - {'en'}:
                for format_id in FORMATS.keys() - {'price'}:
                    for difficulty in ('easy', 'medium', 'hard'):
                        with self.subTest(language=language, format=format_id, difficulty=difficulty):
                            game.command('configure', {'language': language, 'format': format_id,
                                                       'national': True, 'difficulty': difficulty})
                            started = game.command('start')
                            if format_id == 'jeopardy':
                                self.assertIn(local_clue_topics[language], {col['category'] for col in started['board']})
                            else:
                                self.assertIn(game._question['id'], national)
                                game.command('skip')
                                self.assertNotIn(game._question['id'], national)
                            game.command('stop')

    def test_release_catalog_initializes_every_language_and_format(self):
        seed = json.loads(gzip.decompress(SEED.read_bytes()))
        languages = Counter(question['language'] for question in seed['questions'])
        self.assertEqual(set(languages), set(LANGUAGES))
        self.assertGreaterEqual(min(languages.values()), 500)
        self.assertTrue(seed['products'])
        self.assertTrue(all(product.get('brand') and product.get('shop') for product in seed['products']))
        for question in seed['questions']:
            if question['format'] == 'millionaire':
                language = question['language']
                options = {normalize_answer(option, language) for option in question['options']}
                self.assertEqual(len(options), 4, question['id'])
                self.assertIn(normalize_answer(question['answers'][0]['text'], language), options, question['id'])
            elif question['format'] == 'america':
                self.assertIn('___', question['prompt'], question['id'])
            elif question['format'] == 'emogenius':
                self.assertLessEqual(2, len(question['emoji'].split()), question['id'])
                self.assertLessEqual(len(question['emoji'].split()), 6, question['id'])
        with tempfile.TemporaryDirectory() as folder, closing(Game(Path(folder) / 'trivioza.db', SEED)) as game:
            catalog = game.catalog()
            for language in LANGUAGES:
                for format_id in FORMATS:
                    with self.subTest(language=language, format=format_id):
                        if format_id == 'price' and not catalog['languages'][language].get('regions'):
                            continue
                        game.command('configure', {'language': language, 'format': format_id, 'national': False})
                        starting = game.command('start')
                        if format_id == 'jeopardy':
                            self.assertEqual(sum(len(column['cells']) for column in starting['board']), 25)
                            game.command('choose', {'tile': '1-1'})
                        state = game.command('open')
                        self.assertNotIn('answer', state['question'])
                        game.command('lock')
                        self.assertTrue(game.command('reveal')['question']['answer'])
                        game.command('scoreboard')
                        game.command('stop')


if __name__ == '__main__':
    unittest.main()
