"""Local CFA study site: password gate, source content, and saved practice state.

Uses only the Python standard library. Generate the content JSON files with
build_notes.py and build_questions.py before starting the server.
"""

from __future__ import annotations

import argparse
import base64
import binascii
from collections import defaultdict, deque
from contextlib import contextmanager
from datetime import datetime, timezone
import hashlib
import hmac
from http import HTTPStatus
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import mimetypes
import os
from pathlib import Path
import secrets
import sqlite3
import threading
import time
from urllib.parse import parse_qs, unquote, urlsplit


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DATA_DIR = HERE / "data"
STATIC_DIR = HERE / "static"
PICTURES_DIR = ROOT / "extracted_files" / "pictures"
SESSION_NAME = "cfa_session"
SESSION_SECONDS = 7 * 24 * 60 * 60
MAX_BODY_BYTES = 64 * 1024


def read_json(path: Path):
    if not path.exists():
        raise FileNotFoundError(f"Missing {path}. Run the website content builders first.")
    return json.loads(path.read_text(encoding="utf-8"))


class StudyData:
    def __init__(self, data_dir: Path = DATA_DIR):
        notes = read_json(data_dir / "notes.json")
        questions = read_json(data_dir / "questions.json")
        exam_path = data_dir / "exam_questions.json"
        if exam_path.exists():
            exam_questions = read_json(exam_path)
            if not isinstance(exam_questions, list):
                raise ValueError("Exam question JSON must contain a list")
            questions += exam_questions
        if not isinstance(notes, list) or not isinstance(questions, list):
            raise ValueError("Content JSON files must contain lists")
        self.notes = {note["id"]: note for note in notes}
        self.questions = {question["id"]: question for question in questions}
        if len(self.notes) != len(notes) or len(self.questions) != len(questions):
            raise ValueError("Duplicate note or question IDs")
        self.question_order = questions
        self.banks = self._build_banks(questions)
        self.note_catalog = [
            {
                "id": note["id"],
                "title": note["title"],
                "sections": [
                    {
                        "id": section["id"],
                        "title": section["title"],
                        "pages": [
                            {"number": page["number"], "title": page["title"]}
                            for page in section["pages"]
                        ],
                    }
                    for section in note["sections"]
                ],
            }
            for note in notes
        ]

    @staticmethod
    def _build_banks(questions: list[dict]) -> list[dict]:
        banks: dict[str, dict] = {}
        section_maps: dict[str, dict[str, dict]] = defaultdict(dict)
        for question in questions:
            bank_id = question["bank_id"]
            section_id = question["section_id"]
            if bank_id not in banks:
                banks[bank_id] = {
                    "id": bank_id,
                    "title": question["bank_title"],
                    "collection": question.get("collection", "tests"),
                    "sections": [],
                    "count": 0,
                }
            bank = banks[bank_id]
            if bank["collection"] != question.get("collection", "tests"):
                raise ValueError(f"Question bank {bank_id} spans collections")
            if section_id not in section_maps[bank_id]:
                section = {
                    "id": section_id,
                    "title": question["section_title"],
                    "count": 0,
                }
                section_maps[bank_id][section_id] = section
                bank["sections"].append(section)
            section_maps[bank_id][section_id]["count"] += 1
            bank["count"] += 1
        return list(banks.values())


