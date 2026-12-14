"""Regression checks for exam tables reconstructed from source text."""

from __future__ import annotations

from html.parser import HTMLParser
from pathlib import Path
import json
import re
import unittest

from website.build_exam_questions import source_html


ROOT = Path(__file__).resolve().parents[1]
SOURCES = (
    "2022_2025_mock_items.json",
    "2026_mock_items.json",
    "pz_exam_items.json",
)


class VisibleText(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.parts: list[str] = []

    def handle_data(self, data: str) -> None:
        self.parts.append(data)

    def text(self) -> str:
        return "".join(self.parts)


def normalized(value: str) -> str:
    return re.sub(r"\s+", " ", value.replace("|", " ")).strip()


class ExamTableTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.items = {
            item["id"]: item
            for filename in SOURCES
            for item in json.loads((ROOT / "extraction_codes" / "qa" / filename).read_text())
        }

    def test_aligned_table_keeps_continuation_rows_together(self) -> None:
        risk = source_html(self.items["2022-cfa-liii-mockexam-am-set-01-part-a"]["solution_text"])
        self.assertEqual(risk.count("exam-table-text"), 1)
        self.assertIn("Risk Exposure", risk)
        self.assertIn("risks, but the likelihood of significant", risk)
        self.assertIn("Claytons are not exposed to this risk.", risk)

        exhibit = source_html(self.items["2022-cfa-liii-mockexam-am-set-02-part-a"]["context_text"])
        blocks = re.findall(r'<pre class="exam-transcript exam-table-text">(.*?)</pre>',
                            exhibit, re.S)
        self.assertEqual(len(blocks), 2)
        self.assertIn("Technological", blocks[0])
        self.assertIn("Language fluency", blocks[0])
        self.assertIn("Total Liabilities and Net Worth", blocks[1])

    def test_response_blank_stays_prose(self) -> None:
        prompt = self.items["2022-cfa-liii-mockexam-am-set-04-part-a"]["prompt_text"]
        self.assertNotIn("exam-table-scroll", source_html(prompt))

    def test_source_checked_unmarked_exhibits_become_tables(self) -> None:
        for number, table_count in ((1, 1), (5, 2), (13, 1), (17, 1)):
            with self.subTest(number=number):
                item = self.items[f"2026_mock_pp11-s1-q{number}"]
                html = source_html(item["context_text"])
                self.assertEqual(html.count('<table class="exam-table">'), table_count)
                self.assertIn("<tr>", html)

    def test_multiline_pz_tax_table_becomes_table(self) -> None:
        item = self.items["pz-a73767883c-q019"]
        html = source_html(item["solution_text"])
        self.assertIn('<table class="exam-table">', html)
        self.assertIn("Tax-loss harvesting", html)

    def test_all_exam_text_is_preserved(self) -> None:
        for item in self.items.values():
            for field in ("context_text", "prompt_text", "solution_text"):
                with self.subTest(question=item["id"], field=field):
                    source = item.get(field) or ""
                    parser = VisibleText()
                    parser.feed(source_html(source))
                    self.assertEqual(normalized(parser.text()), normalized(source))


if __name__ == "__main__":
    unittest.main()
