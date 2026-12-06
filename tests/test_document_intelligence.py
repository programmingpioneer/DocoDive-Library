"""Local upload enrichment using real in-memory PDFs; no application configuration."""

from io import BytesIO
import unittest

import fitz
from PIL import Image

from document_intelligence import (
    PDFAnalysisError, analyze_pdf, build_description, classify_category,
    generate_pdf_cover,
)


def pdf_bytes(pages, metadata=None):
    """Each page has (text, font size, x, y) lines and optional dimensions."""
    with fitz.open() as document:
        for definition in pages:
            page = document.new_page(width=definition.get("width", 400),
                                     height=definition.get("height", 600))
            if definition.get("background"):
                page.draw_rect(page.rect, color=None, fill=definition["background"])
            for text, size, x, y in definition.get("lines", []):
                page.insert_text((x, y), text, fontsize=size)
        if metadata:
            document.set_metadata(metadata)
        return document.tobytes()


BODY = "This guide explains SQL indexes and shows how query plans use indexes."


class PDFMetadataTests(unittest.TestCase):
    def test_measured_and_declared_metadata_remain_distinct(self):
        with fitz.open(stream=pdf_bytes([{}], {'creationDate':'D:19990101'}), filetype='pdf') as document:
            document.xref_set_key(document.pdf_catalog(), 'Lang', '(en-GB)')
            document.set_xml_metadata('''<rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#"
                xmlns:dc="http://purl.org/dc/elements/1.1/"
                xmlns:prism="http://prismstandard.org/namespaces/basic/2.0/">
                <rdf:Description prism:isbn="978-0-306-40615-7" prism:publicationDate="2024-02-29">
                  <dc:publisher><rdf:Bag><rdf:li>Fixture Press</rdf:li></rdf:Bag></dc:publisher>
                </rdf:Description></rdf:RDF>''')
            data = document.tobytes()
        result = analyze_pdf(data)
        facts = {key: (value, source) for key, value, source in result.facts}
        self.assertEqual((result.page_count, result.file_size, result.file_format), (1, len(data), 'PDF'))
        self.assertEqual(facts['language'], ('en-GB', 'PDF language'))
        self.assertEqual(facts['isbn'][0], '9780306406157')
        self.assertEqual(facts['publisher'][0], 'Fixture Press')
        self.assertEqual(facts['publication_date'][0], '2024-02-29')
        self.assertNotIn('original_publication_date', facts)
        self.assertIsNone(result.reading_minutes)

    def test_malformed_isbn_and_calendar_date_are_ignored(self):
        with fitz.open(stream=pdf_bytes([{}]), filetype='pdf') as document:
            document.set_xml_metadata('''<metadata xmlns:p="http://prismstandard.org/namespaces/basic/2.0/"
                p:isbn="9780306406158" p:publicationDate="2025-02-29"/>''')
            data = document.tobytes()
        result = analyze_pdf(data)
        self.assertEqual(result.facts, ())

    def test_trusts_meaningful_metadata_without_changing_acronyms(self):
        data = pdf_bytes([{"lines": [("SQL API Design", 25, 20, 80)]}],
                         {"title": "SQL API Design", "author": "Jane Doe"})
        result = analyze_pdf(data, "download_182736.pdf")
        self.assertEqual(result.title, "SQL API Design")
        self.assertEqual(result.author, "Jane Doe")
        self.assertEqual(result.title_source, "metadata")
        self.assertEqual(result.page_count, 1)
        self.assertIsNone(result.cover_bytes)

    def test_rejects_placeholder_metadata_and_uses_large_multiline_pdf_title(self):
        data = pdf_bytes([{"lines": [
            ("SQL API", 30, 20, 70), ("Design Handbook", 30, 20, 106),
            ("Jane Doe", 12, 20, 160), (BODY, 9, 20, 220),
        ]}], {"title": "Microsoft Word - Document1", "author": "Administrator"})
        result = analyze_pdf(data, "download (3).pdf")
        self.assertEqual(result.title, "SQL API Design Handbook")
        self.assertEqual(result.title_source, "page_text")
        self.assertEqual(result.author, "Unknown")
        self.assertEqual(result.category, "Databases")

    def test_meaningful_filename_retains_language_symbols_versions_and_acronyms(self):
        result = analyze_pdf(pdf_bytes([{}]), "C++_API_Design_(3rd_Edition).pdf")
        self.assertEqual(result.title, "C++ API Design (3rd Edition)")
        self.assertEqual(result.title_source, "filename")
        self.assertEqual(result.category, "C / C++")

    def test_generic_filename_can_use_title_after_initial_blank_page(self):
        data = pdf_bytes([{}, {"lines": [("Practical Python", 28, 20, 90)]}])
        result = analyze_pdf(data, "f15cd0f0-3af4-4e7c-9936-60804b119122.pdf")
        self.assertEqual(result.title, "Practical Python")
        self.assertEqual(result.title_source, "page_text")

    def test_unstyled_short_title_is_used_when_metadata_and_filename_are_generic(self):
        data = pdf_bytes([{"lines": [("Practical PostgreSQL", 12, 20, 70),
                                    (BODY, 9, 20, 130)]}])
        result = analyze_pdf(data, "Document2.pdf")
        self.assertEqual(result.title, "Practical PostgreSQL")
        self.assertEqual(result.title_source, "page_text")

    def test_metadata_whitespace_and_technical_slashes_are_preserved_sensibly(self):
        data = pdf_bytes([{}], {"title": "CI/CD for SQL\nAPIs"})
        result = analyze_pdf(data, "download.pdf")
        self.assertEqual(result.title, "CI/CD for SQL APIs")
        self.assertEqual(result.title_source, "metadata")

    def test_all_caps_headings_preserve_network_acronyms_and_slash_tokens(self):
        for raw_title, expected in (
            ("TCP/IP ILLUSTRATED", "TCP/IP Illustrated"),
            ("DNS AND SSH", "DNS And SSH"),
            ("DNS/SSH ADMINISTRATION", "DNS/SSH Administration"),
            ("NETWORK PROGRAMMING HANDBOOK", "Network Programming Handbook"),
        ):
            with self.subTest(title=raw_title):
                result = analyze_pdf(pdf_bytes([{}], {"title": raw_title}), "download.pdf")
                self.assertEqual(result.title, expected)

    def test_acronyms_are_preserved_when_an_all_caps_filename_supplies_the_title(self):
        result = analyze_pdf(pdf_bytes([{}]), "DNS_AND_SSH.pdf")
        self.assertEqual(result.title, "DNS And SSH")
        self.assertEqual(result.title_source, "filename")

    def test_unreadable_scans_use_honest_fallback_and_no_invented_author(self):
        result = analyze_pdf(pdf_bytes([{}]), "scan_20260401.pdf")
        self.assertEqual(result.title, "Untitled Document")
        self.assertEqual(result.author, "Unknown")
        self.assertEqual(result.category, "Others")
        self.assertIn("No readable text", result.description)
        self.assertNotIn("real-world examples", result.description)

    def test_rejects_corrupt_and_password_protected_documents(self):
        with self.assertRaises(PDFAnalysisError):
            analyze_pdf(b"%PDF-1.7\ncorrupt", "book.pdf")
        with fitz.open(stream=pdf_bytes([{}]), filetype="pdf") as document:
            locked = document.tobytes(encryption=fitz.PDF_ENCRYPT_AES_256,
                                      user_pw="reader-secret", owner_pw="owner-secret")
        with self.assertRaises(PDFAnalysisError):
            analyze_pdf(locked, "book.pdf")
        self.assertIsNone(generate_pdf_cover(locked))

    def test_sampling_has_a_fixed_page_and_character_budget(self):
        pages = [{"lines": [(f"SAMPLE_MARKER_{i} " + "word " * 50, 4, 5, 40)]}
                 for i in range(40)]
        result = analyze_pdf(pdf_bytes(pages), "A Useful Reference.pdf")
        self.assertLessEqual(result.sample_text.count("SAMPLE_MARKER_"), 8)
        self.assertLessEqual(len(result.sample_text), 24000)
        self.assertEqual(result.page_count, 40)