class ProgressStore:
    def __init__(self, path: Path):
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.connect() as db:
            db.executescript(
                """
                CREATE TABLE IF NOT EXISTS attempts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    question_id TEXT NOT NULL,
                    choice TEXT,
                    response_text TEXT,
                    correct INTEGER,
                    correct_key TEXT,
                    created_at TEXT NOT NULL
                );
                CREATE INDEX IF NOT EXISTS attempts_question_idx
                    ON attempts(question_id, id DESC);
                CREATE TABLE IF NOT EXISTS wrong_questions (
                    question_id TEXT PRIMARY KEY,
                    first_wrong_at TEXT NOT NULL,
                    last_wrong_at TEXT NOT NULL
                );
                """
            )

    @contextmanager
    def connect(self):
        db = sqlite3.connect(self.path, timeout=10)
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA busy_timeout=10000")
        try:
            yield db
            db.commit()
        except Exception:
            db.rollback()
            raise
        finally:
            db.close()

    def counts(self) -> dict:
        with self.connect() as db:
            attempts = db.execute("SELECT COUNT(*) FROM attempts").fetchone()[0]
            answered = db.execute(
                "SELECT COUNT(DISTINCT question_id) FROM attempts"
            ).fetchone()[0]
            wrong = db.execute("SELECT COUNT(*) FROM wrong_questions").fetchone()[0]
        return {"attempts": attempts, "answered": answered, "wrong": wrong}

    def latest_attempts(self) -> dict[str, dict]:
        latest = {}
        with self.connect() as db:
            rows = db.execute("SELECT * FROM attempts ORDER BY id DESC").fetchall()
        for row in rows:
            if row["question_id"] not in latest:
                latest[row["question_id"]] = dict(row)
        return latest

    def add_attempt(
        self, question_id: str, choice: str | None, response_text: str | None,
        correct: bool | None, correct_key: str | None,
    ) -> dict:
        now = datetime.now(timezone.utc).isoformat(timespec="seconds")
        with self.connect() as db:
            cursor = db.execute(
                """INSERT INTO attempts
                   (question_id, choice, response_text, correct, correct_key, created_at)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (
                    question_id,
                    choice,
                    response_text,
                    None if correct is None else int(correct),
                    correct_key,
                    now,
                ),
            )
            if correct is False:
                db.execute(
                    """INSERT INTO wrong_questions
                       (question_id, first_wrong_at, last_wrong_at)
                       VALUES (?, ?, ?)
                       ON CONFLICT(question_id) DO UPDATE SET
                           last_wrong_at=excluded.last_wrong_at""",
                    (question_id, now, now),
                )
            attempt_id = cursor.lastrowid
        return {
            "id": attempt_id,
            "question_id": question_id,
            "choice": choice,
            "response_text": response_text,
            "correct": correct,
            "correct_key": correct_key,
            "created_at": now,
        }

    def wrong_ids(self) -> list[str]:
        with self.connect() as db:
            rows = db.execute(
                "SELECT question_id FROM wrong_questions ORDER BY last_wrong_at DESC, question_id"
            ).fetchall()
        return [row["question_id"] for row in rows]

    def grade_latest_attempt(self, question_id: str, correct: bool) -> dict | None:
        """Save the learner's review of an answer without changing older attempts."""
        now = datetime.now(timezone.utc).isoformat(timespec="seconds")
        with self.connect() as db:
            row = db.execute(
                "SELECT * FROM attempts WHERE question_id=? ORDER BY id DESC LIMIT 1",
                (question_id,),
            ).fetchone()
            if row is None:
                return None
            db.execute("UPDATE attempts SET correct=? WHERE id=?", (int(correct), row["id"]))
            if not correct:
                db.execute(
                    """INSERT INTO wrong_questions
                       (question_id, first_wrong_at, last_wrong_at)
                       VALUES (?, ?, ?)
                       ON CONFLICT(question_id) DO UPDATE SET
                           last_wrong_at=excluded.last_wrong_at""",
                    (question_id, now, now),
                )
            result = dict(row)
            result["correct"] = int(correct)
            return result

    def remove_wrong(self, question_id: str) -> None:
        with self.connect() as db:
            db.execute("DELETE FROM wrong_questions WHERE question_id=?", (question_id,))

    def history(self) -> list[dict]:
        with self.connect() as db:
            rows = db.execute(
                "SELECT * FROM attempts ORDER BY id DESC"
            ).fetchall()
        return [dict(row) for row in rows]


def load_or_create_secret(path: Path) -> bytes:
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        return path.read_bytes()
    except FileNotFoundError:
        secret = secrets.token_bytes(32)
        try:
            fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        except FileExistsError:
            return path.read_bytes()
        with os.fdopen(fd, "wb") as file:
            file.write(secret)
        return secret


def configured_password(data_dir: Path) -> str:
    password = os.environ.get("CFA_SITE_PASSWORD")
    if password is None:
        password_file = data_dir / ".site_password"
        try:
            password = password_file.read_text(encoding="utf-8").rstrip("\r\n")
        except FileNotFoundError:
            raise SystemExit(
                "Set CFA_SITE_PASSWORD or create website/data/.site_password before starting the site"
            ) from None
    if not password:
        raise SystemExit("The site password cannot be empty")
    return password


def make_session(secret: bytes) -> str:
    payload = base64.urlsafe_b64encode(
        f"v1:{int(time.time()) + SESSION_SECONDS}".encode("ascii")
    ).rstrip(b"=").decode("ascii")
    signature = hmac.new(secret, payload.encode("ascii"), hashlib.sha256).hexdigest()
    return f"{payload}.{signature}"


def valid_session(secret: bytes, token: str) -> bool:
    try:
        payload, signature = token.rsplit(".", 1)
        expected = hmac.new(secret, payload.encode("ascii"), hashlib.sha256).hexdigest()
        if not hmac.compare_digest(expected, signature):
            return False
        padded = payload + "=" * (-len(payload) % 4)
        version, expiry = base64.urlsafe_b64decode(padded).decode("ascii").split(":", 1)
        return version == "v1" and int(expiry) > int(time.time())
    except (ValueError, UnicodeError, binascii.Error):
        return False


class StudyServer(ThreadingHTTPServer):
    daemon_threads = True

    def __init__(self, address, handler, *, data: StudyData,
                 store: ProgressStore, password: str, secret: bytes):
        super().__init__(address, handler)
        self.data = data
        self.store = store
        self.password = password
        self.secret = secret
        self.failed_logins: dict[str, deque[float]] = defaultdict(deque)
        self.login_lock = threading.Lock()


class Handler(BaseHTTPRequestHandler):
    server: StudyServer

    def log_message(self, fmt: str, *args) -> None:
        print(f"{self.address_string()} - {fmt % args}")

    def send_bytes(self, body: bytes, content_type: str, status: int = 200,
                   extra_headers: dict[str, str] | None = None) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cache-Control", "no-store")
        if extra_headers:
            for key, value in extra_headers.items():
                self.send_header(key, value)
        self.end_headers()
        self.wfile.write(body)

    def send_json(self, payload, status: int = 200,
                  extra_headers: dict[str, str] | None = None) -> None:
        self.send_bytes(
            json.dumps(payload, ensure_ascii=False).encode("utf-8"),
            "application/json; charset=utf-8", status, extra_headers,
        )

    def error_json(self, message: str, status: int) -> None:
        self.send_json({"error": message}, status)

    def authenticated(self) -> bool:
        cookie = SimpleCookie()
        try:
            cookie.load(self.headers.get("Cookie", ""))
            token = cookie[SESSION_NAME].value if SESSION_NAME in cookie else ""
        except Exception:
            return False
        return bool(token and valid_session(self.server.secret, token))

    def require_auth(self) -> bool:
        if self.authenticated():
            return True
        self.error_json("Login required", HTTPStatus.UNAUTHORIZED)
        return False

    def read_json_body(self) -> dict | None:
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            self.error_json("Invalid request length", HTTPStatus.BAD_REQUEST)
            return None
        if length < 0 or length > MAX_BODY_BYTES:
            self.error_json("Request body too large", HTTPStatus.REQUEST_ENTITY_TOO_LARGE)
            return None
        if "application/json" not in self.headers.get("Content-Type", ""):
            self.error_json("JSON request required", HTTPStatus.UNSUPPORTED_MEDIA_TYPE)
            return None
        try:
            value = json.loads(self.rfile.read(length))
        except (json.JSONDecodeError, UnicodeError):
            self.error_json("Invalid JSON", HTTPStatus.BAD_REQUEST)
            return None
        if not isinstance(value, dict):
            self.error_json("Expected a JSON object", HTTPStatus.BAD_REQUEST)
            return None
        return value

    def public_question(self, question: dict, latest: dict[str, dict],
                        exam: bool = False) -> dict:
        fields = (
            "id", "collection", "bank_id", "bank_title", "section_id", "section_title",
            "group_id", "group_title", "context_html", "number", "prompt_html",
            "options", "grading_status",
        )
        public = {key: question.get(key) for key in fields}
        last = latest.get(question["id"])
        if last and not exam:
            public["last_attempt"] = self.attempt_for_client(last)
            public["correct_key"] = question.get("correct_key")
            public["solution_html"] = question.get("solution_html", "")
        return public

    @staticmethod
    def attempt_for_client(row: dict) -> dict:
        result = {key: row.get(key) for key in (
            "id", "question_id", "choice", "response_text", "correct", "correct_key", "created_at"
        )}
        if result["correct"] is not None:
            result["correct"] = bool(result["correct"])
        return result

    def do_GET(self) -> None:
        parsed = urlsplit(self.path)
        path = unquote(parsed.path)
        if path == "/api/session":
            self.send_json({"authenticated": self.authenticated()})
            return
        if path == "/" or path.startswith("/static/"):
            self.serve_static(path)
            return
        if path.startswith("/pictures/"):
            if self.require_auth():
                self.serve_picture(path)
            return
        if not path.startswith("/api/"):
            self.error_json("Not found", HTTPStatus.NOT_FOUND)
            return
        if not self.require_auth():
            return
        if path == "/api/catalog":
            self.send_json({
                "notes": self.server.data.note_catalog,
                "banks": self.server.data.banks,
                "stats": self.server.store.counts(),
            })
        elif path.startswith("/api/notes/"):
            note_id = path[len("/api/notes/"):]
            note = self.server.data.notes.get(note_id)
            if note is None:
                self.error_json("Unknown note", HTTPStatus.NOT_FOUND)
            else:
                self.send_json(note)
        elif path == "/api/questions":
            query = parse_qs(parsed.query)
            bank_id = query.get("bank_id", [None])[0]
            section_id = query.get("section_id", [None])[0]
            latest = self.server.store.latest_attempts()
            questions = [
                self.public_question(q, latest)
                for q in self.server.data.question_order
                if (bank_id is None or q["bank_id"] == bank_id)
                and (section_id is None or q["section_id"] == section_id)
            ]
            self.send_json({"questions": questions})
        elif path == "/api/wrong":
            exam = parse_qs(parsed.query).get("exam", ["0"])[0] == "1"
            latest = self.server.store.latest_attempts()
            questions = [
                self.public_question(self.server.data.questions[qid], latest, exam=exam)
                for qid in self.server.store.wrong_ids()
                if qid in self.server.data.questions
            ]
            self.send_json({"questions": questions})
        elif path == "/api/history":
            attempts = []
            for row in self.server.store.history():
                question = self.server.data.questions.get(row["question_id"])
                attempt = self.attempt_for_client(row)
                attempt.update({
                    "question_title": f"Question {question.get('number', '')}" if question else row["question_id"],
                    "bank_title": question.get("bank_title", "") if question else "",
                    "section_title": question.get("section_title", "") if question else "",
                })
                attempts.append(attempt)
            self.send_json({"attempts": attempts})
        else:
            self.error_json("Not found", HTTPStatus.NOT_FOUND)

    def do_POST(self) -> None:
        path = unquote(urlsplit(self.path).path)
        if path == "/api/login":
            body = self.read_json_body()
            if body is not None:
                self.login(body)
            return
        if not self.require_auth():
            return
        if path == "/api/logout":
            self.send_json({"ok": True}, extra_headers={
                "Set-Cookie": f"{SESSION_NAME}=; Path=/; HttpOnly; SameSite=Lax; Max-Age=0"
            })
            return
        body = self.read_json_body()
        if body is None:
            return
        if path == "/api/answers":
            self.submit_answer(body)
        elif path == "/api/self-grade":
            self.self_grade(body)
        elif path == "/api/reveal":
            question_id = body.get("question_id")
            question = self.server.data.questions.get(question_id) if isinstance(question_id, str) else None
            if question is None:
                self.error_json("Unknown question", HTTPStatus.NOT_FOUND)
            elif question.get("grading_status") == "graded":
                self.error_json("Choose an answer first", HTTPStatus.CONFLICT)
            else:
                self.send_json({"solution_html": question.get("solution_html", "")})
        else:
            self.error_json("Not found", HTTPStatus.NOT_FOUND)

    def do_DELETE(self) -> None:
        path = unquote(urlsplit(self.path).path)
        if not self.require_auth():
            return
        if not path.startswith("/api/wrong/"):
            self.error_json("Not found", HTTPStatus.NOT_FOUND)
            return
        question_id = path[len("/api/wrong/"):]
        if question_id not in self.server.data.questions:
            self.error_json("Unknown question", HTTPStatus.NOT_FOUND)
            return
        self.server.store.remove_wrong(question_id)
        self.send_json({"ok": True, "wrong_count": self.server.store.counts()["wrong"]})

    def login(self, body: dict) -> None:
        password = body.get("password")
        if not isinstance(password, str):
            self.error_json("Password required", HTTPStatus.BAD_REQUEST)
            return
        client = self.client_address[0]
        now = time.monotonic()
        with self.server.login_lock:
            failed = self.server.failed_logins[client]
            while failed and now - failed[0] > 60:
                failed.popleft()
            if len(failed) >= 10:
                self.error_json("Try again in a minute", HTTPStatus.TOO_MANY_REQUESTS)
                return
            correct = hmac.compare_digest(password, self.server.password)
            if not correct:
                failed.append(now)
            else:
                failed.clear()
        if not correct:
            self.error_json("Incorrect password", HTTPStatus.UNAUTHORIZED)
            return
        token = make_session(self.server.secret)
        cookie = (
            f"{SESSION_NAME}={token}; Path=/; HttpOnly; SameSite=Lax; "
            f"Max-Age={SESSION_SECONDS}"
        )
        if self.headers.get("X-Forwarded-Proto", "").lower() == "https":
            cookie += "; Secure"
        self.send_json({"ok": True}, extra_headers={"Set-Cookie": cookie})

    def submit_answer(self, body: dict) -> None:
        question_id = body.get("question_id")
        question = self.server.data.questions.get(question_id) if isinstance(question_id, str) else None
        if question is None:
            self.error_json("Unknown question", HTTPStatus.NOT_FOUND)
            return
        options = question.get("options") or []
        choice = body.get("choice")
        response_text = body.get("text")
        if choice is not None:
            if not isinstance(choice, str):
                self.error_json("Invalid choice", HTTPStatus.BAD_REQUEST)
                return
            choice = choice.strip().upper()
            if choice not in {option["key"] for option in options}:
                self.error_json("Choice is not an option", HTTPStatus.BAD_REQUEST)
                return
            response_text = None
        elif isinstance(response_text, str):
            response_text = response_text.strip()
            if not response_text or len(response_text) > 50_000 or options:
                self.error_json("A written answer is required", HTTPStatus.BAD_REQUEST)
                return
        else:
            self.error_json("Answer required", HTTPStatus.BAD_REQUEST)
            return
        grading_status = question.get("grading_status")
        correct_key = question.get("correct_key") if grading_status == "graded" else None
        if grading_status == "graded" and choice is None:
            self.error_json("Choose an option", HTTPStatus.BAD_REQUEST)
            return
        correct = (choice == correct_key) if correct_key is not None else None
        attempt = self.server.store.add_attempt(
            question_id, choice, response_text, correct, correct_key
        )
        self.send_json({
            "correct": correct,
            "correct_key": correct_key,
            "solution_html": question.get("solution_html", ""),
            "attempt": attempt,
            "wrong_count": self.server.store.counts()["wrong"],
        })

    def self_grade(self, body: dict) -> None:
        question_id = body.get("question_id")
        correct = body.get("correct")
        question = self.server.data.questions.get(question_id) if isinstance(question_id, str) else None
        if question is None:
            self.error_json("Unknown question", HTTPStatus.NOT_FOUND)
            return
        if question.get("grading_status") == "graded":
            self.error_json("This question is graded automatically", HTTPStatus.CONFLICT)
            return
        if not isinstance(correct, bool):
            self.error_json("Choose correct or incorrect", HTTPStatus.BAD_REQUEST)
            return
        attempt = self.server.store.grade_latest_attempt(question_id, correct)
        if attempt is None:
            self.error_json("Answer the question before reviewing it", HTTPStatus.CONFLICT)
            return
        self.send_json({
            "correct": correct,
            "attempt": self.attempt_for_client(attempt),
            "wrong_count": self.server.store.counts()["wrong"],
        })

    def serve_static(self, path: str) -> None:
        if path == "/":
            file = STATIC_DIR / "index.html"
        else:
            relative = path[len("/static/"):]
            file = (STATIC_DIR / relative).resolve()
            if not file.is_relative_to(STATIC_DIR.resolve()):
                self.error_json("Not found", HTTPStatus.NOT_FOUND)
                return
        if not file.is_file():
            self.error_json("Not found", HTTPStatus.NOT_FOUND)
            return
        mime = mimetypes.guess_type(file)[0] or "application/octet-stream"
        if mime.startswith("text/") or mime in {"application/javascript", "application/json"}:
            mime += "; charset=utf-8"
        self.send_bytes(file.read_bytes(), mime)

    def serve_picture(self, path: str) -> None:
        name = path[len("/pictures/"):]
        if not name:
            self.error_json("Not found", HTTPStatus.NOT_FOUND)
            return
        file = (PICTURES_DIR / name).resolve()
        if not file.is_relative_to(PICTURES_DIR.resolve()):
            self.error_json("Not found", HTTPStatus.NOT_FOUND)
            return
        if not file.is_file():
            self.error_json("Not found", HTTPStatus.NOT_FOUND)
            return
        mime = mimetypes.guess_type(file)[0] or "application/octet-stream"
        if not mime.startswith("image/"):
            self.error_json("Not found", HTTPStatus.NOT_FOUND)
            return
        self.send_bytes(file.read_bytes(), mime)


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the CFA study website")
    parser.add_argument("--host", default="127.0.0.1", help="Listening address")
    parser.add_argument("--port", type=int, default=8000, help="Listening port")
    parser.add_argument("--data-dir", type=Path, default=DATA_DIR,
                        help="Directory containing content JSON and persistent progress")
    args = parser.parse_args()
    password = configured_password(args.data_dir)
    data = StudyData(args.data_dir)
    store = ProgressStore(args.data_dir / "progress.sqlite3")
    secret = load_or_create_secret(args.data_dir / ".session_secret")
    server = StudyServer(
        (args.host, args.port), Handler, data=data, store=store,
        password=password, secret=secret,
    )
    print(f"CFA study site: http://{args.host}:{args.port}")
    print(f"Loaded {len(data.notes)} note books and {len(data.questions)} questions")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
