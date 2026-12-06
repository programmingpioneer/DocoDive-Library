"""Bounded, local PDF upload enrichment with no app/configuration side effects.

Only text embedded in the PDF is read; scanned pages are never sent to OCR or
external services. The resulting description labels its extract as a preview,
so a short front-page sample does not pretend to summarize the whole book.
"""

from base64 import b64decode
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import date
from io import BytesIO
import json
import math
import os
from pathlib import Path
import re
from shutil import disk_usage
from statistics import median
import subprocess
import sys
from tempfile import TemporaryDirectory
from threading import BoundedSemaphore
from time import sleep
import unicodedata
from xml.etree import ElementTree

import fitz
from pdf_worker import EXIT_LIMIT_SETUP, MAX_PDF_BYTES, MAX_RESULT_BYTES, MIB, WORKER_WALL_SECONDS


MAX_SAMPLE_PAGES = 8
MAX_SAMPLE_CHARS = 24000
MAX_PAGE_CHARS = 4000
MAX_TITLE_PAGES = 3
MAX_COVER_PAGES = 4
MAX_XMP_CHARS = 64 * 1024
MAX_COVER_SOURCE_PIXELS = 24_000_000
SCRATCH_HEADROOM = 16 * MIB
_WORKER = Path(__file__).resolve().with_name("pdf_worker.py")
_PARSER_SLOT = BoundedSemaphore()
_DC = "http://purl.org/dc/elements/1.1/"
_PRISM = "http://prismstandard.org/namespaces/basic/"


class PDFAnalysisError(ValueError):
    """The uploaded bytes cannot be read as an accessible PDF document."""

    def __init__(self, message, status=400):
        super().__init__(message)
        self.status = status


@dataclass(frozen=True)
class PDFAnalysis:
    title: str
    author: str
    category: str
    description: str
    page_count: int
    sample_text: str
    title_source: str
    cover_bytes: bytes | None = None
    cover_page_index: int | None = None
    file_size: int = 0
    file_format: str = "PDF"
    facts: tuple = ()
    topics: tuple = ()
    reading_minutes: int | None = None