class CategoryTests(unittest.TestCase):
    def test_title_topic_outweighs_languages_used_in_examples(self):
        self.assertEqual(classify_category("Machine Learning with Python",
                                          "Python pandas numpy import print " * 60),
                         "Machine Learning")
        self.assertEqual(classify_category("Data Science with Python", "python " * 20),
                         "Data Science")
        self.assertEqual(classify_category("SQL Injection Defense", "SQL query " * 20),
                         "Cyber Security")

    def test_classifies_from_evidence_without_requiring_entire_keyword_list(self):
        self.assertEqual(classify_category(sample_text="Kubernetes deploys containers."),
                         "DevOps")
        self.assertEqual(classify_category(sample_text="A JavaScript function uses console.log."),
                         "JavaScript")
        self.assertEqual(classify_category("React Native Mobile Apps"), "Mobile Apps")

    def test_token_boundaries_avoid_java_in_javascript_and_sql_in_nonsense(self):
        self.assertEqual(classify_category("JavaScript Handbook"), "JavaScript")
        self.assertEqual(classify_category("An ordinary essay", "prereact sqlish javabean"),
                         "Others")

    def test_valid_manual_category_is_preserved(self):
        result = analyze_pdf(pdf_bytes([{"lines": [("Python Guide", 24, 20, 70)]}]),
                             "Python Guide.pdf", manual_category="Algorithms")
        self.assertEqual(result.category, "Algorithms")

    def test_additional_library_subjects_are_preserved_when_selected_manually(self):
        data = pdf_bytes([{"lines": [("Python Guide", 24, 20, 70)]}])
        for category in ("Mathematics", "Functional Programming", "Embedded Systems",
                         "Operating Systems", "Software Architecture", "Theoretical CS", "IELTS"):
            with self.subTest(category=category):
                result = analyze_pdf(data, "Python Guide.pdf", manual_category=category)
                self.assertEqual(result.category, category)

    def test_additional_library_subjects_can_be_inferred_from_document_topics(self):
        for title, category in (
            ("Linear Algebra and Calculus", "Mathematics"),
            ("Functional Programming with Haskell", "Functional Programming"),
            ("Embedded Systems and Microcontrollers", "Embedded Systems"),
            ("Operating Systems and Virtual Memory", "Operating Systems"),
            ("Software Architecture and Design Patterns", "Software Architecture"),
            ("Theory of Computation and Automata", "Theoretical CS"),
            ("Cambridge IELTS Academic", "IELTS"),
        ):
            with self.subTest(title=title):
                self.assertEqual(classify_category(title), category)


