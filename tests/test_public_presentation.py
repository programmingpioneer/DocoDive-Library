"""Presentation defaults remain separate from actual account/review data."""
import unittest
from datetime import datetime, timezone
import random
import sqlite3
from types import SimpleNamespace
from unittest.mock import patch
from test_optional_review_backend import Cursor
from test_security_regressions import load_function

try:
    from public_presentation import community_display_count, homepage_review_cards, homepage_recent_reviews
except ImportError:
    community_display_count = homepage_review_cards = None


class PresentationTests(unittest.TestCase):
    def test_counter_adds_only_the_requested_starting_value(self):
        self.assertIsNotNone(community_display_count, 'Display counter is not implemented')
        self.assertEqual(community_display_count(0), 273839)
        self.assertEqual(community_display_count(2), 273841)
        self.assertEqual(community_display_count(-1), 273839)

    def test_empty_reviews_have_explicit_sample_cards_without_mutating_input(self):
        self.assertIsNotNone(homepage_review_cards, 'Review fallback is not implemented')
        reviews = []
        cards = homepage_review_cards(reviews)
        self.assertGreaterEqual(len(cards), 3)
        self.assertTrue(all(card['sample'] for card in cards))
        self.assertTrue(all('Sample' in card['full_name'] for card in cards))
        cards[0]['comment'] = 'changed copy'
        self.assertNotEqual(homepage_review_cards([])[0]['comment'], 'changed copy')
        self.assertEqual(reviews, [])

    def test_actual_reviews_replace_samples(self):
        self.assertIsNotNone(homepage_review_cards, 'Review fallback is not implemented')
        review = dict(username='real_reader', full_name='A Reader', rating=4, comment='Useful book.', avatar='')
        cards = homepage_review_cards([review])
        self.assertEqual(len(cards), 1)
        self.assertFalse(cards[0].get('sample', False))
        self.assertEqual(cards[0]['comment'], 'Useful book.')

    def test_home_aggregate_cache_never_queries_or_stores_reviews(self):
        statements = []
        class Cursor:
            def execute(self, sql, args=()):
                statements.append(sql)
                self.sql = sql
            def fetchone(self):
                if 'SUM(download_count)' in self.sql:
                    return (12,)
                if 'FROM users' in self.sql:
                    return (2,)
                if 'FROM categories' in self.sql:
                    return (4,)
                return (8,)
            def close(self):
                pass
        scope = dict(datetime=datetime, _HOME_STATS_CACHE={'ts': None, 'data': None},
                     mysql=SimpleNamespace(connection=SimpleNamespace(cursor=Cursor)))
        with patch('public_metrics.monthly_active_members', return_value=2):
            result = load_function('get_home_stats', scope)()
        self.assertEqual(result['total_users'], 2)
        self.assertEqual(result['monthly_users'], 2)
        self.assertEqual(result['community_counter'], 273841)
        self.assertFalse({'total_reviews', 'recent_reviews', 'review_cards'} & result.keys())
        self.assertTrue(all(sql.startswith('SELECT') for sql in statements))
        self.assertFalse(any('reviews' in sql for sql in statements))

    def test_featured_book_is_stable_and_read_only(self):
        calls = []
        class Cursor:
            def execute(self, sql, params=()):
                calls.append((sql.strip(), params))
            def fetchone(self):
                return (3,) if calls[-1][0].startswith('SELECT COUNT') else (4, 'Sample book')
            def close(self):
                pass
        pick = load_function('get_book_of_the_day', dict(
            datetime=datetime, timezone=timezone, random=random,
            mysql=SimpleNamespace(connection=SimpleNamespace(cursor=Cursor)),
        ))
        before = random.getstate()
        self.assertEqual(pick(), (4, 'Sample book'))
        self.assertEqual(pick(), (4, 'Sample book'))
        self.assertEqual(calls[1][1], calls[3][1])
        self.assertTrue(all(sql.startswith('SELECT') and 'COALESCE(d.status' in sql for sql, _ in calls))
        self.assertEqual(random.getstate(), before)

    def test_home_review_cards_keep_general_reviews_and_exclude_unpublished_books(self):
        connection = sqlite3.connect(':memory:')
        self.addCleanup(connection.close)
        connection.executescript("""
            CREATE TABLE categories (id INTEGER);
            CREATE TABLE users (id INTEGER, username TEXT, first_name TEXT, last_name TEXT, avatar_url TEXT);
            CREATE TABLE documents (id INTEGER, approved INTEGER, status TEXT, resource_type TEXT, download_count INTEGER);
            CREATE TABLE reviews (id INTEGER, book_id INTEGER, user_id INTEGER, rating INTEGER, comment TEXT, created_at TEXT);
            INSERT INTO users VALUES (1, 'reader', 'Test', 'Reader', NULL);
            INSERT INTO documents VALUES (1, 1, 'approved', 'pdf', 1), (2, 1, 'rejected', 'pdf', 10);
            INSERT INTO reviews VALUES
                (1, NULL, 1, 4, 'General library feedback', '2026-12-02'),
                (2, 1, 1, 5, 'Public book review', '2026-12-02'),
                (3, 2, 1, 5, 'Rejected book review', '2026-12-03'),
                (4, 9, 1, 5, 'Missing book review', '2026-12-03');
        """)
        cursor = Cursor(connection)
        self.addCleanup(cursor.close)
        self.assertEqual([review['comment'] for review in homepage_recent_reviews(cursor)],
                         ['Public book review'])
        connection.execute("UPDATE documents SET approved=0 WHERE id=1")
        connection.commit()
        self.assertEqual([review['comment'] for review in homepage_recent_reviews(cursor)],
                         ['General library feedback'])
        connection.execute("DELETE FROM reviews WHERE id=1")
        connection.commit()
        self.assertEqual(homepage_recent_reviews(cursor), [])


if __name__ == '__main__':
    unittest.main()
