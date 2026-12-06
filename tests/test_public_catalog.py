"""Run public catalog routes against disposable records without app startup."""

import ast
from datetime import datetime, timedelta, timezone
from pathlib import Path
import re
import sqlite3
from types import SimpleNamespace
import unittest

from flask import Flask, abort, jsonify, render_template_string, request, session

from learning_content import (GENERIC_MODULES, IELTS_MODULES, PYTHON_ADVANCED_LESSONS,
                              PYTHON_BEGINNER_LESSONS, PYTHON_INTERMEDIATE_LESSONS)

from test_optional_review_backend import Cursor, Limiter
from test_security_regressions import load_function


class PublicCatalogTests(unittest.TestCase):
    def setUp(self):
        self.database = sqlite3.connect(":memory:")
        self.addCleanup(self.database.close)
        self.database.create_function("LOCATE", 2, lambda part, text: text.find(part) + 1)
        self.database.executescript("""
            CREATE TABLE categories (id INTEGER PRIMARY KEY, level TEXT);
            CREATE TABLE documents (id INTEGER PRIMARY KEY, title TEXT, author TEXT,
                image_url TEXT, telegram_link TEXT, download_count INTEGER, view_count INTEGER,
                slug TEXT, created_at TEXT, category_id INTEGER, approved INTEGER,
                resource_type TEXT, description TEXT);
            CREATE TABLE reviews (book_id INTEGER, rating INTEGER);
            CREATE TABLE users (id INTEGER PRIMARY KEY);
            CREATE TABLE user_feedback (id INTEGER PRIMARY KEY, subject TEXT, message TEXT, like_count INTEGER, created_at TEXT);
            CREATE TABLE favorites (user_id INTEGER, book_id INTEGER);
            CREATE TABLE download_history (user_id INTEGER, book_id INTEGER);
            INSERT INTO categories VALUES (1, 'Python'), (2, 'Data Science'), (3, 'Private');
            INSERT INTO documents VALUES
                (1, 'Working with Python', 'Sample author', NULL, NULL, 2, 3, 'python', '2026-01-01', 1, 1, 'pdf', 'Example'),
                (2, 'Data for readers', 'Sample author', NULL, NULL, 1, 4, 'data', '2026-01-01', 2, 1, NULL, 'Example'),
                (3, 'Private draft', 'Sample author', NULL, NULL, 0, 0, 'draft', '2026-01-02', 3, 0, 'pdf', 'Example'),
                (4, 'External tutorial', 'Sample author', NULL, NULL, 0, 0, 'link', '2026-01-02', 1, 1, 'link', 'Example');
            INSERT INTO reviews VALUES (1, 5), (1, 4);
            INSERT INTO user_feedback VALUES (10, 'Add Python practice', 'A reader suggestion', 2, '2026-01-01');
            INSERT INTO favorites VALUES (10, 1), (20, 2);
            INSERT INTO users VALUES (10), (20);
            ALTER TABLE documents ADD COLUMN language TEXT;
            ALTER TABLE documents ADD COLUMN status TEXT;
            UPDATE documents SET language = 'English' WHERE id IN (1, 4);
            UPDATE documents SET language = 'Urdu' WHERE id IN (2, 3);
            ALTER TABLE reviews ADD COLUMN id INTEGER;
            ALTER TABLE reviews ADD COLUMN user_id INTEGER;
            ALTER TABLE reviews ADD COLUMN comment TEXT;
            ALTER TABLE reviews ADD COLUMN created_at TEXT;
            ALTER TABLE users ADD COLUMN username TEXT;
            ALTER TABLE users ADD COLUMN first_name TEXT;
            ALTER TABLE users ADD COLUMN last_name TEXT;
            ALTER TABLE users ADD COLUMN avatar_url TEXT;
        """)

        app = Flask(__name__)
        app.config.update(TESTING=True, SECRET_KEY="isolated-catalog-fixture")
        root = Path(__file__).resolve().parents[1]
        tree = ast.parse((root / "app.py").read_text(encoding="utf-8-sig"))
        expected = {"_public_book_sort", "_catalog_text_filter", "_catalog_categories", "book_categories", "all_books",
                    "public_search", "search_segments", "learning_hub", "_reader_book_recommendations",
                    "reader_recommendations", "search_suggest", "home"}
        functions = [node for node in tree.body if isinstance(node, ast.FunctionDef)
                     and node.name in expected]
        namespace = dict(app=app, re=re, limiter=Limiter(), PUBLIC_RATELIMIT="60 per minute",
                         datetime=datetime, timedelta=timedelta, timezone=timezone,
                         mysql=SimpleNamespace(connection=SimpleNamespace(cursor=lambda: Cursor(self.database))),
                         ensure_default_categories=lambda: None, abort=abort, request=request, session=session, jsonify=jsonify,
                         GENERIC_MODULES=GENERIC_MODULES, IELTS_MODULES=IELTS_MODULES,
                         PYTHON_BEGINNER_LESSONS=PYTHON_BEGINNER_LESSONS,
                         PYTHON_INTERMEDIATE_LESSONS=PYTHON_INTERMEDIATE_LESSONS,
                         PYTHON_ADVANCED_LESSONS=PYTHON_ADVANCED_LESSONS,
                         get_home_stats=lambda: dict(total_books=2, total_downloads=3, total_users=2,
                             monthly_users=0, total_categories=3, community_counter=2),
                         get_book_of_the_day=lambda: None,
                         studio_content_setting=lambda key: {},
                         slug_to_category_name=lambda slug, cursor: {"python": "Python", "data-science": "Data Science"}.get(slug),
                         category_to_slug=lambda label: label.lower().replace(" ", "-"),
                         render_template=lambda template, **data: jsonify(data))
        exec(compile(ast.Module(body=functions, type_ignores=[]), "public-catalog", "exec"), namespace)
        self.client = app.test_client()

    def test_directory_and_catalog_count_the_same_approved_pdf_records(self):
        directory = self.client.get("/books/categories").get_json()["categories"]
        catalog = self.client.get("/books").get_json()
        self.assertEqual(directory, catalog["all_categories"])
        self.assertEqual({category["level"]: category["count"] for category in directory},
                         {"Python": 1, "Data Science": 1})
        self.assertEqual(catalog["total_books"], 2)
        self.assertEqual([book["id"] for book in catalog["books"]], [2, 1])
        self.assertEqual(catalog["books"][1]["avg_rating"], 4.5)
        self.assertEqual(catalog["books"][1]["rating_count"], 2)
        self.assertEqual(catalog["books"][1]["language"], "English")
        self.assertEqual(sum(category["download_count"] for category in directory), 3)
        self.assertEqual(catalog["registered_accounts"], 2)
        self.assertEqual((catalog["first_result"], catalog["last_result"]), (1, 2))

    def test_category_search_is_case_insensitive_and_treats_wildcards_as_text(self):
        science = self.client.get("/books/categories?q=+SCIENCE+").get_json()
        self.assertEqual([category["slug"] for category in science["categories"]], ["data-science"])
        self.assertEqual(self.client.get("/books/categories?q=%25").get_json()["categories"], [])
        self.assertEqual({item["slug"] for item in science["browse_categories"]}, {"python", "data-science"})
        self.assertEqual(self.client.get("/books/categories?q=" + "a" * 201).status_code, 400)

    def test_learning_hub_uses_published_records_for_rows_and_totals(self):
        self.database.execute("UPDATE documents SET status='rejected' WHERE id=1")
        payload = self.client.get("/learn/python").get_json()
        self.assertEqual(payload["hub_book_total"], 1)
        self.assertEqual(payload["resource_totals"], {"pdf": 0, "link": 1})
        self.assertEqual([book["id"] for book in payload["books"]], [4])
        self.assertNotIn("python", [category["slug"] for category in payload["all_categories"]])
        filtered = self.client.get("/learn/python?format=pdf&page=100").get_json()
        self.assertEqual((filtered["page"], filtered["total_books"], filtered["books"]), (1, 0, []))

    def test_recommendations_exclude_contradictory_status_from_rows_and_signals(self):
        self.database.execute("UPDATE documents SET status='pending' WHERE id=1")
        with self.client.session_transaction() as reader:
            reader["user_id"] = 10
        payload = self.client.get("/recommendations?view=books").get_json()
        self.assertFalse(payload["personalized"])
        self.assertEqual([book["id"] for book in payload["books"]], [2])

    def test_search_and_category_can_be_combined_with_sorting(self):
        catalog = self.client.get("/books?category=python&q=example&sort=rating").get_json()
        self.assertEqual(catalog["total_books"], 1)
        self.assertEqual(catalog["books"][0]["id"], 1)
        self.assertEqual(self.client.get("/books?sort=unknown").get_json()["sort"], "latest")

    def test_language_and_rating_filters_apply_to_the_result_count_and_rows(self):
        selected = self.client.get("/books?language=English&min_rating=4").get_json()
        self.assertEqual(selected["languages"], ["English", "Urdu"])
        self.assertEqual(selected["total_books"], 1)
        self.assertEqual([book["id"] for book in selected["books"]], [1])
        self.assertEqual(self.client.get("/books?language=Urdu&min_rating=1").get_json()["books"], [])

    def test_new_arrivals_apply_the_recent_window_to_search_and_pagination(self):
        self.database.execute("UPDATE documents SET created_at = date('now') WHERE id IN (1, 3, 4)")
        self.database.execute("UPDATE documents SET created_at = date('now', '-30 days') WHERE id = 2")
        catalog = self.client.get("/books?collection=new&q=sample&page=9").get_json()
        self.assertTrue(catalog["is_recent_collection"])
        self.assertEqual(catalog["total_books"], 1)
        self.assertEqual(catalog["page"], 1)
        self.assertEqual([book["id"] for book in catalog["books"]], [1])

    def test_new_arrivals_share_utc_boundaries_across_rows_counts_and_filter_choices(self):
        today = datetime.now(timezone.utc).date()
        oldest = today - timedelta(days=29)
        self.database.executemany("UPDATE documents SET created_at = ? WHERE id = ?", [
            (f"{oldest} 00:00:00", 1),
            (f"{oldest - timedelta(days=1)} 23:59:59", 2),
            (f"{today} 23:59:59", 3),  # Pending PDF
            (f"{today} 23:59:59", 4),  # Approved non-PDF
        ])
        self.database.executemany("INSERT INTO documents VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,NULL)", [
            (5, "Today's upload", "Sample author", None, None, 0, 0, "today", f"{today} 23:59:59", 1, 1, "pdf", "Example", "English"),
            (6, "Future upload", "Sample author", None, None, 0, 0, "future", f"{today + timedelta(days=1)} 00:00:00", 2, 1, "pdf", "Example", "Arabic"),
        ])
        arrivals = self.client.get("/books?collection=new").get_json()
        self.assertEqual([book["id"] for book in arrivals["books"]], [5, 1])
        self.assertEqual(arrivals["total_books"], 2)
        self.assertEqual([(item["slug"], item["count"]) for item in arrivals["all_categories"]], [("python", 2)])
        self.assertEqual(arrivals["languages"], ["English"])
        self.assertEqual(self.client.get("/books?collection=new&language=Arabic").get_json()["total_books"], 0)
        self.assertEqual(self.client.get("/books").get_json()["total_books"], 4)

    def test_new_arrivals_pagination_keeps_a_stable_order_for_equal_upload_dates(self):
        today = datetime.now(timezone.utc).date().isoformat()
        self.database.executemany("INSERT INTO documents VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,NULL)", [
            (book_id, "Pagination fixture", "Sample author", None, None, 0, 0, str(book_id), today, 1, 1, "pdf", "Example", "English")
            for book_id in range(10, 35)
        ])
        url = "/books?collection=new&q=pagination&category=python&language=English&sort=downloads&view=list"
        first = self.client.get(url).get_json()
        second = self.client.get(url + "&page=2").get_json()
        self.assertEqual([book["id"] for book in first["books"]], list(range(34, 10, -1)))
        self.assertEqual([book["id"] for book in second["books"]], [10])
        self.assertEqual((second["first_result"], second["last_result"], second["total_books"]), (25, 25, 25))

    def test_home_shelves_use_published_pdfs_with_real_review_counts(self):
        self.database.execute("UPDATE documents SET created_at = date('now') WHERE id IN (1, 3, 4)")
        self.database.execute("UPDATE documents SET created_at = date('now', '-30 days') WHERE id = 2")
        home = self.client.get("/").get_json()
        self.assertEqual([book["id"] for book in home["new_arrivals"]], [1])
        self.assertEqual(home["new_arrivals"][0]["rating_count"], 2)
        recommended = home["recommended_books"]
        self.assertEqual([book["id"] for book in recommended], [1, 2])
        self.assertEqual(recommended[0]["description"], "Example")
        self.assertEqual(recommended[0]["rating_count"], 2)
        self.assertEqual(self.client.get("/?search_query=Python").get_json()["new_arrivals"], [])

    def test_home_shelves_counts_and_suggestions_exclude_contradictory_approval_flags(self):
        self.database.execute(
            "UPDATE documents SET approved=1, status='rejected', created_at=date('now') WHERE id=3"
        )
        home = self.client.get("/").get_json()
        self.assertEqual({book["id"] for book in home["pdfs"]}, {1, 2})
        self.assertEqual({book["id"] for book in home["recommended_books"]}, {1, 2})
        self.assertEqual(home["new_arrivals"], [])
        self.assertEqual({row["level"]: row["count"] for row in home["categories"]}["Private"], 0)
        self.assertEqual(self.client.get("/?search_query=Private").get_json()["pdfs"], [])
        self.assertEqual(self.client.get("/api/search/suggest?q=Private").get_json(), [])
        self.assertEqual(self.client.get("/api/search/suggest?q=Python").get_json()[0]["id"], 1)

    def test_home_quote_uses_current_visibility_even_with_aggregate_stats_available(self):
        self.database.execute("UPDATE users SET username='reader' WHERE id=10")
        self.database.execute("""
            INSERT INTO reviews (id, user_id, book_id, rating, comment, created_at)
            VALUES (1, 10, 1, 4, 'Book feedback', '2026-11-16'),
                   (2, 10, NULL, 5, 'General feedback', '2026-11-15')
        """)
        self.database.commit()
        self.assertEqual(self.client.get("/").get_json()["recent_reviews"][0]["comment"], "Book feedback")
        self.assertEqual(self.client.get("/?search_query=Python").get_json()["recent_reviews"], [])
        self.database.execute("UPDATE documents SET status='rejected' WHERE id=1")
        self.database.commit()
        self.assertEqual(self.client.get("/").get_json()["recent_reviews"][0]["comment"], "General feedback")
        self.database.execute("DELETE FROM reviews WHERE id=2")
        self.database.commit()
        self.assertEqual(self.client.get("/").get_json()["recent_reviews"], [])

    def test_search_uses_public_domains_and_respects_the_selected_type(self):
        result = self.client.get("/search?q=Python").get_json()
        self.assertEqual([book[0] for book in result["books"]], [1])
        self.assertEqual(result["subjects"], [["python", "Python"]])
        self.assertEqual([idea[0] for idea in result["suggestions"]], [10])
        books = self.client.get("/search?q=Python&type=books").get_json()
        self.assertEqual(books["subjects"], [])
        self.assertEqual(books["suggestions"], [])
        self.assertEqual(books["books"], result["books"])

    def test_search_reports_actual_counts_and_applies_book_refinements(self):
        mixed = self.client.get('/search?q=Python').get_json()
        self.assertEqual(mixed['result_counts'], {'books': 1, 'learning': 1, 'community': 1})
        self.assertEqual(mixed['books'][0][7:10], [4.5, 2, 2])
        refined = self.client.get('/search?q=example&type=books&category=data-science&sort=rating').get_json()
        self.assertEqual(refined['book_category'], 'data-science')
        self.assertEqual(refined['book_sort'], 'rating')
        self.assertEqual([book[0] for book in refined['books']], [2])
        self.assertEqual(refined['result_counts'], {'books': 1})
        self.assertEqual(self.client.get('/search?q=Python&sort=unknown').get_json()['book_sort'], 'latest')

    def test_global_search_uses_literal_unicode_terms_and_validates_inputs(self):
        self.database.execute("UPDATE documents SET title = 'Café HTML 100%_!' WHERE id = 1")
        self.assertEqual(self.client.get('/search?q=++Café+++HTML++').get_json()['q'], 'Café HTML')
        for query, expected in [("Café HTML", [1]), ("%_!", [1]), ("_%", []), ("' OR 1=1", [])]:
            response = self.client.get('/search', query_string={"q": query, "type": "books"}).get_json()
            self.assertEqual([row[0] for row in response['books']], expected)
        self.assertEqual(self.client.get('/search?q=+%09+').get_json()['result_counts'], {})
        self.assertEqual(self.client.get('/search?q=' + 'x' * 201).status_code, 400)
        self.assertEqual(self.client.get('/search?q=HTML&language=' + 'x' * 51).status_code, 400)

    def test_global_search_refinements_only_use_visible_documents(self):
        self.database.execute("UPDATE documents SET approved=1, status='pending', language='Arabic', title='Private Python' WHERE id=3")
        self.database.execute("UPDATE documents SET status='rejected', language='French', title='Rejected Python' WHERE id=2")
        result = self.client.get('/search?q=Python&type=books&category=python&language=English&sort=rating').get_json()
        self.assertEqual([row[0] for row in result['books']], [1])
        self.assertEqual(result['languages'], ['English'])
        self.assertEqual([(row['slug'], row['count']) for row in result['categories']], [('python', 1)])
        self.assertEqual(result['result_counts'], {'books': 1})
        self.assertEqual(self.client.get('/search?q=Python&language=Arabic').get_json()['result_counts']['books'], 0)

    def test_global_search_pages_preserve_counts_and_deterministic_order(self):
        self.database.executemany("INSERT INTO documents VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,NULL)", [
            (i, f'Parser guide {i}', 'Sample author', None, None, 0, 0, str(i), '2026-01-01', 1, 1, 'pdf', '', 'English')
            for i in range(20, 37)
        ])
        self.database.executemany("INSERT INTO user_feedback VALUES (?,?,?,?,?)", [
            (i, f'Parser suggestion {i}', 'A public idea', 0, '2026-01-01') for i in range(20, 37)
        ])
        all_results = self.client.get('/search?q=parser&page=2').get_json()
        self.assertEqual((len(all_results['books']), len(all_results['suggestions']), all_results['page']), (5, 5, 1))
        for domain, field in [('books', 'books'), ('community', 'suggestions')]:
            with self.subTest(domain=domain):
                url = f'/search?q=parser&type={domain}'
                first = self.client.get(url).get_json()
                second = self.client.get(url + '&page=99999999999999999999').get_json()
                self.assertEqual([row[0] for row in first[field]], list(range(36, 21, -1)))
                self.assertEqual([row[0] for row in second[field]], [21, 20])
                self.assertEqual((second['page'], second['total_pages'], second['result_offset']), (2, 2, 15))
                self.assertEqual(second['result_counts'], {domain: 17})

    def test_search_highlighting_escapes_both_matches_and_surrounding_text(self):
        with self.client.application.app_context():
            result = render_template_string(
                "{% for part in title|search_segments(q) %}{% if loop.index is even %}<mark>{{ part }}</mark>{% else %}{{ part }}{% endif %}{% endfor %}",
                title='<script>HTML[1]</script>', q='html[1]',
            )
        self.assertEqual(result, '&lt;script&gt;<mark>HTML[1]</mark>&lt;/script&gt;')

    def test_catalog_bookmarks_only_include_the_signed_in_readers_books(self):
        self.assertTrue(all(not book['is_favorite'] for book in self.client.get('/books').get_json()['books']))
        with self.client.session_transaction() as reader:
            reader['user_id'] = 20
        books = self.client.get('/books').get_json()['books']
        self.assertEqual([book['id'] for book in books if book['is_favorite']], [2])

    def test_catalog_saves_are_idempotent_and_require_a_published_record(self):
        self.database.execute('INSERT INTO users (id) VALUES (30)')
        self.database.commit()
        awards = []
        connection = SimpleNamespace(cursor=lambda: Cursor(self.database), commit=self.database.commit,
                                     rollback=self.database.rollback, start_transaction=lambda: self.database.execute('BEGIN'))
        view = load_function('toggle_favorite', dict(session=session, request=request, jsonify=jsonify,
                             mysql=SimpleNamespace(connection=connection), award_points=lambda *args, **kw: awards.append(args)))
        self.client.application.add_url_rule('/user/favorite/<int:book_id>', view_func=view, methods=['POST'])
        self.assertEqual(self.client.post('/user/favorite/1', data={'favorite': 'true'}).status_code, 401)
        with self.client.session_transaction() as reader:
            reader['user_id'] = 30
        self.assertEqual(self.client.post('/user/favorite/3', data={'favorite': 'true'}).status_code, 404)
        for _ in range(2):
            self.assertTrue(self.client.post('/user/favorite/1', data={'favorite': 'true'}).get_json()['favorite'])
        self.assertEqual(awards, [(30, 1, 1)])
        self.assertFalse(self.client.post('/user/favorite/1', data={'favorite': 'false'}).get_json()['favorite'])
        self.assertTrue(self.client.post('/user/favorite/1').get_json()['favorite'])
        self.assertEqual(self.database.execute('SELECT user_id FROM favorites WHERE book_id=1 ORDER BY user_id').fetchall(), [(10,), (30,)])

    def test_recommendations_use_the_current_reader_and_exclude_unpublished_books(self):
        guest = self.client.get("/recommendations?view=books").get_json()
        self.assertFalse(guest["personalized"])
        self.assertEqual([book["id"] for book in guest["books"]], [1, 2])
        with self.client.session_transaction() as reader:
            reader["user_id"] = 20
        personalized = self.client.get("/recommendations?view=books").get_json()
        self.assertTrue(personalized["personalized"])
        self.assertEqual([book["id"] for book in personalized["books"]], [2])
        self.assertEqual(personalized["lesson_ids"], {})
        learning = self.client.get("/recommendations?view=learning").get_json()
        self.assertEqual(learning["books"], [])
        self.assertEqual(learning["lesson_ids"], {
            "beginner": [lesson["id"] for lesson in PYTHON_BEGINNER_LESSONS],
            "intermediate": [lesson["id"] for lesson in PYTHON_INTERMEDIATE_LESSONS],
            "advanced": [lesson["id"] for lesson in PYTHON_ADVANCED_LESSONS],
        })

    def test_learning_category_reuses_catalog_sorting_and_keeps_its_previous_default(self):
        default = self.client.get("/learn/python").get_json()
        self.assertEqual(default["sort"], "downloads")
        latest = self.client.get("/learn/python?sort=latest").get_json()
        self.assertEqual(latest["sort"], "latest")
        self.assertEqual([book["id"] for book in latest["books"]], [4, 1])

    def test_learning_category_refines_only_its_public_resources(self):
        pdfs = self.client.get('/learn/python?format=pdf&min_rating=4').get_json()
        self.assertEqual([book['id'] for book in pdfs['books']], [1])
        self.assertEqual(pdfs['resource_totals'], {'pdf': 1, 'link': 1})
        self.assertEqual((pdfs['hub_book_total'], pdfs['total_books']), (2, 1))
        links = self.client.get('/learn/python?format=link').get_json()
        self.assertEqual([book['id'] for book in links['books']], [4])
        self.assertEqual(self.client.get('/learn/python?min_rating=5').get_json()['books'], [])