class DescriptionTests(unittest.TestCase):
    def test_prefers_grounded_topic_excerpt_over_generic_opening(self):
        description = build_description('SQL Indexes', 'Databases',
            'We are very grateful to everyone who helped with this edition.\n\n' +
            'This special edition includes the same material as the previous version.\n\n' + BODY)
        self.assertTrue(description.split('From the document: ')[1].startswith(BODY))
        self.assertNotIn('transactions', description)
    def test_description_quotes_actual_prose_and_does_not_invent_category_syllabus(self):
        data = pdf_bytes([{"lines": [("SQL Indexes", 26, 20, 70),
                                    (BODY, 9, 20, 130)]}])
        result = analyze_pdf(data, "SQL Indexes.pdf")
        self.assertIn(BODY, result.description)
        self.assertIn("1 page", result.description)
        self.assertNotIn("normalization", result.description)
        self.assertNotIn("comprehensive", result.description)
        self.assertLessEqual(len(result.description), 700)

    def test_missing_prose_has_neutral_fallback_even_for_a_known_category(self):
        description = build_description("Advanced Python", "Python", page_count=7)
        self.assertIn("7 pages", description)
        self.assertIn("No readable text", description)
        self.assertNotIn("Django", description)
        self.assertNotIn("Pandas", description)

    def test_normal_prose_with_import_and_semicolons_remains_available_as_evidence(self):
        sentence = "This Python guide explains how to import packages; it also describes dependency management."
        description = build_description("Python Packages", "Python", sentence, 12)
        self.assertIn(sentence, description)


class PDFCoverTests(unittest.TestCase):
    def test_a_sparse_white_title_page_is_a_usable_cover(self):
        data = pdf_bytes([{}, {"lines": [("SQL API Design", 24, 20, 110)]}])
        result = analyze_pdf(data, "SQL API Design.pdf", include_cover=True)
        self.assertEqual(result.cover_page_index, 1)
        self.assertIsNotNone(result.cover_bytes)

    def test_a_flat_color_separator_does_not_hide_the_actual_cover(self):
        data = pdf_bytes([{"background": (0.1, 0.2, 0.8)},
                          {"lines": [("SQL API Design", 24, 20, 110)]}])
        result = analyze_pdf(data, "SQL API Design.pdf", include_cover=True)
        self.assertEqual(result.cover_page_index, 1)

    def test_skips_blank_and_page_number_only_pages_and_keeps_rgb_aspect(self):
        data = pdf_bytes([{}, {"lines": [("1", 8, 190, 580)]},
                          {"width": 300, "height": 600,
                           "background": (0.05, 0.2, 0.6),
                           "lines": [("SQL API Design", 24, 15, 130)]}])
        result = analyze_pdf(data, "SQL API Design.pdf", include_cover=True)
        self.assertEqual(result.cover_page_index, 2)
        self.assertTrue(result.cover_bytes.startswith(b"\x89PNG\r\n\x1a\n"))
        with Image.open(BytesIO(result.cover_bytes)) as image:
            self.assertEqual(image.mode, "RGB")
            self.assertAlmostEqual(image.width / image.height, .5, places=2)
            self.assertLessEqual(image.width, 400)
            self.assertLessEqual(image.height, 600)
            self.assertLess(image.getpixel((10, 10))[2], 200)

    def test_cover_search_stops_after_a_small_front_page_budget(self):
        data = pdf_bytes([{} for _ in range(4)] + [
            {"lines": [("A late title page", 24, 20, 100)]}])
        result = analyze_pdf(data, "A Useful Reference.pdf", include_cover=True)
        self.assertIsNone(result.cover_bytes)
        self.assertIsNone(result.cover_page_index)

    def test_image_only_cover_can_be_selected_without_ocr(self):
        with Image.new("RGB", (120, 180), "navy") as artwork:
            for x in range(50):
                for y in range(180):
                    artwork.putpixel((x, y), (255, 150, 20))
            stream = BytesIO()
            artwork.save(stream, format="PNG")
        with fitz.open() as document:
            document.new_page(width=300, height=450)
            page = document.new_page(width=300, height=450)
            page.insert_image(page.rect, stream=stream.getvalue())
            data = document.tobytes()
        result = analyze_pdf(data, "Scanned Architecture.pdf", include_cover=True)
        self.assertEqual(result.cover_page_index, 1)
        self.assertIn("No readable text", result.description)
        self.assertIsNotNone(result.cover_bytes)


if __name__ == "__main__":
    unittest.main()
