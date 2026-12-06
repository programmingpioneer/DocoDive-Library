"""Private E3 assessment service behind the existing reader session boundary."""

from dataclasses import dataclass
from datetime import datetime, timezone
import json
import re
from secrets import token_hex

from verified_activity import record_assessment_submission


class AssessmentError(Exception):
    def __init__(self, message, status):
        super().__init__(message)
        self.status = status


@dataclass(frozen=True)
class ReaderSession:
    """Reader identity and version already established by the host session."""

    user_id: int
    version: int


@dataclass(frozen=True)
class Question:
    key: str
    revision: int
    prompt: str
    choices: tuple[str, ...]
    correct_index: int
    explanation: str

    def snapshot(self):
        options = [{"id": f"{self.key}-{index}", "label": label}
                   for index, label in enumerate(self.choices)]
        return {
            "id": self.key, "revision": self.revision, "prompt": self.prompt, "options": options,
            "correct": options[self.correct_index]["id"], "explanation": self.explanation,
        }


@dataclass(frozen=True)
class Blueprint:
    key: str
    revision: int
    questions: tuple[Question, ...]


# Original pilot questions aligned with Python Beginner lesson 2. The public
# practice bank exposes its answers and is deliberately not used for grading.
PYTHON_VARIABLES = Blueprint("python-variables", 1, (
    Question("assign-value", 1, "Which line assigns the integer 7 to count?",
             ("count = 7", "count == 7", 'count = "7"', "7 = count"), 0,
             "A single equals sign assigns a value. The unquoted 7 is an integer."),
    Question("quoted-number", 1, 'What type is the value assigned by code = "507"?',
             ("int", "str", "float", "bool"), 1,
             "Quotation marks make 507 text, even though its characters are digits."),
    Question("replace-value", 1, "After size = 3 and then size = 8, what value does size hold?",
             ("3", "11", "8", "None"), 2,
             "The second assignment updates the name size so that it refers to 8."),
    Question("choose-name", 1, "Which is a valid Python variable name?",
             ("unit-price", "3units", "unit price", "unit_price"), 3,
             "A variable name can contain an underscore and cannot start with a digit."),
))

_FIELDS = "id,blueprint_key,blueprint_revision,snapshot,answers,edit_version,result"
_TOKEN = re.compile(r"[a-f0-9]{32}")
_PUBLIC_QUESTION_KEYS = ("id", "revision", "prompt", "options")
_SCORING_VERSION = 1
_SNAPSHOT_LIMIT = 8192
_ANSWER_LIMIT = 1024
_RESULT_LIMIT = 8192


def _bounded_json(value, limit):
    encoded = json.dumps(value, sort_keys=True)
    if len(encoded.encode("utf-8")) > limit:
        raise AssessmentError("This assessment revision is unavailable.", 503)
    return encoded


def _read_payload(encoded, limit):
    if not isinstance(encoded, str) or not 1 <= len(encoded.encode("utf-8")) <= limit:
        raise AssessmentError("This assessment revision is unavailable.", 503)
    try:
        payload = json.loads(encoded)
    except (ValueError, RecursionError):
        raise AssessmentError("This assessment revision is unavailable.", 503) from None
    if not isinstance(payload, dict):
        raise AssessmentError("This assessment revision is unavailable.", 503)
    return payload


def _snapshot(blueprint):
    questions = blueprint.questions
    if (len(questions) != 4 or len({question.key for question in questions}) != len(questions)
            or not re.fullmatch(r"[a-z0-9-]{1,64}", blueprint.key)
            or not 1 <= blueprint.revision <= 2**32 - 1
            or any(not re.fullmatch(r"[a-z0-9-]{1,40}", item.key)
                   or not 1 <= item.revision <= 2**32 - 1
                   or len(item.choices) != 4 or len(set(item.choices)) != 4
                   or not 0 <= item.correct_index < 4
                   or not item.prompt.strip() or not item.explanation.strip()
                   or any(not choice.strip() for choice in item.choices)
                   for item in questions)):
        raise AssessmentError("This assessment revision is unavailable.", 503)
    return _bounded_json({
        "scoring_version": _SCORING_VERSION,
        "questions": [question.snapshot() for question in questions],
    }, _SNAPSHOT_LIMIT)