# Specific topic phrases beat implementation languages in titles. Matching uses
# word boundaries, and each body term contributes at most twice.
_TERMS = {
    "Python": {"python": 5, "django": 4, "flask": 4, "tkinter": 4,
               "pandas": 1, "numpy": 1, "import": .5, "print(": .5},
    "JavaScript": {"javascript": 6, "typescript": 5, "ecmascript": 5,
                   "node.js": 4, "nodejs": 4, "console.log": 4,
                   "react": 2, "angular": 2, "express.js": 3},
    "Java": {"java": 6, "jvm": 4, "spring boot": 5, "hibernate": 3,
             "system.out": 4, "public class": 1},
    "C / C++": {"c++": 7, "c programming": 7, "programming in c": 7,
                "c language": 6, "iostream": 4, "std::": 4, "#include": 3,
                "malloc": 2, "printf": 2, "pointers": 1},
    "Web Development": {"web development": 9, "web design": 8,
                        "html": 5, "html5": 5, "css": 5, "css3": 5,
                        "bootstrap": 3, "jquery": 3, "responsive design": 4},
    "Data Science": {"data science": 10, "data analysis": 8,
                     "data analytics": 8, "dataframe": 3, "pandas": 3,
                     "numpy": 2, "matplotlib": 3, "seaborn": 3,
                     "statistical analysis": 4},
    "Machine Learning": {"machine learning": 10, "deep learning": 9,
                         "neural networks": 7, "neural network": 7,
                         "tensorflow": 5, "pytorch": 5, "keras": 4,
                         "scikit-learn": 4, "supervised learning": 5,
                         "model.fit": 3, "train_test_split": 3},
    "Algorithms": {"algorithms": 8, "algorithm": 7, "data structures": 7,
                   "dynamic programming": 5, "binary search": 4,
                   "computational complexity": 5, "big o": 4,
                   "sorting": 2},
    "Databases": {"databases": 8, "database": 7, "sql": 5,
                  "postgresql": 5, "mysql": 5, "sqlite": 4, "mongodb": 5,
                  "nosql": 5, "relational model": 4, "query": 1,
                  "indexing": 1},
    "Cyber Security": {"cyber security": 9, "cybersecurity": 9,
                       "information security": 9, "network security": 8,
                       "ethical hacking": 8, "penetration testing": 8,
                       "sql injection": 10, "cryptography": 7, "malware": 4,
                       "firewall": 3, "encryption": 3},
    "Mobile Apps": {"mobile apps": 9, "mobile development": 9,
                    "react native": 9, "android": 6, "ios": 6,
                    "swiftui": 6, "swift": 4, "kotlin": 4, "flutter": 6},
    "DevOps": {"devops": 9, "docker": 6, "kubernetes": 6,
               "terraform": 6, "ci/cd": 6, "continuous integration": 6,
               "jenkins": 4, "ansible": 5, "container orchestration": 5},
    "Mathematics": {"mathematics": 9, "calculus": 7, "linear algebra": 8,
                    "differential equations": 7, "discrete mathematics": 8,
                    "probability theory": 6, "statistics": 5, "geometry": 5},
    "Functional Programming": {"functional programming": 10, "haskell": 7,
                               "clojure": 6, "elixir": 6, "erlang": 6,
                               "f#": 6, "lisp": 5, "lambda calculus": 7, "monads": 5},
    "Embedded Systems": {"embedded systems": 10, "embedded programming": 9,
                         "microcontroller": 7, "microcontrollers": 7,
                         "firmware": 6, "arduino": 6, "esp32": 6, "stm32": 6,
                         "rtos": 5},
    "Operating Systems": {"operating systems": 10, "operating system": 10,
                          "virtual memory": 7, "process scheduling": 7,
                          "linux kernel": 8, "kernel": 5, "linux": 5, "unix": 5},
    "Software Architecture": {"software architecture": 10, "system design": 9,
                              "software design": 8, "design patterns": 7,
                              "clean architecture": 9, "domain-driven design": 8,
                              "microservices": 6, "distributed systems": 6},
    "Theoretical CS": {"theoretical cs": 10, "theoretical computer science": 10,
                       "theory of computation": 10, "automata": 8,
                       "formal languages": 8, "computability": 8,
                       "complexity theory": 8, "turing machine": 8},
    "IELTS": {"ielts": 10, "international english language testing system": 10,
              "band score": 4, "cambridge english": 4},
}

KNOWN_CATEGORIES = tuple(_TERMS) + ("Others",)

_TECH_CASE = {
    token.casefold(): token for token in (
        "SQL", "API", "APIs", "HTML", "HTML5", "CSS", "CSS3", "HTTP",
        "HTTPS", "AWS", "GCP", "PDF", "AI", "ML", "NLP", "GPU", "CPU",
        "REST", "JSON", "XML", "UI", "UX", "OOP", "CI/CD", "C++", "C#",
        "JavaScript", "TypeScript", "PostgreSQL", "MySQL", "SQLite",
        "NumPy", "PyTorch", "TensorFlow", "DevOps", "iOS", "macOS",
        "Node.js", "Vue.js", "ISBN", "TCP", "IP", "UDP", "DNS", "SSH",
        "SSL", "TLS", "FTP", "SFTP", "SMTP", "IMAP", "POP3", "VPN",
        "LAN", "WAN", "DHCP", "IPv4", "IPv6", "RPC", "SDK", "URL",
        "URI", "CLI", "CI", "CD",
    )
}
_PLACEHOLDER = re.compile(
    r"^(?:(?:untitled|document|doc|book|ebook|scan|scanned|download|file|title|"
    r"new document|microsoft word|adobe indesign|acrobat|unknown|none|null|n/?a)"
    r"[\s\d_().-]*)$", re.I,
)
_BOILERPLATE = re.compile(
    r"(?:all rights reserved|copyright|©|printed in|isbn[\s:-]|"
    r"table of contents|^contents$|^page\s+\d+$|https?://|www\.)", re.I,
)


def _plain(value):
    text = unicodedata.normalize("NFKC", str(value or ""))
    return " ".join("".join(c if c.isspace() else "" if unicodedata.category(c).startswith("C") else c
                            for c in text)
                    .split())


