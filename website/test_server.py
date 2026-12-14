"""Exercise login, grading, answer history, and wrong-question persistence."""

import http.client
import json
from pathlib import Path
import tempfile
import threading
import unittest

from website.server import Handler, ProgressStore, StudyData, StudyServer


class SiteFlowTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        data_dir = Path(self.temp.name)
        (data_dir / "notes.json").write_text(json.dumps([{
            "id": "core-1", "title": "Core 1 notes", "sections": [{
                "id": "section-1", "title": "Section 1", "pages": [
                    {"number": 1, "title": "Page 1", "html": "<p>Content</p>"}
                ],
            }],
        }]), encoding="utf-8")
        (data_dir / "questions.json").write_text(json.dumps([
            {
                "id": "q1", "bank_id": "core-1", "bank_title": "Core 1 tests",
                "section_id": "s1", "section_title": "Section 1",
                "group_id": "g1", "group_title": "Vignette",
                "context_html": "<p>Context</p>", "number": "1",
                "prompt_html": "<p>Choose one.</p>",
                "options": [{"key": "A", "html": "No"}, {"key": "B", "html": "Yes"}],
                "correct_key": "B", "solution_html": "<p>B is correct.</p>",
                "grading_status": "graded",
            },
            {
                "id": "q2", "bank_id": "core-1", "bank_title": "Core 1 tests",
                "section_id": "s1", "section_title": "Section 1",
                "group_id": "g1", "group_title": "Vignette",
                "context_html": "", "number": "2",
                "prompt_html": "<p>Explain.</p>", "options": [],
                "correct_key": None, "solution_html": "<p>Explanation.</p>",
                "grading_status": "ungraded",
            },
        ]), encoding="utf-8")
        (data_dir / "exam_questions.json").write_text(json.dumps([{
            "id": "exam-q1", "collection": "mock-2022-2025",
            "bank_id": "exam1", "bank_title": "2024 mock A",
            "section_id": "exam1-set1", "section_title": "Question Set 1",
            "group_id": "exam1-set1", "group_title": "Question Set 1",
            "context_html": "<p>Case</p>", "number": "1",
            "prompt_html": "<p>Choose one.</p>",
            "options": [{"key": key, "html": key} for key in "ABC"],
            "correct_key": "B", "solution_html": "<p>B is correct.</p>",
            "grading_status": "graded",
        }]), encoding="utf-8")
        self.data = StudyData(data_dir)
        self.store = ProgressStore(data_dir / "progress.sqlite3")
        self.server = StudyServer(
            ("127.0.0.1", 0), Handler, data=self.data, store=self.store,
            password="test-only-password", secret=b"test secret" * 4,
        )
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.cookie = None

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=2)
        self.temp.cleanup()

    def request(self, method, path, body=None, *, with_cookie=True):
        connection = http.client.HTTPConnection("127.0.0.1", self.server.server_port)
        headers = {}
        if body is not None:
            body = json.dumps(body).encode("utf-8")
            headers["Content-Type"] = "application/json"
        if with_cookie and self.cookie:
            headers["Cookie"] = self.cookie
        connection.request(method, path, body=body, headers=headers)
        response = connection.getresponse()
        content = response.read()
        cookie = response.getheader("Set-Cookie")
        if cookie:
            self.cookie = cookie.split(";", 1)[0]
        result = json.loads(content) if content else None
        status = response.status
        connection.close()
        return status, result

    def test_password_answers_and_wrong_exam(self):
        self.assertEqual(self.request("GET", "/api/catalog")[0], 401)
        self.assertEqual(self.request("POST", "/api/login", {"password": "wrong"})[0], 401)
        self.assertEqual(self.request("POST", "/api/login", {"password": "test-only-password"})[0], 200)

        status, catalog = self.request("GET", "/api/catalog")
        self.assertEqual(status, 200)
        self.assertEqual(catalog["banks"][0]["sections"][0]["count"], 2)

        status, listing = self.request("GET", "/api/questions?bank_id=core-1")
        self.assertEqual(status, 200)
        self.assertNotIn("correct_key", listing["questions"][0])
        self.assertNotIn("solution_html", listing["questions"][0])
        self.assertEqual(self.request("POST", "/api/reveal", {"question_id": "q1"})[0], 409)

        status, result = self.request("POST", "/api/answers", {
            "question_id": "q1", "choice": "A"
        })
        self.assertEqual(status, 200)
        self.assertFalse(result["correct"])
        self.assertEqual(result["correct_key"], "B")
        self.assertEqual(result["wrong_count"], 1)

        status, wrong = self.request("GET", "/api/wrong?exam=1")
        self.assertEqual(status, 200)
        self.assertEqual([q["id"] for q in wrong["questions"]], ["q1"])
        self.assertNotIn("correct_key", wrong["questions"][0])

        status, result = self.request("POST", "/api/answers", {
            "question_id": "q1", "choice": "B"
        })
        self.assertEqual(status, 200)
        self.assertTrue(result["correct"])
        self.assertEqual(result["wrong_count"], 1)

        status, result = self.request("POST", "/api/answers", {
            "question_id": "q2", "text": "My written answer"
        })
        self.assertEqual(status, 200)
        self.assertIsNone(result["correct"])
        self.assertEqual(result["attempt"]["response_text"], "My written answer")

        status, history = self.request("GET", "/api/history")
        self.assertEqual(status, 200)
        self.assertEqual(len(history["attempts"]), 3)
        reopened = ProgressStore(Path(self.temp.name) / "progress.sqlite3")
        self.assertEqual(reopened.counts(), {"attempts": 3, "answered": 2, "wrong": 1})

        status, result = self.request("DELETE", "/api/wrong/q1")
        self.assertEqual(status, 200)
        self.assertEqual(result["wrong_count"], 0)
        self.assertEqual(self.request("GET", "/api/wrong")[1]["questions"], [])

    def test_mock_exam_and_written_self_review(self):
        self.assertEqual(self.request("POST", "/api/login", {
            "password": "test-only-password"
        })[0], 200)
        banks = self.request("GET", "/api/catalog")[1]["banks"]
        self.assertEqual(next(bank for bank in banks if bank["id"] == "exam1")["collection"],
                         "mock-2022-2025")
        exam = self.request("GET", "/api/questions?bank_id=exam1")[1]["questions"]
        self.assertEqual([question["id"] for question in exam], ["exam-q1"])
        self.assertNotIn("correct_key", exam[0])

        status, result = self.request("POST", "/api/answers", {
            "question_id": "exam-q1", "choice": "A"
        })
        self.assertEqual(status, 200)
        self.assertFalse(result["correct"])
        self.assertEqual(result["wrong_count"], 1)
        self.assertEqual(self.request("POST", "/api/self-grade", {
            "question_id": "exam-q1", "correct": False
        })[0], 409)

        self.assertEqual(self.request("POST", "/api/self-grade", {
            "question_id": "q2", "correct": False
        })[0], 409)
        self.assertEqual(self.request("POST", "/api/answers", {
            "question_id": "q2", "text": "My written response"
        })[0], 200)
        status, review = self.request("POST", "/api/self-grade", {
            "question_id": "q2", "correct": False
        })
        self.assertEqual(status, 200)
        self.assertFalse(review["attempt"]["correct"])
        self.assertEqual(review["wrong_count"], 2)
        wrong = self.request("GET", "/api/wrong?exam=1")[1]["questions"]
        self.assertEqual({question["id"] for question in wrong}, {"exam-q1", "q2"})
        self.assertNotIn("solution_html", next(q for q in wrong if q["id"] == "q2"))


if __name__ == "__main__":
    unittest.main()