def _view(row):
    attempt, key, revision, snapshot, answers, version, result = row
    return {
        "id": attempt, "blueprint": key, "revision": revision, "version": version,
        "questions": [{field: item[field] for field in _PUBLIC_QUESTION_KEYS}
                      for item in _read_payload(snapshot, _SNAPSHOT_LIMIT)["questions"]],
        "answers": _read_payload(answers, _ANSWER_LIMIT),
        "result": _read_payload(result, _RESULT_LIMIT) if result is not None else None,
    }


def _grade(snapshot, answers):
    if snapshot["scoring_version"] != _SCORING_VERSION:
        raise AssessmentError("Scoring is unavailable for this assessment revision.", 503)
    questions = snapshot["questions"]
    items = []
    correct = incorrect = skipped = 0
    for item in questions:
        answer = answers.get(item["id"])
        if answer is None:
            skipped += 1
            state = "skipped"
        elif answer == item["correct"]:
            correct += 1
            state = "correct"
        else:
            incorrect += 1
            state = "incorrect"
        items.append({"id": item["id"], "state": state, "explanation": item["explanation"]})
    return {
        "scoring_version": snapshot["scoring_version"], "correct": correct, "incorrect": incorrect,
        "skipped": skipped, "score": {"earned": correct, "available": len(questions)},
        "answered_accuracy": {"correct": correct, "answered": correct + incorrect}
        if correct + incorrect else None,
        "items": items,
    }


def _require_reader(cursor, reader):
    if (not isinstance(reader, ReaderSession) or type(reader.user_id) is not int or reader.user_id <= 0
            or type(reader.version) is not int or reader.version < 0):
        raise AssessmentError("Sign in to open your assessment.", 401)
    # Follow account lifecycle lock order. Recheck session version under lock
    # after acquiring the user row, including when there was no deletion row.
    cursor.execute("SELECT status FROM account_deletions WHERE user_id=%s FOR UPDATE", (reader.user_id,))
    deletion = cursor.fetchone()
    cursor.execute("SELECT verified FROM users WHERE id=%s FOR UPDATE", (reader.user_id,))
    user = cursor.fetchone()
    cursor.execute("SELECT session_version FROM account_security WHERE user_id=%s FOR UPDATE", (reader.user_id,))
    security = cursor.fetchone()
    if (not user or reader.version != (security[0] if security else 0)
            or (deletion and deletion[0] in ("requested", "approved", "deleted"))):
        raise AssessmentError("Sign in again to open your assessment.", 401)
    if not user[0]:
        raise AssessmentError("Verify your reader account to continue.", 403)


def _owned_row(cursor, reader, attempt_id):
    if isinstance(attempt_id, str) and _TOKEN.fullmatch(attempt_id):
        cursor.execute(
            f"SELECT {_FIELDS} FROM assessment_attempts WHERE id=%s AND user_id=%s FOR UPDATE",
            (attempt_id, reader.user_id),
        )
        row = cursor.fetchone()
        if row:
            return row
    raise AssessmentError("Assessment not found.", 404)


def _check_version(row, version):
    if type(version) is not int or version < 0:
        raise AssessmentError("Invalid answer version.", 400)
    if row[5] != version:
        raise AssessmentError("This attempt changed. Reopen it before continuing.", 409)