def _clean_title(value, *, filename=False):
    raw = str(value or "")
    if filename:
        raw = re.split(r"[/\\]", raw)[-1]
    raw = re.sub(r"\.pdf$", "", raw, flags=re.I)
    raw = re.sub(r"^(?:Microsoft (?:Word|PowerPoint|Excel)|LibreOffice Writer)"
                 r"\s*[-:–]\s*", "", raw, flags=re.I)
    raw = re.sub(r"@(?:pdfmatrix|docodive)\b|[-_]?TechByMehdi\b", "", raw, flags=re.I)
    raw = re.sub(r"_+|\s+[-–—]+\s+", " ", raw)
    text = _plain(raw).strip(" -–—.\"'")
    if not _valid_title(text):
        return ""
    # Keep mixed case names, edition/version information and punctuation. For
    # unformatted lowercase/all-caps names, recover familiar technical acronyms.
    if text.islower() or text.isupper():
        text = " ".join("/".join(_TECH_CASE.get(part.casefold(), part.capitalize())
                                 for part in word.split("/"))
                        if word.strip("(),:;") == word else word
                        for word in text.split())
    return text


def _valid_title(text):
    if not 3 <= len(text) <= 180 or len(text.split()) > 24 or _PLACEHOLDER.fullmatch(text):
        return False
    if sum(c.isalpha() for c in text) < 3:
        return False
    compact = re.sub(r"[\s_-]", "", text)
    if re.fullmatch(r"[a-f\d]{16,}", compact, re.I):
        return False
    if sum(c.isdigit() for c in text) > len(text) * .45:
        return False
    if re.search(r"(?:\.docx?|\.pptx?|\.xlsx?|\.indd)$", text, re.I):
        return False
    return not re.search(r"https?://|www\.|\\|^[a-z]:/|^/|(?:^|/)(?:Users|home)/", text, re.I)


def _author(value):
    text = _plain(value)
    if (not 2 <= len(text) <= 160 or sum(c.isalpha() for c in text) < 2
            or text.casefold() in {"unknown", "none", "null", "n/a", "user", "admin",
                                  "administrator", "owner", "microsoft office user"}
            or re.search(r"microsoft|adobe|acrobat|libreoffice|https?://|[/\\]", text, re.I)):
        return "Unknown"
    return text


def _matches(term, text):
    return len(re.findall(r"(?<!\w)" + re.escape(term) + r"(?!\w)", text, flags=re.I))


def classify_category(title="", sample_text="", filename=""):
    """Return a known library category using bounded, boundary-aware evidence."""
    title, body, name = str(title)[:180], str(sample_text)[:MAX_SAMPLE_CHARS], str(filename)[:240]
    scores = {}
    for category, terms in _TERMS.items():
        scores[category] = sum(weight * (
            8 * bool(_matches(term, title)) + 2 * bool(_matches(term, name))
            + min(2, _matches(term, body))) for term, weight in terms.items())
    best = max(scores, key=scores.get)
    return best if scores[best] >= 4 else "Others"


def content_excerpt(title, category, sample_text):
    """Rank actual excerpts using subject terms without inventing coverage."""
    title = _plain(title)[:180] or "Untitled Document"
    candidates = {}
    for paragraph in re.split(r"\n\s*\n", str(sample_text)[:MAX_SAMPLE_CHARS]):
        lines = [line.strip() for line in paragraph.splitlines()
                 if line.strip() and line.strip().casefold() != title.casefold()
                 and not _BOILERPLATE.search(line)]
        prose = " ".join(lines)
        for sentence in re.split(r"(?<=[.!?])\s+(?=[A-Z0-9])", prose):
            sentence = _plain(sentence)
            if (not 40 <= len(sentence) <= 360 or len(sentence.split()) < 7
                    or not re.search(r"[.!?][\"')]*$", sentence)
                    or sum(c.isalpha() for c in sentence) < len(sentence) * .55
                    or re.search(r"[{}]|\.{3,}|^(?:from\s+\w+\s+import|"
                                 r"(?:import|def)\s+\w|function\s*\w*\s*\()", sentence)):
                continue
            key = re.sub(r"\W+", " ", sentence.casefold()).strip()
            score = sum(weight for term, weight in _TERMS.get(category, {}).items() if _matches(term, sentence))
            candidates.setdefault(key, (score, sentence))
    excerpt = []
    for _, sentence in sorted(candidates.values(), key=lambda pair: pair[0], reverse=True):
        if sum(map(len, excerpt)) + len(sentence) <= 440:
            excerpt.append(sentence)
        if len(excerpt) == 2:
            break
    return " ".join(excerpt)


