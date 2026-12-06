"""Exercise the real upload route with synthetic PDF bytes and fake storage/DB."""
import io
import types
import unittest
from base64 import b64decode
from contextlib import nullcontext
import fitz
from PIL import Image
from flask import Flask, request, session, jsonify, redirect, url_for, flash
from test_security_regressions import load_function
from document_intelligence import build_description


def sample_pdf():
    with fitz.open() as pdf:
        page=pdf.new_page();page.insert_text((50,70),'CI/CD with Docker',fontsize=26)
        page.insert_text((50,120),'Build reproducible deployment pipelines with Docker containers.')
        pdf.set_metadata({'title':'CI/CD with Docker','author':'Sample Writer'})
        return pdf.tobytes()


def sample_cover(image_format="PNG"):
    output = io.BytesIO()
    with Image.new("RGB", (32, 24), "blue") as image:
        image.save(output, format=image_format)
    output.seek(0)
    return output


class UploadIntelligenceRouteTests(unittest.TestCase):
    def setUp(self):
        self.calls=[];self.objects=[]
        self.allowed_categories={'Mathematics','Custom SQL tutorials'}
        def one():
            sql,args=self.calls[-1]
            if 'FROM document_pdf_metadata' in sql:
                return None
            if 'SELECT level FROM categories WHERE' in sql:
                return (args[0],) if args[0] in self.allowed_categories else None
            return (1,)
        cursor=types.SimpleNamespace(execute=lambda sql,args=():self.calls.append((sql,args)),fetchone=one,close=lambda:None,lastrowid=4)
        db=types.SimpleNamespace(connection=types.SimpleNamespace(cursor=lambda:cursor,commit=lambda:None))
        self.app=Flask(__name__);self.app.config.update(TESTING=True,SECRET_KEY='synthetic',ADMIN_NOTIFICATION_EMAIL='admin@example.test')
        self.app.extensions['account_store']=types.SimpleNamespace(transaction=lambda: nullcontext(cursor))
        def store(payload,key,content_type):
            self.objects.append((key,payload.read() if hasattr(payload, 'read') else payload,content_type));return key
        namespace=dict(app=self.app,request=request,session=session,jsonify=jsonify,redirect=redirect,url_for=url_for,flash=flash,mysql=db,
            allowed_file=lambda name:name.endswith('.pdf'),is_valid_pdf=lambda payload:payload.startswith(b'%PDF-'),
            clean_professional_name=lambda title:'storage-name',is_duplicate=lambda *args:False,
            allowed_image_file=lambda name:name.endswith('.png'),is_valid_image=lambda data:True,
            compress_image=load_function('compress_image',dict(Image=Image,io=io)),generate_r2_key=lambda folder,name,ext:folder+'/'+name+ext,
            upload_book_asset=store,delete_from_r2=lambda key:None,unique_slug=lambda *args:'ci-cd-with-docker',slugify=lambda title:'ci-cd-with-docker',
            generate_description=build_description,
            award_points=lambda *args,**kw:None,make_upload_notification_email=lambda *args:'sample',send_email_notification=lambda *a,**kw:True)
        self.app.add_url_rule('/user/upload',view_func=load_function('user_upload',namespace),methods=['POST'])
        self.app.add_url_rule('/book-cover/<int:book_id>/<filename>', 'book_cover', lambda **kwargs: '')
        self.client=self.app.test_client()
        with self.client.session_transaction() as state:state['user_id']=7

    def post(self,pdf=None,**fields):
        return self.client.post('/user/upload',data=dict(pdf_file=(io.BytesIO(pdf or sample_pdf()),'scan_001.pdf'),**fields),headers={'X-Requested-With':'XMLHttpRequest'})

    def test_detected_title_description_and_real_zero_counters_are_persisted(self):
        pdf = sample_pdf()
        result=self.post(pdf);self.assertEqual(result.status_code,200)
        sql,row=next((sql,args) for sql,args in self.calls if 'INSERT INTO documents' in sql)
        self.assertEqual(row[1],'CI/CD with Docker');self.assertIn(",0,0,'pending'",sql)
        self.assertIn('Docker',row[4]);self.assertEqual(len(self.objects),2)
        self.assertEqual(self.objects[0][1], pdf)
        self.assertEqual(row[2],'private/uploads/storage-name.pdf')
        self.assertIn(('/book-cover/4/storage-name.png',4),[args for _,args in self.calls])
        self.assertEqual(self.objects[1][2],'image/png');self.assertTrue(self.objects[1][1].startswith(b'\x89PNG'))

    def test_manual_category_and_cover_remain_authoritative_with_correct_jpeg_type(self):
        result=self.post(category='Mathematics',cover_image=(sample_cover(),'cover.png'))
        self.assertEqual(result.status_code,200)
        category=next(args for sql,args in self.calls if 'SELECT id FROM categories' in sql)
        self.assertEqual(category,('Mathematics',));self.assertTrue(self.objects[1][0].endswith('.jpg'))
        self.assertEqual(self.objects[1][2],'image/jpeg')
        self.assertTrue(self.objects[1][1].startswith(b'\xff\xd8'))

    def test_unsupported_or_unreadable_cover_is_rejected_without_storage_writes(self):
        for cover in (sample_cover("TIFF"), io.BytesIO(b"\x89PNG\r\n\x1a\n")):
            with self.subTest(cover=cover):
                response = self.post(cover_image=(cover, "cover.png"))
                self.assertEqual(response.status_code, 400)
                self.assertIn("cover image could not be read", response.get_json()["error"])
                self.assertFalse(self.objects)
                self.assertFalse(any("INSERT INTO documents" in sql for sql, _ in self.calls))

    def test_unreadable_cover_returns_to_native_upload_form_with_feedback(self):
        response = self.client.post('/user/upload', data={
            'pdf_file': (io.BytesIO(sample_pdf()), 'book.pdf'),
            'cover_image': (io.BytesIO(b"\x89PNG\r\n\x1a\n"), 'cover.png'),
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(response.headers['Location'].endswith('/user/upload'))
        with self.client.session_transaction() as state:
            self.assertIn(('danger', 'The cover image could not be read. Choose a different image.'),
                          state['_flashes'])
        self.assertFalse(self.objects)

    def test_reader_submission_stores_metadata_and_uses_unknown_language(self):
        self.app.config["BOOK_PDF_METADATA_ENABLED"] = True
        payload = sample_pdf()
        self.assertEqual(self.post(payload).status_code, 200)
        _, row = next((sql, args) for sql, args in self.calls if "INSERT INTO documents" in sql)
        self.assertEqual(row[5], "")
        _, metadata = next((sql, args) for sql, args in self.calls if "INSERT INTO document_pdf_metadata" in sql)
        self.assertEqual(metadata[3:5], (1, len(payload)))

    def test_encrypted_document_is_rejected_before_db_or_storage(self):
        with fitz.open(stream=sample_pdf(),filetype='pdf') as pdf:
            encrypted=pdf.tobytes(encryption=fitz.PDF_ENCRYPT_AES_256,owner_pw='fixture-owner',user_pw='fixture-only')
        result=self.post(encrypted);self.assertEqual(result.status_code,400)
        self.assertEqual(self.calls,[]);self.assertEqual(self.objects,[])

    def test_invalid_manual_cover_cannot_leave_a_pdf_object(self):
        result=self.post(cover_image=(io.BytesIO(b'not image'),'cover.exe'))
        self.assertEqual(result.status_code,400);self.assertEqual(self.objects,[])

    def test_existing_custom_category_is_preserved(self):
        result=self.post(category='Custom SQL tutorials');self.assertEqual(result.status_code,200)
        selected=next(args for sql,args in self.calls if 'SELECT id FROM categories' in sql)
        self.assertEqual(selected,('Custom SQL tutorials',))

    def test_category_not_offered_by_database_is_rejected_before_storage(self):
        result=self.post(category='Unlisted category');self.assertEqual(result.status_code,400)
        self.assertEqual(self.objects,[])


class StudioUploadIntelligenceTests(unittest.TestCase):
    def setUp(self):
        from admin.admin_routes import register_admin
        from test_admin_studio import StudioTests
        from contextlib import nullcontext
        from unittest.mock import Mock

        fixture = StudioTests()
        fixture.setUp()
        self.app = Flask(__name__)
        self.app.secret_key = 'fixture-studio-upload'
        self.app.before_request(fixture.app.before_request_funcs[None][0])
        self.app.extensions['studio_auth'] = fixture.app.extensions['studio_auth']
        self.calls = []
        self.assets = Mock(side_effect=lambda data, key, **kwargs: key)
        self.cleanup = Mock(return_value=True)
        cursor = types.SimpleNamespace(
            execute=lambda sql, args=(): self.calls.append((sql, args)),
            fetchall=lambda: [('DevOps',), ('Others',)], fetchone=lambda: (3,),
            close=lambda: None, lastrowid=4)
        db = types.SimpleNamespace(connection=types.SimpleNamespace(cursor=lambda: cursor))
        def query(sql, args=(), one=False):
            if 'FROM support_workflow_events' in sql:
                return None
            if 'SELECT level FROM categories WHERE' in sql:
                return ('DevOps',) if args == ('DevOps',) else None
            return ('DevOps',) if one else [('DevOps',), ('Others',)]
        self.app.extensions['account_store'] = types.SimpleNamespace(query=query, transaction=lambda: nullcontext(cursor))
        fixture.db.cursor = lambda: cursor
        def one():
            if 'FROM support_workflow_events' in self.calls[-1][0]:
                return None
            if 'FROM users WHERE id' in self.calls[-1][0]:
                return (1, 'owner', 'owner@example.test', 1)
            if 'SELECT level FROM categories WHERE' in self.calls[-1][0]:
                return ('DevOps',) if self.calls[-1][1] == ('DevOps',) else None
            return (3,)
        cursor.fetchone = one
        services = dict(fixture.svc, mysql=db, allowed_file=lambda name:name.endswith('.pdf'),
                        is_valid_pdf=lambda value:value.startswith(b'%PDF-'),
                        upload_book_asset=self.assets, delete_from_r2=self.cleanup,
                        is_duplicate=lambda *args, **kwargs:False,
                        generate_r2_key=lambda folder,name,ext:'docodive/'+folder+'/'+name+ext,
                        clean_professional_name=lambda name:'fixture', unique_slug=lambda *args:'ci-cd',
                        slugify=lambda name:'ci-cd',generate_description=build_description)
        register_admin(self.app, services)
        self.app.add_url_rule('/book-cover/<int:book_id>/<filename>', 'book_cover', lambda **kwargs:'')
        self.client = self.app.test_client()
        with self.client.session_transaction() as state:
            state.update(studio_user_id=1,studio_token='test-session',_csrf_token='fixture-upload')

    def post(self, suffix='', contents=None, **fields):
        return self.client.post('/admin-studio/upload'+suffix,
            data=dict(fields,pdf_file=(io.BytesIO(contents if contents is not None else sample_pdf()),'scan_001.pdf')),
            headers={'X-CSRF-Token':'fixture-upload'})

    def test_preview_and_submission_share_the_reader_analyzer_and_cover(self):
        from document_intelligence import analyze_pdf
        payload = sample_pdf()
        expected = analyze_pdf(payload,'scan_001.pdf',include_cover=True)
        response = self.post('/inspect',payload)
        self.assertEqual(response.status_code,200)
        self.assertIn('no-store',response.headers['Cache-Control'])
        preview = response.json
        self.assertEqual((preview['title'],preview['author'],preview['category'],preview['description']),
                         (expected.title,expected.author,expected.category,expected.description))
        self.assertEqual(b64decode(preview['cover_png']),expected.cover_bytes)
        self.assets.assert_not_called()
        result = self.post('',payload,rights_confirmed='1',title='Edited title',category=preview['category'])
        self.assertEqual(result.status_code,200)
        self.assertEqual(result.json['status'],'pending')
        stored = next(args for sql,args in self.calls if 'INSERT INTO documents' in sql)
        self.assertEqual(stored[1],'Edited title')
        self.assertEqual(stored[3],expected.author)
        self.assertEqual(self.assets.call_args_list[1].args[0],expected.cover_bytes)

    def test_unreliable_author_is_empty_and_preview_has_separate_limit(self):
        with fitz.open(stream=sample_pdf(),filetype='pdf') as pdf:
            pdf.set_metadata({'title':'Python for readers','author':'Unknown'})
            response = self.post('/inspect',pdf.tobytes())
        self.assertEqual(response.status_code,200)
        self.assertEqual(response.json['author'],'')
        self.assertFalse(response.json['category_suggested'])
        self.assertEqual(response.json['category'],'Others')
        self.assertEqual(self.post('/inspect',b'0'*(20*1024*1024+1)).status_code,413)
        self.assets.assert_not_called()

    def test_missing_rights_or_unsupported_category_cannot_write_objects(self):
        self.assertEqual(self.post().status_code,400)
        self.assertEqual(self.post(rights_confirmed='1',category='Unlisted').status_code,400)
        self.assets.assert_not_called()

    def real_store(self):
        from datetime import datetime
        from account_store import Store
        from test_account_services import Cursor, DB

        class UploadCursor(Cursor):
            @property
            def lastrowid(self):
                return self.raw.lastrowid

        database = DB()
        database.cursor = lambda: UploadCursor(database.raw)
        self.addCleanup(database.raw.close)
        database.raw.create_function('UTC_TIMESTAMP', 1, lambda _: datetime.now().isoformat(' '))
        database.raw.create_function('UTC_TIMESTAMP', 0, lambda: datetime.now().isoformat(' '))
        database.raw.executescript("CREATE TABLE categories (id INTEGER PRIMARY KEY, level TEXT);"
                                   "INSERT INTO categories VALUES (3,'DevOps'),(5,'Others');")
        for field in ('category_id', 'title', 'telegram_link', 'author', 'description', 'image_url', 'language',
                      'slug', 'approved', 'approved_at', 'created_at', 'resource_type', 'download_count', 'view_count', 'status'):
            database.raw.execute('ALTER TABLE documents ADD COLUMN ' + field)
        self.app.extensions['account_store'] = Store(database)
        return database

    def test_repeat_submission_returns_existing_book_without_writing_objects(self):
        database = self.real_store()
        fields = dict(rights_confirmed='1', submission_id='a' * 32)
        payload = sample_pdf()
        first = self.post(contents=payload, **fields)
        second = self.post(contents=payload, **fields)
        self.assertEqual((first.status_code, second.status_code), (200, 200))
        self.assertEqual(first.json['review_url'], second.json['review_url'])
        self.assertEqual(self.assets.call_count, 2)
        self.assertEqual(database.raw.execute('SELECT approved,status FROM documents').fetchall(), [(0, 'pending')])
        self.assertEqual(self.post(contents=payload, title='Other details', **fields).status_code, 409)
        self.assertEqual(self.assets.call_count, 2)
        self.cleanup.assert_not_called()

    def test_precommit_failure_cleans_candidates_and_leaves_no_receipt(self):
        from test_book_pdf_metadata import local_schema

        database = self.real_store()
        local_schema(database.raw)
        self.app.config["BOOK_PDF_METADATA_ENABLED"] = True
        database.raw.execute("CREATE TRIGGER fail_receipt BEFORE INSERT ON support_workflow_events "
                             "BEGIN SELECT RAISE(ABORT,'fixture receipt unavailable'); END")
        self.assertEqual(self.post(rights_confirmed='1', submission_id='b' * 32).status_code, 503)
        self.assertEqual(database.raw.execute('SELECT COUNT(*) FROM documents').fetchone(), (0,))
        self.assertEqual(database.raw.execute('SELECT COUNT(*) FROM document_pdf_metadata').fetchone(), (0,))
        self.assertEqual(self.cleanup.call_count, 2)

    def test_acknowledgement_failure_preserves_committed_pdf_and_returns_receipt(self):
        from unittest.mock import patch
        from mysql.connector.errors import OperationalError
        database = self.real_store()
        commit = database.commit

        def commit_then_disconnect():
            commit()
            raise OperationalError('fixture acknowledgement lost')

        with patch.object(database, 'commit', side_effect=commit_then_disconnect):
            response = self.post(rights_confirmed='1', submission_id='c' * 32)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json['status'], 'pending')
        self.assertEqual(database.raw.execute('SELECT COUNT(*) FROM documents').fetchone(), (1,))
        self.cleanup.assert_not_called()

    def test_ambiguous_storage_failure_discards_both_fresh_candidates(self):
        self.assets.side_effect = ['fixture-pdf-reference', RuntimeError('fixture write interrupted')]
        self.assertEqual(self.post(rights_confirmed='1').status_code, 503)
        self.assertEqual(self.cleanup.call_count, 2)

    def test_manual_language_survives_automatic_analysis_and_retry(self):
        database = self.real_store()
        with fitz.open(stream=sample_pdf(), filetype='pdf') as pdf:
            pdf.xref_set_key(pdf.pdf_catalog(), 'Lang', '(en)')
            data = pdf.tobytes()
        self.assertEqual(self.post('/inspect', data).json['language'], 'en')
        fields = dict(rights_confirmed='1', submission_id='d' * 32, language='French')
        self.assertEqual(self.post(contents=data, **fields).status_code, 200)
        self.assertEqual(self.post(contents=data, **fields).status_code, 200)
        self.assertEqual(database.raw.execute('SELECT language FROM documents').fetchone(), ('French',))

    def test_native_upload_redirects_to_review_and_approval_gates_public_metadata(self):
        import re
        from flask import Response, abort, g
        from unittest.mock import Mock
        from test_book_pdf_metadata import local_schema
        from test_pdf_routes import Resource
        from urllib.parse import quote
        from werkzeug.utils import secure_filename

        database = self.real_store()
        database.raw.execute('PRAGMA foreign_keys=ON')
        local_schema(database.raw)
        self.app.config["BOOK_PDF_METADATA_ENABLED"] = True
        database.raw.execute('ALTER TABLE reviews ADD COLUMN rating')
        scope = dict(mysql=database, session=session, jsonify=jsonify, url_for=url_for,
                     lazy_trickle=Mock(), _preview_reviews=lambda *args: [], supported_book_pdf=lambda key: True)
        self.app.add_url_rule('/api/book/<int:book_id>', view_func=load_function('api_book_detail', scope))
        open_private_object = Mock(side_effect=lambda *args, **kwargs: Resource())
        public_fallback = Mock()
        delivery_scope = dict(
            app=self.app, mysql=database, session=session, request=request, abort=abort, jsonify=jsonify,
            redirect=redirect, flash=flash, url_for=url_for, Response=Response, g=g, quote=quote,
            secure_filename=secure_filename, re=re, r2_client=object(), R2_BUCKET='public-fixture',
            extract_r2_key=lambda key: key, book_asset_bucket=lambda _key: 'private-fixture',
            open_pdf_object=open_private_object, trusted_public_pdf_url=public_fallback,
            is_official_user=lambda _uid: False,
        )
        for name in ('_pdf_filename', '_serve_book_pdf', 'download_book'):
            load_function(name, delivery_scope)
        self.app.add_url_rule('/book/<slug>/<int:book_id>/download', 'download_book', delivery_scope['download_book'])
        download = '/book/ci-cd/1/download'
        reader = self.app.test_client()
        with reader.session_transaction() as member:
            member['user_id'] = 42
        response = self.client.post('/admin-studio/upload',
            data=dict(pdf_file=(io.BytesIO(sample_pdf()),'book.pdf'), rights_confirmed='1', submission_id='e' * 32),
            headers={'Accept':'text/html', 'X-CSRF-Token':'fixture-upload'})
        self.assertEqual(response.status_code, 303)
        self.assertEqual(response.location, '/admin-studio/edit/1')
        self.assertEqual(self.client.get('/api/book/1').status_code, 404)
        self.assertEqual(reader.get(download).status_code, 404)
        open_private_object.assert_not_called()
        self.assertEqual(self.client.post('/admin-studio/approve/1', headers={'X-CSRF-Token':'fixture-upload'}).status_code, 200)
        public = self.client.get('/api/book/1')
        self.assertEqual(public.status_code, 200)
        self.assertEqual(public.json['link'], '/book/ci-cd/1/download')
        self.assertEqual(public.json['file_format'], 'PDF')
        self.assertIsNotNone(public.json['approved_date'])
        self.assertEqual(public.json['page_count'], 1)
        self.assertGreater(public.json['file_size_bytes'], 0)
        self.assertNotIn('provenance', public.json)
        self.assertNotIn('/private/uploads/', public.get_data(as_text=True))
        self.assertEqual(self.app.test_client().get(download, headers={'X-Requested-With':'XMLHttpRequest'}).status_code, 401)
        open_private_object.assert_not_called()
        with reader.get(download) as downloaded:
            self.assertEqual(downloaded.status_code, 200)
            self.assertEqual(downloaded.headers['Cache-Control'], 'private, no-store')
            self.assertEqual(downloaded.data, b'%PDF-1.4')
        stored_reference = database.raw.execute('SELECT telegram_link FROM documents WHERE id=1').fetchone()[0]
        self.assertTrue(stored_reference.startswith('docodive/private/uploads/'))
        self.assertEqual(open_private_object.call_args.args[1:], ('private-fixture', stored_reference))
        self.assertIsNone(open_private_object.call_args.kwargs['public_url'])
        public_fallback.assert_not_called()
        self.assertEqual(database.raw.execute('SELECT user_id,book_id FROM download_history').fetchall(), [(42,1)])
        self.app.config["BOOK_PDF_METADATA_ENABLED"] = False
        self.assertNotIn("page_count", self.client.get("/api/book/1").json)

    def test_editing_extended_metadata_and_replacing_pdf_require_current_studio_form(self):
        from unittest.mock import patch
        from test_book_pdf_metadata import local_schema

        database = self.real_store()
        local_schema(database.raw)
        self.app.config["BOOK_PDF_METADATA_ENABLED"] = True
        self.assertEqual(self.post(rights_confirmed="1").status_code, 200)
        database.raw.execute("UPDATE documents SET approved=1,status='approved' WHERE id=1")
        self.assets.side_effect = ["private/uploads/replacement.pdf"]

        def get_form():
            with patch("admin.admin_routes.render_template", side_effect=lambda _template, **data: jsonify(data)):
                page = self.client.get("/admin-studio/edit/1")
            self.assertEqual(page.status_code, 200)
            return page.json

        page = get_form()
        fields = dict(edit_version=page["edit_version"], title=page["book"]["title"], category="DevOps",
                      author=page["book"]["author"], desc=page["book"]["description"], publisher="Verified Press",
                      original_published_date="1971-04")
        headers = {"X-CSRF-Token": "fixture-upload"}
        self.assertEqual(self.client.post("/admin-studio/edit/1", data=fields, headers=headers).status_code, 302)
        self.assertEqual(database.raw.execute("SELECT publisher,original_date_precision FROM document_pdf_metadata").fetchone(),
                         ("Verified Press", "month"))
        with patch("admin.admin_routes.render_template", return_value="stale form"):
            stale = self.client.post("/admin-studio/edit/1", data=fields, headers=headers)
        self.assertEqual(stale.status_code, 409)
        fields.update(edit_version=get_form()["edit_version"],
                      pdf_file=(io.BytesIO(sample_pdf()), "replacement.pdf"))
        self.assertEqual(self.client.post("/admin-studio/edit/1", data=fields, headers=headers).status_code, 302)
        self.assertEqual(database.raw.execute("SELECT approved,status,telegram_link FROM documents").fetchone(),
                         (0, "pending", "private/uploads/replacement.pdf"))
        self.assertEqual(database.raw.execute("SELECT publisher FROM document_pdf_metadata").fetchone(), ("Verified Press",))

    def test_oversized_and_interrupted_staging_removes_temporary_file(self):
        from admin.upload import UploadError, stage_pdf
        valid = lambda data: data.startswith(b'%PDF')
        with self.assertRaises(UploadError):
            with stage_pdf(io.BytesIO(b'%PDF-1.7'), valid, 5):
                self.fail('Oversized PDF must be rejected before analysis')
        with self.assertRaisesRegex(RuntimeError, 'fixture processing interrupted'):
            with stage_pdf(io.BytesIO(b'%PDF-1.7'), valid, 50) as (path, digest):
                self.assertTrue(path.is_file())
                raise RuntimeError('fixture processing interrupted')
        self.assertFalse(path.exists())


if __name__=='__main__':unittest.main()
