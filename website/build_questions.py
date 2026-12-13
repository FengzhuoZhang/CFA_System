"""Build browser-ready question data from the six proofread LaTeX banks.

Pandoc's LaTeX reader silently discards numeric cells in Pandoc-style
``longtable`` environments. Before rendering, this script rewrites those
environments as ordinary tabular blocks with simple column specifications.
That preserves the numbers in the generated HTML tables.

Usage: python3 website/build_questions.py
Requires: pandoc. No Python packages outside the standard library.
"""

from __future__ import annotations

from collections import Counter
from html import unescape
from pathlib import Path
import json
import re
import subprocess
import tempfile


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "extracted_files"
OUTPUT = Path(__file__).resolve().parent / "data" / "questions.json"

BANKS = (
    ("core1", "Core 1 Asset Allocation 题库.tex"),
    ("core2", "Core 2 Portfolio Construction 题库.tex"),
    ("core3", "Core 3 Performance Measurement 题库.tex"),
    ("core4", "Core 4 Derivatives and Risk Management 题目.tex"),
    ("core5", "Core5：Ethical and ProfessionalStandards题库.tex"),
    ("pathway", "Pathway-Portfolio Management 题库.tex"),
)

LONGTABLE = re.compile(r"\\begin\{longtable\}.*?\\end\{longtable\}", re.S)
RULES = re.compile(r"\\(?:toprule|midrule|bottomrule|endhead|endfoot|endlastfoot)\b")
HEADINGS = re.compile(r"<h([123])\b[^>]*>(.*?)</h\1>", re.S | re.I)
SECTION_TAGS = re.compile(r"</?section\b[^>]*>", re.I)
SOLUTION = re.compile(r"<p>\s*<strong>Solution\s*\d+</strong>\s*</p>", re.I)
OPTION = re.compile(r"<p>\s*<strong>([A-C])\.</strong>\s*(.*?)</p>", re.S | re.I)
TABLE_ROW = re.compile(r"<tr\b[^>]*>(.*?)</tr>", re.S | re.I)
TABLE_CELL = re.compile(r"<td\b[^>]*>(.*?)</td>", re.S | re.I)
HTML_TABLE = re.compile(r"<table>.*?</table>", re.S | re.I)
SIMPLE_NUMBER = re.compile(r"[-+]?\d+(?:,\d{3})*(?:\.\d+)?(?:\\%)?")
TAGS = re.compile(r"<[^>]+>")
QUESTION_NUMBER = re.compile(r"^Question\s+(\d+)\s*$", re.I)
GROUP_RANGE = re.compile(r"questions\s+(\d+)\s*[-–]\s*(\d+)", re.I)


def plain_text(fragment: str) -> str:
    return " ".join(unescape(TAGS.sub(" ", fragment)).split())


def replace_longtable(match: re.Match[str]) -> str:
    """Keep every original cell while simplifying only the layout wrapper."""
    block = match.group(0)
    top = block.find(r"\toprule")
    end = block.rfind(r"\end{longtable}")
    if top < 0 or end < 0:
        raise ValueError("Unexpected longtable structure")
    body = block[top + len(r"\toprule") : end]
    rows = re.findall(r"(.*?)\\tabularnewline", body, re.S)
    if not rows:
        raise ValueError("Longtable has no rows")
    columns = max(len(re.split(r"(?<!\\)&", row)) for row in rows)
    if not 1 <= columns <= 16:
        raise ValueError(f"Unexpected longtable column count: {columns}")
    body = body.replace(r"\tabularnewline", r"\\")
    body = RULES.sub("", body)
    return r"\begin{tabular}{" + "l" * columns + "}\n" + body + r"\end{tabular}"


