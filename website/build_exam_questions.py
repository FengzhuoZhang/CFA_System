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
FIXED_WIDTH_ROW = re.compile(r"\S {3,}\S")
PERCENT_PAIR_ROW = re.compile(r"^(.+?)\s+([+-]?\d+(?:\.\d+)?%)\s+([+-]?\d+(?:\.\d+)?%)$")
PZ_SENTENCE_BREAK = re.compile(r"(?<=[.!?。！？])\s+(?=[A-Z“\"‘])")
# These OCR records begin with case facts or an exhibit, then contain the
# actual question on a later line. Keep the case facts with the vignette.
PZ_LATER_QUESTION = {
    "pz-76b76e0427-q016": "B. Discuss, with two reasons,",
    "pz-76b76e0427-q027": "D. Support,",
    "pz-76b76e0427-q051": "C. Construct",
    "pz-76b76e0427-q061": "Discuss two reasons why the proposed asset allocation is inappropriate for Titan.",
    "pz-76b76e0427-q062": "Discuss two reasons why the proposed asset allocation is inappropriate for Fordhart.",
    "pz-0c92fe67a0-q014": "Which of Testa's reasons",
    "pz-0c92fe67a0-q025": "C. Determine the trade",
    "pz-0c92fe67a0-q028": "Which of Weismann's recommendations",
    "pz-0c92fe67a0-q030": "Which of Fournier's 2014 comments",
    "pz-0c92fe67a0-q045": "Based on Exhibit 2, the NIFTY 50 Index",
    "pz-d00e666920-q026": "Discuss how interest rate and exchange rate linkages",
    "pz-d00e666920-q028": "Discuss the statement made.",
    "pz-d00e666920-q040": "Estimate the expected return",
    "pz-a73767883c-q023": "Which of Adams's three principles",
    "pz-b06a93770f-q019": "The risk tolerance of the Wolf University Endowment Fund",
    "pz-2cb3121200-q050": "Identify which manager's fee structure",
    "pz-f31a717dc3-q008": "Determine which algorithm Minchow is likely to use",
}
PZ_INLINE_LATER_QUESTION = {
    "pz-0c92fe67a0-q047": "To achieve the new allocation,",
}
# Capitalized names, numbers, and a currency amount can also continue a
# sentence that the extraction put at the end of the vignette.
PZ_CAPITALIZED_CONTINUATION = {
    "pz-76b76e0427-q016", "pz-76b76e0427-q019", "pz-76b76e0427-q036",
    "pz-0c92fe67a0-q011", "pz-6a1c5f6676-q010",
    "pz-d00e666920-q002", "pz-d00e666920-q005", "pz-d00e666920-q036",
    "pz-57d795d869-q075", "pz-2cb3121200-q014", "pz-2cb3121200-q022",
    "pz-f31a717dc3-q008",
}
PZ_SOURCE_LOWERCASE_OPENING = {"pz-76b76e0427-q048"}
PZ_KEEP_TWO_QUESTION_SENTENCES = {
    "pz-d00e666920-q044", "pz-b7b65486fc-q041",
}
FIGURE_ALTS = {
    "fixed-income-pathway-p18-ldi-flow.jpg": "Liability driven investing: asset BPV plus hedge BPV equals liability BPV",
    "fixed-income-pathway-p28-total-return-swap.jpg": "Total return swap cash flows between receiver and payer",
    "fixed-income-pathway-p47-credit-flow.jpg": "Bottom up credit strategy: define, group, then assess eligible bonds",
}


def table_html(rows: list[list[str]], header_rows: int = 0) -> str:
    """Make a keyboard-scrollable table without changing the source cell text."""
    markup = []
    for index, row in enumerate(rows):
        tag = "th" if index < header_rows else "td"
        cells = "\n".join(f"<{tag}>{escape(cell.strip())}</{tag}>" for cell in row)
        markup.append(f"<tr>{cells}</tr>")
    return ('<div class="exam-table-scroll" tabindex="0" role="region" '
            'aria-label="Exam table"><table class="exam-table"><tbody>'
            + "\n".join(markup) + "</tbody></table></div>")


