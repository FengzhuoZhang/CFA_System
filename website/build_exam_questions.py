"""Build website question data from the three paired mock-exam extractions.

The extraction scripts write one structured JSON item per question. This pass
keeps the source text editable, preserves line breaks in exhibits and tables,
and only enables automatic grading for an explicit A/B/C source key.

Run after all three extraction scripts:

    python3 website/build_exam_questions.py
"""

from __future__ import annotations

from collections import Counter
from html import escape
from pathlib import Path
import json
import re
import subprocess
from urllib.parse import quote


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "website" / "data" / "exam_questions.json"
PICTURES_DIR = ROOT / "extracted_files" / "pictures"
SOURCES = (
    ("mock-2022-2025", ROOT / "extraction_codes" / "qa" / "2022_2025_mock_items.json"),
    ("mock-2026", ROOT / "extraction_codes" / "qa" / "2026_mock_items.json"),
    ("pz-exams", ROOT / "extraction_codes" / "qa" / "pz_exam_items.json"),
)
IMAGE_MATH_NOTE = re.compile(r"\n*\[Image-only source equation transcribed as LaTeX: .*?\]\s*$", re.S)
FIGURE_ALTS = {
    "fixed-income-pathway-p18-ldi-flow.jpg": "Liability driven investing: asset BPV plus hedge BPV equals liability BPV",
    "fixed-income-pathway-p28-total-return-swap.jpg": "Total return swap cash flows between receiver and payer",
    "fixed-income-pathway-p47-credit-flow.jpg": "Bottom up credit strategy: define, group, then assess eligible bonds",
}


def source_html(value: str) -> str:
    """Keep scanned tables and source line breaks as selectable text."""
    return f'<pre class="exam-transcript">{escape(value.strip())}</pre>' if value.strip() else ""


def formula_html(latex: str) -> str:
    if not latex:
        return ""
    # Pandoc's TeX reader rejects an escaped space inside \operatorname.
    latex = latex.replace(r"\operatorname{Active\ Share}", r"\text{Active Share}")
    result = subprocess.run(
        ["pandoc", "-f", "latex", "-t", "html5", "--mathml"],
        input="\\[" + latex + "\\]", text=True, capture_output=True, check=True,
    )
    if result.stderr.strip():
        raise ValueError(f"Could not render source equation: {result.stderr.strip()}")
    return result.stdout.strip()


def figure_html(paths: list[str]) -> str:
    figures = []
    for relative in paths:
        path = (PICTURES_DIR / relative).resolve()
        if not path.is_relative_to(PICTURES_DIR.resolve()) or not path.is_file():
            raise ValueError(f"Missing or unsafe source figure: {relative}")
        url = "/pictures/" + quote(Path(relative).as_posix(), safe="/")
        alt = FIGURE_ALTS.get(path.name, "Source answer diagram")
        figures.append(f'<figure><img src="{escape(url, quote=True)}" '
                       f'alt="{escape(alt, quote=True)}"></figure>')
    return "".join(figures)


def normalize_item(item: dict, collection: str) -> dict:
    required = ("id", "bank_id", "bank_title", "section_id", "section_title",
                "number", "prompt_text", "solution_text", "source_question_pdf")
    missing = [key for key in required if not item.get(key)]
    if missing:
        raise ValueError(f"{collection}: item {item.get('id')} lacks {missing}")
    options = item.get("options") or []
    if not isinstance(options, list):
        raise ValueError(f"{collection}: options are not a list for {item['id']}")
    clean_options = []
    for option in options:
        key = str(option.get("key", "")).upper().strip()
        value = str(option.get("text") or option.get("html") or "").strip()
        if key in {"A", "B", "C"} and value:
            clean_options.append({"key": key, "html": source_html(value)})
    # OCR may have lost one option letter. Keep the full source prompt visible
    # and collect a written response instead of presenting an incomplete quiz.
    if [part["key"] for part in clean_options] != ["A", "B", "C"]:
        clean_options = []
    correct_key = item.get("correct_key")
    correct_key = str(correct_key).upper().strip() if correct_key else None
    if correct_key not in {None, "A", "B", "C"}:
        raise ValueError(f"{collection}: invalid source key for {item['id']}")
    graded = bool(clean_options and correct_key)
    prompt_text = str(item["prompt_text"])
    if clean_options:
        prompt_text = re.sub(r"(?m)^\s*[ABC][.):]\s*[^\n]*\n?", "", prompt_text)
    solution_text = IMAGE_MATH_NOTE.sub("", str(item["solution_text"]))
    solution = source_html(solution_text)
    if item.get("solution_math_latex"):
        solution += formula_html(str(item["solution_math_latex"]))
    if item.get("figures"):
        solution += figure_html(item["figures"])
    if not solution:
        raise ValueError(f"{collection}: empty answer for {item['id']}")
    context = str(item.get("context_text") or "")
    group_title = str(item.get("group_title") or item["section_title"])
    section_id = f"{collection}-{item['section_id']}"
    source_title = Path(str(item["source_question_pdf"])).stem
    return {
        "id": f"{collection}-{item['id']}",
        "collection": collection,
        "bank_id": f"{collection}-{item['bank_id']}",
        "bank_title": source_title,
        "section_id": section_id,
        "section_title": str(item["section_title"]),
        "group_id": section_id,
        "group_title": group_title,
        "context_html": source_html(context),
        "number": str(item["number"]),
        "prompt_html": source_html(prompt_text),
        "options": clean_options,
        "correct_key": correct_key if graded else None,
        "solution_html": solution,
        "grading_status": "graded" if graded else "ungraded",
    }


def main() -> None:
    questions = []
    for collection, path in SOURCES:
        items = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(items, list) or not items:
            raise ValueError(f"No structured questions in {path}")
        normalized = [normalize_item(item, collection) for item in items]
        questions.extend(normalized)
        counts = Counter(question["grading_status"] for question in normalized)
        banks = {question["bank_id"] for question in normalized}
        print(f"{collection}: {len(banks)} exams, {len(normalized)} questions, "
              f"{counts['graded']} auto graded, {counts['ungraded']} self checked")
    ids = [question["id"] for question in questions]
    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate exam question IDs")
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(questions, ensure_ascii=False, separators=(",", ":")) + "\n",
                      encoding="utf-8")
    print(f"Wrote {len(questions)} questions to {OUTPUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
