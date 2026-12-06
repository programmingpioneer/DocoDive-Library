"""Real disposable PDF processing and resource-boundary regressions."""

import io
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch

import document_intelligence
from document_intelligence import PDFAnalysisError, analyze_pdf
import pdf_worker
from test_document_intelligence import pdf_bytes


class PDFProcessingTests(unittest.TestCase):
    def setUp(self):
        self.pdf = pdf_bytes([{"lines": [("Python Fixture", 22, 25, 75)]}])

    def test_native_parser_only_opens_document_in_child_process(self):
        with patch.object(document_intelligence.fitz, "open", side_effect=AssertionError("parent must not parse")):
            self.assertEqual(analyze_pdf(self.pdf, "fixture.pdf").page_count, 1)

    def test_stream_is_rewound_and_limits_reject_before_parsing(self):
        source = io.BytesIO(self.pdf)
        with self.assertRaises(PDFAnalysisError) as rejected:
            analyze_pdf(source, "fixture.pdf", max_bytes=len(self.pdf) - 1)
        self.assertEqual(rejected.exception.status, 413)
        self.assertEqual(source.tell(), 0)
        report = analyze_pdf(source, "fixture.pdf", max_bytes=len(self.pdf))
        self.assertEqual(report.file_size, len(self.pdf))
        self.assertEqual(source.tell(), 0)

    def test_deadline_terminates_child_and_cleans_staging_directory(self):
        dirs = []
        run_worker = document_intelligence._extract_in_worker

        def observe(path, folder, settings):
            dirs.append(folder)
            self.assertTrue(path.is_file())
            return run_worker(path, folder, settings)

        with TemporaryDirectory() as folder:
            sleeper = Path(folder) / "fixture.py"
            sleeper.write_text("import time\ntime.sleep(30)\n", encoding="utf-8")
            with (patch.object(document_intelligence, "_WORKER", sleeper),
                  patch.object(document_intelligence, "WORKER_WALL_SECONDS", 0.25),
                  patch.object(document_intelligence, "_extract_in_worker", side_effect=observe)):
                with self.assertRaisesRegex(PDFAnalysisError, "timed out") as timed_out:
                    analyze_pdf(io.BytesIO(self.pdf))
                self.assertEqual(timed_out.exception.status, 422)
        self.assertEqual(len(dirs), 1)
        self.assertFalse(dirs[0].exists())
        self.assertEqual(analyze_pdf(self.pdf).page_count, 1)

    def test_second_analysis_gets_retryable_response_when_slot_is_busy(self):
        with document_intelligence._PARSER_SLOT:
            with self.assertRaisesRegex(PDFAnalysisError, "busy") as busy:
                analyze_pdf(self.pdf)
        self.assertEqual(busy.exception.status, 503)

    def test_low_scratch_space_is_retryable_before_launching_parser(self):
        source = io.BytesIO(self.pdf)
        with (patch.object(document_intelligence, "disk_usage", return_value=Mock(free=0)),
              patch.object(document_intelligence, "_extract_in_worker") as worker):
            with self.assertRaisesRegex(PDFAnalysisError, "storage is temporarily busy") as rejected:
                analyze_pdf(source)
            worker.assert_not_called()
        self.assertEqual(rejected.exception.status, 503)
        self.assertEqual(source.tell(), 0)

    def test_windows_scratch_sharing_violation_retries_cleanup(self):
        sharing_violation = PermissionError("fixture directory is busy")
        sharing_violation.winerror = 32
        scratch = Mock(name="temporary directory")
        scratch.name = "docodive-fixture"
        scratch.cleanup.side_effect = [sharing_violation, None]
        with (patch.object(document_intelligence, "TemporaryDirectory", return_value=scratch),
              patch.object(document_intelligence, "sleep") as pause):
            with document_intelligence._analysis_scratch():
                pass
        self.assertEqual(scratch.cleanup.call_count, 2)
        pause.assert_called_once_with(0.05)

    def test_os_limit_denies_allocation_above_pdf_worker_budget(self):
        result = self.run_probe("""limit = 96 * 1024 * 1024
apply_worker_limits(memory_bytes=limit)
try:
    bytearray(limit)
except MemoryError:
    sys.exit(0)
sys.exit(1)
""")
        self.assertEqual(result.returncode, 0)

    def test_os_cpu_limit_stops_running_parser_process(self):
        result = self.run_probe("""apply_worker_limits(cpu_seconds=1)
print('ready', flush=True)
while True:
    pass
""")
        self.assertEqual(result.stdout.strip(), b"ready")
        self.assertNotEqual(result.returncode, 0)

    def test_cover_skips_embedded_image_over_pixel_budget_before_rasterizing(self):
        page = Mock()
        page.rect.width, page.rect.height = 400, 600
        page.get_images.return_value = [(1, 0, 9000, 9000)]
        self.assertFalse(document_intelligence._usable_page(page))
        page.get_pixmap.assert_not_called()

    @staticmethod
    def run_probe(body):
        root = str(Path(pdf_worker.__file__).parent.resolve())
        program = f"import sys\nsys.path.insert(0, {root!r})\nfrom pdf_worker import apply_worker_limits\n" + body
        env = {name: os.environ[name] for name in ("SYSTEMROOT", "WINDIR") if name in os.environ}
        return subprocess.run([sys.executable, "-I", "-B", "-c", program], env=env,
                              stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=8)