def pipe_table_html(lines: list[str]) -> str | None:
    """Render only consistent, multirow pipe tables; OCR also puts pipes in prose."""
    if len(lines) < 2:
        return None
    separators = lines[0].count("|")
    if not separators or any(line.count("|") != separators for line in lines):
        return None
    # Duplicated OCR prose can contain a pipe on successive lines. Table row
    # labels are generally short; leave long, ambiguous runs as source text.
    short_labels = sum(len(line.split("|", 1)[0].strip()) <= 80 for line in lines)
    required_fraction = 0.5 if len(lines) >= 4 else 0.75
    if short_labels / len(lines) < required_fraction:
        return None
    return table_html([line.split("|") for line in lines])


def unmarked_table_html(lines: list[str], index: int) -> tuple[str, int] | None:
    """Recover source-checked 2026 exhibits whose OCR lost column marks."""
    line = lines[index]
    if lines[index:index + 2] == ["Current CDS Effective", "CDS Spread Spread Duration"]:
        rows = [["", "Current", "CDS Effective"],
                ["", "CDS Spread", "Spread Duration"]]
        end = index + 2
        while end < len(lines):
            match = re.fullmatch(r"(.+? years)\s+(\d+ bps)\s+(\d+(?:\.\d+)?)", lines[end])
            if not match:
                break
            rows.append(list(match.groups()))
            end += 1
        if len(rows) >= 4:
            return table_html(rows, header_rows=2), end
    if (line == "Current Composition Expected Composition"
            and lines[index:index + 3] == [
                "Current Composition Expected Composition",
                "Product （% of Total （% of Total",
                "Product Revenue） Product Revenue）",
            ]):
        rows = [
            ["", "Current Composition", "Expected Composition"],
            ["Product", "（% of Total", "（% of Total"],
            ["", "Product Revenue）", "Product Revenue）"],
        ]
        end = index + 3
        while end < len(lines) and (match := PERCENT_PAIR_ROW.fullmatch(lines[end])):
            rows.append(list(match.groups()))
            end += 1
        if len(rows) >= 5:
            return table_html(rows, header_rows=3), end
    if line == "Fund 1 Fund 2":
        rows = [["", "Fund 1", "Fund 2"]]
        end = index + 1
        while end < len(lines) and (match := PERCENT_PAIR_ROW.fullmatch(lines[end])):
            rows.append(list(match.groups()))
            end += 1
        if len(rows) >= 3:
            return table_html(rows, header_rows=1), end
    if line == ("Call Call Implied Call Exercise Put Put Implied Put Premium Delta "
                "Volatility Price Premium Delta Volatility"):
        rows = [
            ["Call", "Call", "Implied Call", "Exercise", "Put", "Put", "Implied Put"],
            ["Premium", "Delta", "Volatility", "Price", "Premium", "Delta", "Volatility"],
        ]
        end = index + 1
        while end < len(lines):
            cells = lines[end].split()
            if len(cells) != 7 or not (cells[0].startswith("$") and cells[3].startswith("$")):
                break
            rows.append(cells)
            end += 1
        if len(rows) >= 5:
            return table_html(rows, header_rows=2), end
    return None


def is_fixed_width_row(line: str) -> bool:
    if "|" in line or not FIXED_WIDTH_ROW.search(line):
        return False
    # A filled-in response blank, such as "Justify your response    .", is prose.
    return any(character.isalnum() for character in re.split(r" {3,}", line.strip())[-1])


def is_indented_table_continuation(line: str) -> bool:
    indent = len(line) - len(line.lstrip(" "))
    return (indent >= 8 and bool(line.strip()) and "|" not in line
            and not re.match(r"\s*Exhibit\s+\d+\b", line, re.I))


