"""Related selections use real filter and ranking SQL with disposable rows."""

import sqlite3
import unittest

from book_catalogue import related_pdf_books
from test_account_services import Cursor


class RelatedBooksTests(unittest.TestCase):
    def test_only_deliverable_approved_books_are_ranked_using_catalogue_signals(self):
        db = sqlite3.connect(':memory:')
        self.addCleanup(db.close)
        db.executescript('''
            CREATE TABLE categories(id INTEGER PRIMARY KEY, level TEXT);
            INSERT INTO categories VALUES (1,'Programming'),(2,'Design');
            CREATE TABLE documents(id INTEGER PRIMARY KEY,title TEXT,author TEXT,language TEXT,
                category_id INT, image_url TEXT, telegram_link TEXT, download_count INT,view_count INT,
                slug TEXT,approved INT,status TEXT,resource_type TEXT);
            CREATE TABLE reviews(book_id INT, rating INT);
            INSERT INTO reviews VALUES(3,5),(3,4);
        ''')
        for book, author, language, downloads, category, approved, status, path in (
                (1, 'Same author', 'en', 90, 1, 1, 'approved', 'current.pdf'),
                (2, 'Different author', 'en', 8, 1, 1, 'approved', 'same-language.pdf'),
                (3, 'Same author', 'fr', 6, 1, 1, 'approved', 'same-author.pdf'),
                (4, 'Same author', 'en', 45, 1, 0, 'pending', 'private.pdf'),
                (5, 'Same author', 'en', 41, 1, 1, 'rejected', 'rejected.pdf'),
                (6, 'Same author', 'en', 41, 1, 1, 'approved', 'invalid'),
                (7, 'Same author', 'en', 41, 2, 1, 'approved', 'other-category.pdf'),
                (8, 'Same author', 'en', 42, 1, 1, 'approved', None),
                (9, 'Same author', 'en', 95, 1, 1, 'pending', 'conflicting.pdf')):
            db.execute('INSERT INTO documents VALUES(?,?,?,?,?,NULL,?,?,0,?,?,?,\'pdf\')',
                       (book, f'Fixture book {book}', author, language, category, path,
                        downloads, f'book-{book}', approved, status))
        cursor = Cursor(db)
        try:
            books = related_pdf_books(cursor, 1, 1, 'Same author', 'en', lambda value: value.endswith('.pdf'))
        finally:
            cursor.close()
        self.assertEqual([book['id'] for book in books], [3, 2])
        self.assertEqual(books[0]['avg_rating'], 4.5)
        self.assertEqual(books[0]['rating_count'], 2)
        self.assertEqual(books[1]['rating_count'], 0)
        self.assertNotIn('link', books[0])