def build_description(title, category="Others", sample_text="", page_count=None):
    title = _plain(title)[:180] or "Untitled Document"
    pages = f" ({page_count} {'page' if page_count == 1 else 'pages'})" if page_count else ""
    prefix = f"{title}. PDF document{pages}."
    excerpt = content_excerpt(title, category, sample_text)
    if excerpt:
        return prefix + " From the document: " + excerpt
    if not str(sample_text).strip():
        return prefix + " No readable text was available for a content preview."
    return prefix + " A content summary could not be reliably extracted from the readable text."


def _xmp_fields(document):
    try:
        xml = document.get_xml_metadata() or ""
        if not xml or len(xml) > MAX_XMP_CHARS or re.search(r"<!\s*(DOCTYPE|ENTITY)", xml, re.I):
            return {}
        tree = ElementTree.fromstring(xml)
    except (ElementTree.ParseError, ValueError, RuntimeError):
        return {}
    fields = {}
    for node in tree.iter():
        for name, value in ((node.tag, None), *node.attrib.items()):
            namespace, _, field = name.lstrip("{").partition("}")
            if ((namespace == _DC and field in {"publisher", "language"})
                    or (namespace.startswith(_PRISM) and field in {"isbn", "publicationDate"})):
                if value is None:
                    values = [_plain(part) for part in node.itertext() if part.strip()]
                    value = values[0] if len(values) == 1 else ""
                cleaned = _plain(value)[:160]
                if cleaned and not _PLACEHOLDER.fullmatch(cleaned):
                    fields.setdefault(field, cleaned)
    return fields


def _isbn(value):
    digits = re.sub(r"[\s-]", "", value).upper()
    if re.fullmatch(r"[0-9]{9}[0-9X]", digits):
        weighted = sum((10 - i) * (10 if c == "X" else int(c)) for i, c in enumerate(digits))
        return digits if weighted % 11 == 0 else ""
    if re.fullmatch(r"97[89][0-9]{10}", digits):
        weighted = sum((1 if i % 2 == 0 else 3) * int(c) for i, c in enumerate(digits))
        return digits if weighted % 10 == 0 else ""
    return ""


def _publication_date(value):
    if not re.fullmatch(r"[0-9]{4}(?:-[0-9]{2}(?:-[0-9]{2})?)?", value):
        return ""
    try:
        date.fromisoformat(value + {4: "-01-01", 7: "-01", 10: ""}[len(value)])
        return value
    except ValueError:
        return ""


def _declared_facts(document, metadata):
    xmp = _xmp_fields(document)
    facts = []
    kind, language = document.xref_get_key(document.pdf_catalog(), "Lang")
    if kind != "string":
        language = xmp.get("language", "")
    if re.fullmatch(r"[A-Za-z]{2,3}(?:-[A-Za-z0-9]{2,8}){0,4}", language):
        facts.append(("language", language, "PDF language" if kind == "string" else "Embedded XMP"))
    for field, value in (("publisher", xmp.get("publisher", "")), ("isbn", _isbn(xmp.get("isbn", ""))),
                         ("publication_date", _publication_date(xmp.get("publicationDate", "")))):
        if value:
            facts.append((field, value, "Embedded XMP"))
    info_type, info_ref = document.xref_get_key(-1, "Info")
    if info_type == "xref":
        kind, original = document.xref_get_key(int(info_ref.split()[0]), "OriginalPublicationDate")
        if kind == "string" and (original := _publication_date(original)):
            facts.append(("original_publication_date", original, "PDF document metadata"))
    for field in ("subject", "keywords"):
        value = _plain(metadata.get(field))[:160]
        if value and not _PLACEHOLDER.fullmatch(value):
            facts.append((field, value, "PDF document metadata"))
    return tuple(facts)