def source_html(value: str) -> str:
    """Keep prose, aligned data, and clear tables as selectable source text."""
    if not value.strip():
        return ""
    lines = value.strip().splitlines()
    parts: list[str] = []
    plain: list[str] = []

    def flush_plain() -> None:
        if plain:
            content = "\n".join(plain).strip("\n")
            if content:
                parts.append(f'<pre class="exam-transcript">{escape(content)}</pre>')
            plain.clear()

    index = 0
    while index < len(lines):
        line = lines[index]
        unmarked = unmarked_table_html(lines, index)
        if unmarked:
            flush_plain()
            html, end = unmarked
            parts.append(html)
            index = end
            continue
        if "|" in line:
            count = line.count("|")
            end = index
            while end < len(lines) and lines[end].count("|") == count:
                end += 1
            table = pipe_table_html(lines[index:end])
            if table:
                flush_plain()
                parts.append(table)
                index = end
                continue
        if is_fixed_width_row(line):
            end = index + 1
            while (end < len(lines) and (is_fixed_width_row(lines[end])
                   or is_indented_table_continuation(lines[end]))):
                end += 1
            flush_plain()
            fixed_text = escape("\n".join(lines[index:end]))
            parts.append('<div class="exam-table-scroll" tabindex="0" role="region" '
                         'aria-label="Exam table"><pre class="exam-transcript '
                         f'exam-table-text">{fixed_text}</pre></div>')
            index = end
            continue
        plain.append(line)
        index += 1
    flush_plain()
    return "\n".join(parts)


def repair_pz_prompt_boundary(item: dict, context: str, prompt: str) -> tuple[str, str]:
    """Place source question openings in the question card, not the vignette.

    The PZ OCR extractor can select the last line of a wrapped question as its
    prompt start. The text is present, but the first words then appear above
    the question card. Move only the boundary; retain every source character.
    """
    item_id = str(item["id"])
    if not context.strip() or not prompt.strip():
        return context, prompt

    inline_cue = PZ_INLINE_LATER_QUESTION.get(item_id)
    if inline_cue:
        position = prompt.find(inline_cue)
        if position <= 0:
            raise ValueError(f"Missing audited inline PZ question cue: {item_id}")
        return context.rstrip() + " " + prompt[:position].rstrip(), prompt[position:]

    later_cue = PZ_LATER_QUESTION.get(item_id)
    if later_cue:
        lines = prompt.splitlines()
        position = next((i for i, line in enumerate(lines)
                         if line.lstrip().startswith(later_cue)), None)
        if position is None or position == 0:
            raise ValueError(f"Missing audited PZ question cue: {item_id}")
        preface = lines[:position]
        context = context.rstrip() + " " + preface[0].lstrip()
        if len(preface) > 1:
            context += "\n" + "\n".join(preface[1:])
        return context, "\n".join(lines[position:])

    if item_id in PZ_SOURCE_LOWERCASE_OPENING:
        return context, prompt
    first_word = re.match(r"[A-Za-z]+", prompt.lstrip())
    lower_continuation = bool(first_word and first_word.group()[0].islower())
    if not lower_continuation and item_id not in PZ_CAPITALIZED_CONTINUATION:
        return context, prompt

    context = context.rstrip()
    if not re.search(r"[A-Za-z0-9']$", context):
        raise ValueError(f"PZ prompt boundary no longer matches source: {item_id}")
    before, separator, last_line = context.rpartition("\n")
    if item_id not in PZ_KEEP_TWO_QUESTION_SENTENCES:
        sentence_breaks = [match for match in PZ_SENTENCE_BREAK.finditer(last_line)
                           if not re.search(
                               r"(?:^|\s)(?:[A-D]|\d+)\.$", last_line[:match.start()])]
    else:
        sentence_breaks = []
    cut = sentence_breaks[-1].end() if sentence_breaks else 0
    prefix = last_line[:cut].rstrip()
    opening = last_line[cut:].lstrip()
    remaining = before + (separator + prefix if prefix else "")
    if not opening or not remaining.strip():
        # A question may be the only source line before its OCR continuation.
        remaining = remaining.rstrip("\n")
    return remaining, opening + " " + prompt.lstrip()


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
    context = str(item.get("context_text") or "")
    if collection == "pz-exams":
        context, prompt_text = repair_pz_prompt_boundary(item, context, prompt_text)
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