class AssessmentPilot:
    def __init__(self, store, *, clock=None, blueprint=PYTHON_VARIABLES):
        self.store = store
        self.clock = clock or (lambda: datetime.now(timezone.utc))
        self.blueprint = blueprint

    def _utc(self):
        return self.clock().astimezone(timezone.utc).replace(tzinfo=None)

    def start(self, reader, request_key):
        if not isinstance(request_key, str) or not _TOKEN.fullmatch(request_key):
            raise AssessmentError("Invalid start request.", 400)
        with self.store.transaction() as cur:
            _require_reader(cur, reader)
            cur.execute(
                f"SELECT {_FIELDS} FROM assessment_attempts WHERE user_id=%s AND start_key=%s FOR UPDATE",
                (reader.user_id, request_key),
            )
            previous = cur.fetchone()
            if previous:
                return _view(previous)
            cur.execute(
                "SELECT id FROM assessment_attempts WHERE user_id=%s AND submitted_at IS NULL LIMIT 1 FOR UPDATE",
                (reader.user_id,),
            )
            if cur.fetchone():
                raise AssessmentError("Resume your open assessment before starting another.", 409)
            blueprint = self.blueprint
            attempt_id = token_hex(16)
            snapshot = _snapshot(blueprint)
            cur.execute(
                "INSERT INTO assessment_attempts "
                "(id,user_id,start_key,blueprint_key,blueprint_revision,snapshot,answers,edit_version,created_at) "
                "VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)",
                (attempt_id, reader.user_id, request_key, blueprint.key, blueprint.revision,
                 snapshot, "{}", 0, self._utc()),
            )
            return _view((attempt_id, blueprint.key, blueprint.revision, snapshot, "{}", 0, None))

    def resume(self, reader, attempt_id):
        with self.store.transaction() as cur:
            _require_reader(cur, reader)
            return _view(_owned_row(cur, reader, attempt_id))

    def resume_open(self, reader):
        with self.store.transaction() as cur:
            _require_reader(cur, reader)
            cur.execute(
                f"SELECT {_FIELDS} FROM assessment_attempts WHERE user_id=%s AND submitted_at IS NULL "
                "LIMIT 1 FOR UPDATE",
                (reader.user_id,),
            )
            row = cur.fetchone()
            return _view(row) if row else None

    def save(self, reader, attempt_id, version, question_id, option_id):
        with self.store.transaction() as cur:
            _require_reader(cur, reader)
            row = _owned_row(cur, reader, attempt_id)
            _check_version(row, version)
            if row[6] is not None:
                raise AssessmentError("This assessment has already been submitted.", 409)
            questions = _read_payload(row[3], _SNAPSHOT_LIMIT)["questions"]
            question = next((item for item in questions if item["id"] == question_id), None)
            if question is None or (option_id is not None and
                                    not any(option["id"] == option_id for option in question["options"])):
                raise AssessmentError("Choose an answer for this question.", 400)
            answers = _read_payload(row[4], _ANSWER_LIMIT)
            if option_id is None:
                answers.pop(question_id, None)
            else:
                answers[question_id] = option_id
            data = _bounded_json(answers, _ANSWER_LIMIT)
            if data == row[4]:
                return _view(row)
            cur.execute(
                "UPDATE assessment_attempts SET answers=%s,edit_version=edit_version+1 WHERE id=%s AND user_id=%s",
                (data, attempt_id, reader.user_id),
            )
            return _view((*row[:4], data, version + 1, None))

    def submit(self, reader, attempt_id, version):
        with self.store.transaction() as cur:
            _require_reader(cur, reader)
            row = _owned_row(cur, reader, attempt_id)
            if row[6] is not None:
                return _view(row)
            _check_version(row, version)
            snapshot = _read_payload(row[3], _SNAPSHOT_LIMIT)
            answers = _read_payload(row[4], _ANSWER_LIMIT)
            result = _bounded_json(_grade(snapshot, answers), _RESULT_LIMIT)
            submitted_at = self._utc()
            cur.execute(
                "UPDATE assessment_attempts SET result=%s,submitted_at=%s,edit_version=edit_version+1 "
                "WHERE id=%s AND user_id=%s",
                (result, submitted_at, attempt_id, reader.user_id),
            )
            record_assessment_submission(cur, user_id=reader.user_id, attempt_id=attempt_id,
                                         revision=row[2], occurred_at=submitted_at)
            return _view((*row[:5], version + 1, result))