def _sample_indices(page_count):
    if page_count <= MAX_SAMPLE_PAGES:
        return list(range(page_count))
    return sorted(set(range(5)) | {page_count // 4, page_count // 2, 3 * page_count // 4})


def _text_and_lines(page):
    blocks = page.get_text("dict", flags=fitz.TEXTFLAGS_TEXT).get("blocks", [])
    text, lines = [], []
    remaining = MAX_PAGE_CHARS
    for block in blocks:
        if remaining <= 0:
            break
        block_text = []
        for line in block.get("lines", []):
            spans = line.get("spans", [])
            raw = "".join(span.get("text", "") for span in spans)[:remaining]
            remaining -= len(raw)
            if raw.strip():
                block_text.append(raw)
                lines.append((_plain(raw), max((span.get("size", 0) for span in spans), default=0),
                              tuple(line.get("bbox", (0, 0, 0, 0)))))
            if remaining <= 0:
                break
        text.append("\n".join(block_text))
    return "\n\n".join(text)[:MAX_PAGE_CHARS], lines


def _title_candidate(lines, page_index, height):
    if not lines:
        return None
    body_size = median(size for _, size, _ in lines)
    candidates = []
    for index, (text, size, box) in enumerate(lines):
        cleaned = _clean_title(text)
        if (not cleaned or _BOILERPLATE.search(cleaned) or box[1] > height * .72
                or len(text.split()) > 14 or text.endswith((".", "!", "?"))):
            continue
        prominent = size >= 15 and (size >= body_size * 1.2 or size >= 18)
        if not prominent:
            if (size >= 10 and index < 6 and box[1] < height * .4
                    and len(text.split()) <= 10
                    and not re.fullmatch(r"(?:introduction|preface|foreword|chapter\s*\d*)", cleaned, re.I)):
                candidates.append((size - page_index * 12 - 20, cleaned))
            continue
        score = size * 1.5 - page_index * 12
        candidates.append((score, cleaned))
        combined, previous_box = cleaned, box
        for following, next_size, next_box in lines[index + 1:index + 3]:
            if (abs(next_size - size) > size * .12 or next_box[1] - previous_box[3] > size
                    or next_box[1] < previous_box[1] or abs(next_box[0] - box[0]) > 80
                    or _BOILERPLATE.search(following)):
                break
            combined = _clean_title(combined + " " + following)
            if not combined or following.endswith((".", "!", "?")):
                break
            candidates.append((score + 6, combined))
            previous_box = next_box
    return max(candidates, default=None)


def _usable_page(page):
    # A tiny preview bounds image allocation even for extreme page dimensions.
    width, height = page.rect.width, page.rect.height
    if not all(math.isfinite(v) and v > 0 for v in (width, height)):
        return False
    pixels = 0
    for _, _, image_width, image_height, *_ in page.get_images(full=True):
        if image_width <= 0 or image_height <= 0:
            return False
        pixels += image_width * image_height
        if pixels > MAX_COVER_SOURCE_PIXELS:
            return False
    pix = page.get_pixmap(matrix=fitz.Matrix(96 / max(width, height),
                                           96 / max(width, height)),
                          colorspace=fitz.csRGB, alpha=False, annots=False)
    pixels = pix.samples
    ink = sum(1 for offset in range(0, len(pixels), 3)
              if min(pixels[offset:offset + 3]) < 242)
    varied = any(max(pixels[channel::3]) - min(pixels[channel::3]) > 12
                 for channel in range(3)) if pixels else False
    return bool(pixels) and ink / (pix.width * pix.height) >= .008 and varied


def _render_cover(document):
    for index in range(min(document.page_count, MAX_COVER_PAGES)):
        try:
            page = document.load_page(index)
            if not _usable_page(page):
                continue
            scale = min(400 / page.rect.width, 600 / page.rect.height)
            pix = page.get_pixmap(matrix=fitz.Matrix(scale, scale),
                                  colorspace=fitz.csRGB, alpha=False, annots=False)
            return pix.tobytes("png"), index
        except MemoryError:
            raise
        except Exception:
            # A broken first page need not prevent a usable next-page cover.
            continue
    return None, None


def _parse_pdf(path, filename="", *, manual_category="", include_cover=False):
    """Read at most eight text pages and optionally four cover candidates.

    Text retained is capped at 24,000 characters (4,000 per sampled page).
    Typography is considered only on the first three pages. Metadata and a
    meaningful filename take precedence over typography guesses. Documents are
    always closed, including when a page cannot be decoded.
    """
    try:
        with fitz.open(str(path), filetype="pdf") as document:
            if not document.is_pdf:
                raise PDFAnalysisError("Choose a readable PDF document.")
            if document.needs_pass:
                raise PDFAnalysisError("Password-protected PDFs cannot be processed automatically.")
            if document.page_count < 1:
                raise PDFAnalysisError("The PDF does not contain any pages.")
            metadata = document.metadata or {}
            title = _clean_title(metadata.get("title", ""))
            source = "metadata" if title else "fallback"
            filename_title = _clean_title(filename, filename=True)
            samples, candidates = [], []
            for index in _sample_indices(document.page_count):
                try:
                    page = document.load_page(index)
                    if index < MAX_TITLE_PAGES:
                        text, lines = _text_and_lines(page)
                        candidate = _title_candidate(lines, index, page.rect.height)
                        if candidate:
                            candidates.append(candidate)
                    else:
                        text = page.get_text("text", flags=fitz.TEXTFLAGS_TEXT, sort=True)[:MAX_PAGE_CHARS]
                    samples.append(text)
                except MemoryError:
                    raise
                except Exception:
                    continue
            sample_text = "\n\n".join(samples)[:MAX_SAMPLE_CHARS]
            if not title and filename_title:
                title, source = filename_title, "filename"
            if not title and candidates:
                title, source = max(candidates)[1], "page_text"
            title = title or "Untitled Document"
            category = (manual_category if manual_category in KNOWN_CATEGORIES
                        else classify_category(title, sample_text, filename))
            cover, cover_index = _render_cover(document) if include_cover else (None, None)
            terms = _TERMS.get(category, {})
            topics = tuple(term for term in sorted(terms, key=terms.get, reverse=True)
                           if len(term) > 3 and _matches(term, sample_text))[:5]
            words = len(re.findall(r"\b[^\W\d_]+\b", sample_text))
            complete_sample = (len(samples) == document.page_count and all(
                page.strip() and len(page) < MAX_PAGE_CHARS for page in samples) and len(sample_text) < MAX_SAMPLE_CHARS)
            return PDFAnalysis(
                title=title, author=_author(metadata.get("author", "")),
                category=category, page_count=document.page_count,
                description=build_description(title, category, sample_text, document.page_count),
                sample_text=sample_text, title_source=source,
                cover_bytes=cover, cover_page_index=cover_index,
                file_size=path.stat().st_size,
                facts=_declared_facts(document, metadata), topics=topics,
                reading_minutes=math.ceil(words / 200) if complete_sample and words >= 180 else None,
            )
    except (PDFAnalysisError, MemoryError):
        raise
    except Exception as error:
        raise PDFAnalysisError("The PDF could not be read. Upload an accessible PDF document.") from error


def _stage_input(source, folder, limit):
    if isinstance(source, Path):
        path = source.resolve()
        if path.stat().st_size > limit:
            raise PDFAnalysisError("The PDF exceeds the maximum size for this operation.", 413)
        with path.open("rb") as current:
            if not current.read(5).startswith(b"%PDF-"):
                raise PDFAnalysisError("Choose a readable PDF document.")
        return path

    stream = BytesIO(source) if isinstance(source, bytes) else source
    start = stream.tell()
    path = folder / "input.pdf"
    try:
        remaining = stream.seek(0, os.SEEK_END) - start
        if remaining > limit:
            raise PDFAnalysisError("The PDF exceeds the maximum size for this operation.", 413)
        if disk_usage(folder).free < remaining + SCRATCH_HEADROOM:
            raise PDFAnalysisError("PDF analysis storage is temporarily busy. Try again shortly.", 503)
        stream.seek(start)
        header = stream.read(5)
        if header != b"%PDF-":
            raise PDFAnalysisError("Choose a readable PDF document.")
        size = len(header)
        if size > limit:
            raise PDFAnalysisError("The PDF exceeds the maximum size for this operation.", 413)
        with path.open("xb") as staged:
            staged.write(header)
            while chunk := stream.read(min(MIB, limit - size + 1)):
                size += len(chunk)
                if size > limit:
                    raise PDFAnalysisError("The PDF exceeds the maximum size for this operation.", 413)
                staged.write(chunk)
    finally:
        stream.seek(start)
    return path


def _extract_in_worker(path, folder, settings):
    result_path = folder / "analysis.json"
    child_env = {key: os.environ[key] for key in ("SYSTEMROOT", "WINDIR") if key in os.environ}
    child_env.update(TMP=str(folder), TEMP=str(folder), TMPDIR=str(folder), HOME=str(folder), USERPROFILE=str(folder))
    try:
        result = subprocess.run([sys.executable, "-I", "-B", str(_WORKER), str(path), str(result_path)],
                                input=json.dumps(settings, ensure_ascii=False).encode("utf-8", errors="replace"),
                                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                cwd=folder, env=child_env, timeout=WORKER_WALL_SECONDS)
    except subprocess.TimeoutExpired as error:
        raise PDFAnalysisError("PDF analysis timed out. Try a smaller or simpler PDF.", 422) from error
    if result.returncode == EXIT_LIMIT_SETUP:
        raise PDFAnalysisError("PDF analysis is temporarily unavailable.", 503)
    if result.returncode != 0:
        raise PDFAnalysisError("PDF analysis could not finish safely. Try a smaller or simpler PDF.", 422)
    try:
        with result_path.open("rb") as output:
            encoded = output.read(MAX_RESULT_BYTES + 1)
        if len(encoded) > MAX_RESULT_BYTES:
            raise ValueError("Result exceeds the response limit")
        report = json.loads(encoded)
        if "analysis" not in report:
            raise PDFAnalysisError(report["message"], report["status"])
        data = report["analysis"]
        if data["cover_bytes"] is not None:
            data["cover_bytes"] = b64decode(data["cover_bytes"], validate=True)
        data["facts"] = tuple(tuple(fact) for fact in data["facts"])
        data["topics"] = tuple(data["topics"])
        return PDFAnalysis(**data)
    except PDFAnalysisError:
        raise
    except (OSError, KeyError, TypeError, ValueError) as error:
        raise PDFAnalysisError("PDF analysis could not be confirmed. Try again shortly.", 503) from error


@contextmanager
def _analysis_scratch():
    scratch = TemporaryDirectory(prefix="docodive-analysis-")
    try:
        yield Path(scratch.name).resolve()
    finally:
        for delay in (0.05, 0.15, 0.4, None):
            try:
                scratch.cleanup()
                break
            except PermissionError as error:
                # Windows can release the terminated child's directory handle asynchronously.
                if getattr(error, "winerror", None) != 32 or delay is None:
                    raise
                sleep(delay)


def analyze_pdf(source, filename="", *, manual_category="", include_cover=False, max_bytes=MAX_PDF_BYTES):
    """Analyze a server-staged path, a seekable upload or PDF bytes in one bounded child."""
    if not _PARSER_SLOT.acquire(blocking=False):
        raise PDFAnalysisError("PDF analysis is busy. Try again shortly.", 503)
    try:
        with _analysis_scratch() as folder:
            path = _stage_input(source, folder, min(max_bytes, MAX_PDF_BYTES))
            if disk_usage(folder).free < SCRATCH_HEADROOM:
                raise PDFAnalysisError("PDF analysis storage is temporarily busy. Try again shortly.", 503)
            settings = dict(filename=str(filename)[:512], manual_category=str(manual_category)[:255],
                            include_cover=bool(include_cover))
            return _extract_in_worker(path, folder, settings)
    except OSError as error:
        raise PDFAnalysisError("PDF analysis is temporarily unavailable.", 503) from error
    finally:
        _PARSER_SLOT.release()


def generate_pdf_cover(pdf_bytes):
    """Compatibility helper: return RGB PNG bytes, or None when no cover is usable."""
    try:
        return analyze_pdf(pdf_bytes, include_cover=True).cover_bytes
    except PDFAnalysisError:
        return None