def render_latex(path: Path) -> tuple[str, int]:
    original = path.read_text(encoding="utf-8")
    source_tables = LONGTABLE.findall(original)
    table_count = len(source_tables)
    converted = LONGTABLE.sub(replace_longtable, original)
    with tempfile.TemporaryDirectory(prefix="cfa-bank-html-") as temporary:
        source = Path(temporary) / "bank.tex"
        source.write_text(converted, encoding="utf-8")
        result = subprocess.run(
            ["pandoc", str(source), "-f", "latex", "-t", "html5", "--mathml", "--section-divs"],
            capture_output=True,
            text=True,
            check=True,
        )
    rendered = SECTION_TAGS.sub("", result.stdout)
    html_tables = HTML_TABLE.findall(rendered)
    if len(html_tables) != table_count:
        raise ValueError(
            f"{path.name}: {table_count} source longtables but "
            f"{len(html_tables)} rendered tables"
        )
    # A regression check for the Pandoc issue noted above: each plain numeric
    # source cell must still appear in its corresponding browser table.
    for index, (source_table, html_table) in enumerate(zip(source_tables, html_tables), 1):
        body = source_table[source_table.find(r"\toprule") + len(r"\toprule") : source_table.rfind(r"\end{longtable}")]
        numbers = []
        for row in re.findall(r"(.*?)\\tabularnewline", body, re.S):
            for cell in re.split(r"(?<!\\)&", row):
                value = cell.strip()
                if SIMPLE_NUMBER.fullmatch(value):
                    numbers.append(value.replace(r"\%", "%"))
        visible = plain_text(html_table)
        for value, count in Counter(numbers).items():
            occurrences = len(re.findall(r"(?<![\d,.])" + re.escape(value) + r"(?![\d,.])", visible))
            if occurrences < count:
                raise ValueError(f"{path.name}: numeric cell {value} missing from table {index}")
    return rendered, table_count


def solution_key(solution_html: str, prompt_html: str) -> str | None:
    opening = plain_text(solution_html)
    opening = re.sub(r"^\d+\.\s*", "", opening)
    # The ethics source has a few broken OCR spaces in the answer lead-in.
    opening = re.sub(r"\bc\s+orrect\b", "correct", opening, flags=re.I)
    opening = re.sub(r"\bi\s+s\b", "is", opening, flags=re.I)
    opening = re.sub(r"\bAns\s+wer\b", "Answer", opening, flags=re.I)
    opening = opening[:160]
    for pattern in (
        r"^(?:Answer\s+)?([A-C])\s+is\s+(?:the\s+|a\s+)?correct\b",
        r"^(?:The\s+)?correct\s+answer\s+is\s+([A-C])\b",
    ):
        match = re.match(pattern, opening, re.I)
        if match:
            return match.group(1).upper()
    # One source question explicitly asks which statement is incorrect.
    if "incorrect" in plain_text(prompt_html).lower():
        match = re.match(r"^([A-C])\s+is\s+an\s+incorrect\s+statement\b", opening, re.I)
        if match:
            return match.group(1).upper()
    return None


def table_options(prompt_html: str) -> list[dict]:
    """Read A/B/C alternatives embedded as rows in an ethics answer table."""
    options = []
    for row in TABLE_ROW.findall(prompt_html):
        cells = TABLE_CELL.findall(row)
        if len(cells) < 2:
            continue
        key = plain_text(cells[0]).upper()
        if key in {"A", "B", "C"}:
            value = " &nbsp;·&nbsp; ".join(cell.strip() for cell in cells[1:])
            options.append({"key": key, "html": value})
    return options if [option["key"] for option in options] == ["A", "B", "C"] else []


