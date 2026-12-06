"""Execute the real preview read functions against isolated cursor boundaries."""
from types import SimpleNamespace
import unittest
from flask import Flask, jsonify
from test_security_regressions import load_function


class PreviewReviewsTests(unittest.TestCase):
    def test_only_approved_books_are_read_and_latest_three_are_bounded(self):
        for approved in (True, False):
            with self.subTest(approved=approved):
                statements=[]
                class Cursor:
                    closed=False
                    def execute(self, sql, args): statements.append((sql,args))
                    def fetchone(self): return (17,) if approved else None
                    def fetchall(self): return [('Reader',5,'Helpful',None,22)]
                    def close(self): self.closed=True
                cursor=Cursor()
                reviews=load_function('_preview_reviews',{})
                view=load_function('api_book_preview_reviews',dict(
                    mysql=SimpleNamespace(connection=SimpleNamespace(cursor=lambda:cursor)),
                    jsonify=jsonify,_preview_reviews=reviews))
                app=Flask(__name__)
                with app.test_request_context():
                    result=view(17)
                self.assertTrue(cursor.closed)
                self.assertIn('approved=1',statements[0][0])
                if approved:
                    self.assertEqual(len(result.json['reviews']),1)
                    self.assertIn('r.created_at DESC,r.id DESC LIMIT 3', statements[1][0])
                else:
                    self.assertEqual(result[1],404)
                    self.assertEqual(len(statements),1)
                self.assertTrue(all(sql.lstrip().startswith('SELECT') for sql,_ in statements))

    def test_cursor_closes_on_failure_without_empty_success(self):
        class Cursor:
            closed=False
            def execute(self,*args): raise OSError('fixture database unavailable')
            def close(self): self.closed=True
        cursor=Cursor()
        view=load_function('api_book_preview_reviews',dict(mysql=SimpleNamespace(connection=SimpleNamespace(cursor=lambda:cursor))))
        with self.assertRaises(OSError): view(17)
        self.assertTrue(cursor.closed)


if __name__=='__main__': unittest.main()