def parse_bank(bank_id: str, path: Path) -> tuple[list[dict], dict]:
    rendered, table_count = render_latex(path)
    headings = list(HEADINGS.finditer(rendered))
    questions: list[dict] = []
    section_index = 0
    group_index = 0
    section_id = ""
    section_title = ""
    module_intro = ""
    group: dict | None = None

    for i, heading in enumerate(headings):
        level = int(heading.group(1))
        title = plain_text(heading.group(2))
        content = rendered[heading.end() : headings[i + 1].start() if i + 1 < len(headings) else len(rendered)].strip()

        if level == 1:
            section_index += 1
            group_index = 0
            section_id = f"{bank_id}-module-{section_index}"
            section_title = title
            module_intro = content
            group = None
            continue

        if level == 3:
            group_index += 1
            span = GROUP_RANGE.search(title)
            group = {
                "id": f"{section_id}-group-{group_index}",
                "title": title,
                "context": content,
                "range": (int(span.group(1)), int(span.group(2))) if span else None,
            }
            continue

        number_match = QUESTION_NUMBER.match(title) if level == 2 else None
        if not number_match:
            continue
        if not section_id:
            raise ValueError(f"{path.name}: Question before a learning module")
        number = int(number_match.group(1))
        solution_match = SOLUTION.search(content)
        if not solution_match:
            raise ValueError(f"{path.name}: Missing solution for {section_title} Question {number}")
        prompt = content[: solution_match.start()].strip()
        explanation = content[solution_match.end() :].strip()
        matches = list(OPTION.finditer(prompt))
        option_keys = [match.group(1).upper() for match in matches]
        row_options = table_options(prompt) if not option_keys else []
        answer = solution_key(explanation, prompt) if option_keys == ["A", "B", "C"] or row_options else None
        if answer and option_keys == ["A", "B", "C"]:
            options = [{"key": match.group(1).upper(), "html": match.group(2).strip()} for match in matches]
            prompt = OPTION.sub("", prompt).strip()
            grading_status = "graded"
        elif answer and row_options:
            options = row_options
            grading_status = "graded"
        else:
            # Keep the complete question text for free-response or ambiguous items.
            options = []
            answer = None
            grading_status = "ungraded"

        active_group = group
        if active_group and active_group["range"] is not None:
            first, last = active_group["range"]
            if not first <= number <= last:
                active_group = None
                if number > last:
                    group = None

        questions.append(
            {
                "id": f"{section_id}-q-{number}",
                "bank_id": bank_id,
                "bank_title": path.stem,
                "section_id": section_id,
                "section_title": section_title,
                "group_id": active_group["id"] if active_group else "",
                "group_title": active_group["title"] if active_group else "",
                "context_html": active_group["context"] if active_group else module_intro,
                "number": number,
                "prompt_html": prompt,
                "options": options,
                "correct_key": answer,
                "solution_html": explanation,
                "grading_status": grading_status,
            }
        )

    ids = [question["id"] for question in questions]
    if len(ids) != len(set(ids)):
        raise ValueError(f"{path.name}: Duplicate question IDs")
    expected = len(re.findall(r"\\subsection\{Question\s+\d+\}", path.read_text(encoding="utf-8")))
    if len(questions) != expected:
        raise ValueError(f"{path.name}: Parsed {len(questions)} of {expected} question headings")
    counts = Counter(item["grading_status"] for item in questions)
    return questions, {
        "bank": path.name,
        "modules": section_index,
        "questions": len(questions),
        "graded": counts["graded"],
        "ungraded": counts["ungraded"],
        "tables": table_count,
    }


def main() -> None:
    all_questions: list[dict] = []
    summaries: list[dict] = []
    for bank_id, name in BANKS:
        items, summary = parse_bank(bank_id, SOURCE / name)
        all_questions.extend(items)
        summaries.append(summary)
    ids = [item["id"] for item in all_questions]
    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate question IDs across banks")
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(all_questions, ensure_ascii=False, indent=2), encoding="utf-8")
    for summary in summaries:
        print(
            f"{summary['bank']}: {summary['modules']} modules, "
            f"{summary['questions']} questions, {summary['graded']} graded MC, "
            f"{summary['ungraded']} free response, {summary['tables']} tables"
        )
    print(f"Wrote {len(all_questions)} questions to {OUTPUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
