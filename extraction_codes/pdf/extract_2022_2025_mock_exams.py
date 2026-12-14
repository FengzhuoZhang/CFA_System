"""Build paired, standalone TeX for the 2022–2025 Level III mock exams.

Each question paper becomes one TeX file. A question set's shared case appears
once, followed by its numbered questions or constructed-response parts and the
corresponding answers. Answer-key session boundaries are recovered from the
Question Set numbering rather than guessed from filenames or page counts.

The PDFs have selectable text. Poppler's layout extraction keeps tables as
editable text in ``SourceText`` (a breakable Verbatim environment); it never
screenshots a text-only table. Re-run with ``python3
extraction_codes/pdf/extract_2022_2025_mock_exams.py``.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from pathlib import Path
import json
import re
import shutil
import subprocess
import unicodedata


ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "original_files" / "2022_2025_mock_exam"
OUTPUT = ROOT / "extracted_files" / "2022_2025_mock_exam"
REPORT = ROOT / "extraction_codes" / "qa" / "2022_2025_mock_exam.json"
ITEMS = ROOT / "extraction_codes" / "qa" / "2022_2025_mock_items.json"
POPLER = Path(
    "/Users/fengzz/.cache/codex-runtimes/codex-primary-runtime/"
    "dependencies/native/poppler/poppler/bin/pdftotext"
)
PDFTOTEXT = shutil.which("pdftotext") or str(POPLER)

SET = re.compile(r"(?m)^[ \t]*QUESTION[ \t]+(?:SET[ \t]+)?(\d+)\b[^\n]*")
MCQ_ANSWER = re.compile(r"(?m)^[ \t]*(\d+)\.[ \t]+([ABC])(?:[ \t]|$)")
MCQ_QUESTION = re.compile(r"(?m)^[ \t]*(\d+)\.[ \t]+")
PART_ANSWER = re.compile(r"(?im)^[ \t]*Part[ \t]+([A-F])\b")
PART_QUESTION = re.compile(
    r"(?im)^[ \t]*(?:Part[ \t]+(?P<part>[A-F])\b|(?P<letter>[A-F])\.[ \t]+)"
)
MCQ_OPTION = re.compile(r"(?m)^[ \t]*([ABC])\.[ \t]+")
TOPIC = re.compile(r"(?im)^[ \t]*TOPIC:[ \t]*(.+)$")
COPYRIGHT = re.compile(r"(?im)^[ \t]*©[ \t]*\d{4}[^\n]*$")
SESSION_HEADER = re.compile(
    r"(?im)^[ \t]*(?:\d{4}[ \t]+)?LEVEL[ \t]+III(?:[ \t]+EXAM)?[ \t]+"
    r"SESSION[ \t]+[12][\-–— ]+GUIDELINE[ \t]+ANSWERS[ \t]*$|"
    r"^[ \t]*Guideline[ \t]+Answers[ \t]*$|"
    r"^[ \t]*Level[ \t]+III[ \t]+2025[^\n]*Session[ \t]+[12][ \t]*$"
)
END_SESSION = re.compile(r"(?im)^[ \t]*END[ \t]+OF[ \t]+SESSION[ \t]+[12][ \t]*$")

# These eight equations were embedded as raster graphics in the source answer
# keys. They have been visually read and typeset as mathematics; no text-only
# image is retained as a screenshot.
IMAGE_EQUATIONS = {
    ("2022_CFA_LIII_MockExam-Answer Key.pdf", 1, 3, "B"):
        r"\operatorname{VarSwap}_{t}=\text{Variance notional}\,PV_t(T)"
        r"\left\{\frac{t}{T}[\operatorname{RealizedVol}(0,t)]^2"
        r"+\frac{T-t}{T}[\operatorname{ImpliedVol}(t,T)]^2"
        r"-\operatorname{Strike}^2\right\}",
    ("2022_CFA_LIII_MockExam-Answer Key.pdf", 1, 7, "A"):
        r"E(R_A)=IC\sqrt{BR}\,\sigma_{R_A}\,TC,\qquad"
        r"\sigma_{R_A}=\text{active risk}",
    ("2022_CFA_LIII_MockExam-Answer Key.pdf", 1, 7, "B"):
        r"\operatorname{Active\ Share}=\frac12\sum_{i=1}^{n}"
        r"\left|w_{\mathrm{portfolio},i}-w_{\mathrm{benchmark},i}\right|",
    ("2022_CFA_LIII_MockExam-Answer Key.pdf", 1, 9, "B"):
        r"D_E^*=\left(\frac{A}{E}\right)D_A^*"
        r"-\left(\frac{A}{E}-1\right)D_L^*\left(\frac{\Delta i}{\Delta y}\right)",
    ("2023_CFA_LIII_MockExamB-Answer Key.pdf", 2, 10, "B"):
        r"HC_0=\sum_{t=1}^{N}\frac{p(s_t)w_{t-1}(1+g_t)}{(1+r_f+y)^t}",
    ("2024 Level III - Answer Key B.pdf", 1, 7, "A"):
        r"\operatorname{VarSwap}_{t}=\text{Variance notional}\,PV_t(T)"
        r"\left\{\frac{t}{T}[\operatorname{RealizedVol}(0,t)]^2"
        r"+\frac{T-t}{T}[\operatorname{ImpliedVol}(t,T)]^2"
        r"-\operatorname{Strike}^2\right\}",
    ("2025 CFA L3 Mock 2 Portfolio Management Guideline Answers.pdf", 1, 7, "A"):
        r"E(R_A)=IC\sqrt{BR}\,\sigma_{R_A}\,TC,\qquad"
        r"\sigma_{R_A}=\text{active risk}",
    ("2025 CFA L3 Mock 2 Portfolio Management Guideline Answers.pdf", 1, 7, "B"):
        r"\operatorname{Active\ Share}=\frac12\sum_{i=1}^{n}"
        r"\left|w_{\mathrm{portfolio},i}-w_{\mathrm{benchmark},i}\right|",
}

# The source PDF draws the index as a subscript and 2 as a superscript, but
# Poppler flattens both into "wi2" in the HHI answer table. Keep the native
# table cells and restore the visually verified mathematical notation.
TEXT_CORRECTIONS = {
    "2022_CFA_LIII_MockExam-Answer Key.pdf": (
        ("HHI = ∑ wi2", "HHI = ∑ w_i^2"),
        ("Where wi = weight of each stock in the portfolio",
         "Where w_i = weight of each stock in the portfolio"),
        ("                         wi                wi2                  wi                wi2",
         "                         w_i               w_i^2                w_i               w_i^2"),
    ),
}


@dataclass(frozen=True)
class SetBlock:
    number: int
    heading: str
    body: str
    first_page: int
    last_page: int


@dataclass(frozen=True)
class Pair:
    question: Path
    answer_key: Path
    session: int


def source_text(path: Path) -> str:
    result = subprocess.run(
        [PDFTOTEXT, "-layout", str(path), "-"],
        check=True, capture_output=True, text=True,
    )
    if not result.stdout.strip():
        raise ValueError(f"No selectable PDF text: {path}")
    corrected = result.stdout
    for original, replacement in TEXT_CORRECTIONS.get(path.name, ()):
        if corrected.count(original) != 1:
            raise ValueError(f"Expected one verified source line in {path.name}: {original}")
        corrected = corrected.replace(original, replacement, 1)
    # Form feeds remain as provenance delimiters. The surrounding newlines let
    # heading patterns match even when the heading starts at the top of a page.
    return corrected.replace("\f", "\n\f\n")


def page_at(text: str, offset: int) -> int:
    return text.count("\f", 0, offset) + 1


def split_sets(text: str, source: Path) -> list[SetBlock]:
    markers = list(SET.finditer(text))
    if not markers:
        raise ValueError(f"No Question Set headings in {source.name}")
    blocks = []
    for index, marker in enumerate(markers):
        end = markers[index + 1].start() if index + 1 < len(markers) else len(text)
        body = text[marker.end():end]
        blocks.append(SetBlock(
            int(marker.group(1)), marker.group(0).strip(), body,
            page_at(text, marker.start()), page_at(text, max(marker.end(), end - 1)),
        ))
    return blocks


def split_sessions(blocks: list[SetBlock], source: Path) -> list[list[SetBlock]]:
    sessions: list[list[SetBlock]] = []
    current: list[SetBlock] = []
    for block in blocks:
        if block.number == 1 and current:
            sessions.append(current)
            current = []
        current.append(block)
    if current:
        sessions.append(current)
    if len(sessions) != 2:
        raise ValueError(f"Expected two answer-key sessions in {source.name}")
    for session in sessions:
        numbers = [block.number for block in session]
        if numbers != list(range(1, len(numbers) + 1)):
            raise ValueError(f"Nonsequential answer sets in {source.name}: {numbers}")
    return sessions


def pair_sources() -> list[Pair]:
    pairs = []
    for question in sorted(SOURCE.glob("*.pdf")):
        name = question.name
        if "Answer Key" in name or "Guideline Answers" in name:
            continue
        if name.startswith(("2022_", "2023_")):
            answer_name = name.rsplit("-", 1)[0] + "-Answer Key.pdf"
            session = 1 if name.endswith("-AM.pdf") else 2
        elif name.startswith("2024 "):
            match = re.search(r"Mock ([AB]) Session ([12])", name)
            if not match:
                raise ValueError(f"Unrecognized 2024 paper name: {name}")
            answer_name = f"2024 Level III - Answer Key {match.group(1)}.pdf"
            session = int(match.group(2))
        elif name.startswith("2025 "):
            match = re.search(r" Session ([12])\.pdf$", name)
            if not match:
                raise ValueError(f"Unrecognized 2025 paper name: {name}")
            answer_name = name.rsplit(" Session ", 1)[0] + " Guideline Answers.pdf"
            session = int(match.group(1))
        else:
            raise ValueError(f"Unrecognized paper: {name}")
        answer_key = SOURCE / answer_name
        if not answer_key.is_file():
            raise FileNotFoundError(f"Missing answer key for {name}: {answer_name}")
        pairs.append(Pair(question, answer_key, session))
    if len(pairs) != 24:
        raise ValueError(f"Expected 24 question papers, found {len(pairs)}")
    return pairs


def clean_text(text: str) -> str:
    # A form feed is a source-page delimiter, not a paragraph boundary. The
    # layout extractor surrounds it with newlines, so collapsing it here also
    # prevents a page break from splitting a sentence in the paired output.
    text = text.replace("\n\f\n", "\n").replace("\f", "\n")
    text = COPYRIGHT.sub("", text)
    text = SESSION_HEADER.sub("", text)
    text = END_SESSION.sub("", text)
    text = (text.replace("\u00a0", " ").replace("\x00", "")
                .replace("\uf0a7", "•"))  # PDF's Wingdings square bullet
    # Menlo lacks Unicode mathematical alphabet glyphs such as 𝑅 and 𝜎. Their
    # NFKC base letters remain editable/searchable and render in the PDF.
    text = "".join(unicodedata.normalize("NFKC", char)
                   if 0x1D400 <= ord(char) <= 0x1D7FF else char for char in text)
    text = "\n".join(line.rstrip() for line in text.splitlines())
    text = re.sub(r"\n{4,}", "\n\n\n", text)
    return text.strip("\n ")


ENTRY = re.compile(
    r"^(?:[A-F][.)]\s+|\d+(?:\.\d+)*[.)]\s+|[•▪◦‣*-]\s+|"
    r"(?:Recommendation|Option|Strategy|Reason|Requirement|Component|"
    r"Statement|Step)\s+\d+\s*:)"
)
METADATA = re.compile(
    r"^(?:TOPIC:|TOTAL POINT VALUE|LOS:|Reference:|Part [A-F]$|"
    r"Exhibit \d+$|Table \d+$|Question Set \d+)", re.I
)
SHORT_TITLE = re.compile(r"^(?:The )?[A-Z][a-z]+(?: [A-Z][a-z]+){0,4}$")
LABEL_SPACING = re.compile(
    r"^((?:[A-F0-9]+[.)]|[•▪◦‣*-]|Reference:|LOS:|"
    r"(?:Recommendation|Option|Strategy|Reason|Requirement|Component|"
    r"Statement|Step)\s+\d+\s*:)) {3,}"
)
def source_layout_table(lines: list[str]) -> bool:
    """Keep fixed-width exhibit rows intact while identifying wrapped prose."""
    gaps = [layout_gaps(line) for line in lines]
    return sum(count > 0 for count in gaps) >= 2 or any(count >= 2 for count in gaps)


def layout_gaps(line: str) -> int:
    return len(re.findall(r" {3,}", LABEL_SPACING.sub("", line.strip())))


def join_source_line(previous: str, continuation: str) -> str:
    if previous.endswith("-") and continuation and continuation[0].isalnum():
        return previous + continuation
    return previous + " " + continuation


def reflow_source_text(value: str) -> str:
    """Join physical PDF line wraps without merging distinct source items.

    Poppler's layout text has one physical PDF row per line. Prose is one
    logical paragraph in the LaTeX source; aligned tables keep their source
    rows, and option, bullet, answer-part, and exhibit boundaries stay visible.
    Only whitespace changes. The token check guards against text loss.
    """
    clean = clean_text(value)
    def prose_lines(lines: list[str]) -> str:
        logical = []
        current = ""
        for line in lines:
            item = LABEL_SPACING.sub(r"\1 ", line.strip())
            if not item:
                continue
            heading = bool((METADATA.match(item) and not item.startswith(("Reference:", "LOS:")))
                           or SHORT_TITLE.fullmatch(item))
            starts_item = bool(ENTRY.match(item) or item.startswith(("Reference:", "LOS:")))
            if heading or starts_item:
                if current:
                    logical.append(current)
                current = "" if heading else item
                if heading:
                    logical.append(item)
            elif current:
                current = join_source_line(current, item)
            else:
                current = item
        if current:
            logical.append(current)
        return "\n".join(logical)

    paragraphs = []
    table_flags = []
    for paragraph in re.split(r"\n\s*\n", clean):
        if not paragraph.strip():
            continue
        lines = paragraph.splitlines()
        if source_layout_table(lines):
            first_gap = next(index for index, line in enumerate(lines) if layout_gaps(line))
            # Exhibits frequently start immediately after a source prose line,
            # without a blank line. Preserve the aligned grid from its title
            # onward and reflow the prose leading into it separately.
            table_start = first_gap
            if table_start and re.match(r"^\s*(?:Exhibit|Table)\s+\d+\b", lines[table_start - 1], re.I):
                table_start -= 1
            if table_start:
                paragraphs.append(prose_lines(lines[:table_start]))
                table_flags.append(False)
            paragraphs.append("\n".join(lines[table_start:]))
            table_flags.append(True)
            continue
        paragraphs.append(prose_lines(lines))
        table_flags.append(False)

    # Layout extraction sometimes inserts a blank line at a page boundary
    # even after the form feed is removed. A lowercase continuation with no
    # preceding sentence stop belongs to the preceding prose paragraph.
    joined = []
    for paragraph, is_table in zip(paragraphs, table_flags):
        if (joined and not is_table and not joined[-1][1]
                and re.search(r"[\w,;:\-]$", joined[-1][0])
                and re.match(r"^[a-z]", paragraph)):
            joined[-1] = (join_source_line(joined[-1][0], paragraph), False)
        else:
            joined.append((paragraph, is_table))
    result = "\n\n".join(part for part, _ in joined)
    def tokens(text: str) -> str:
        return re.sub(r"-\s+", "-", re.sub(r"\s+", " ", text)).strip()

    if tokens(clean) != tokens(result):
        raise ValueError("Source reflow changed text rather than whitespace")
    return result


def tex_escape(value: str) -> str:
    return (value.replace("\\", r"\textbackslash{}")
                 .replace("&", r"\&").replace("%", r"\%")
                 .replace("$", r"\$").replace("#", r"\#")
                 .replace("_", r"\_").replace("{", r"\{")
                 .replace("}", r"\}").replace("~", r"\textasciitilde{}")
                 .replace("^", r"\textasciicircum{}"))


def source_block(text: str) -> str:
    clean = reflow_source_text(text)
    if not clean:
        raise ValueError("Empty question or answer text")
    # Verbatim preserves column spacing in native-text tables and equations.
    # It is editable/searchable text, never a picture of text.
    return "\\begin{SourceText}\n" + clean + "\n\\end{SourceText}\n"


def verify_slices(question: SetBlock, answer: SetBlock, vignette: str,
                  pieces: list[tuple[str, str, str]]) -> None:
    if vignette + "".join(piece[1] for piece in pieces) != question.body:
        raise ValueError(f"Set {question.number}: question text omitted or duplicated")
    if "".join(piece[2] for piece in pieces) != answer.body:
        raise ValueError(f"Set {question.number}: answer text omitted or duplicated")


def options_and_prompt(question_text: str, label: str) -> tuple[str, list[dict]]:
    matches = list(MCQ_OPTION.finditer(question_text))
    keys = [match.group(1) for match in matches]
    if keys != ["A", "B", "C"]:
        raise ValueError(f"MCQ {label}: expected A/B/C options, found {keys}")
    prompt = question_text[:matches[0].start()]
    prompt = re.sub(rf"^[ \t]*{re.escape(label)}\.[ \t]*", "", prompt, count=1)
    options = []
    for index, match in enumerate(matches):
        end = matches[index + 1].start() if index + 1 < len(matches) else len(question_text)
        options.append({"key": match.group(1),
                        "text": reflow_source_text(question_text[match.end():end])})
    return reflow_source_text(prompt), options


def body_items(question: SetBlock, answer: SetBlock, question_name: str) -> tuple[str, list[tuple[str, str, str]], str]:
    """Return shared vignette, (label, question, answer) pairs, and mode."""
    answer_mcq = list(MCQ_ANSWER.finditer(answer.body))
    question_mcq = list(MCQ_QUESTION.finditer(question.body))
    if len(answer_mcq) >= 2:
        labels = [match.group(1) for match in answer_mcq]
        qmatches = [match for match in question_mcq if match.group(1) in labels]
        if [match.group(1) for match in qmatches] != labels:
            raise ValueError(f"Set {question.number}: MCQ labels differ: {labels} vs "
                             f"{[match.group(1) for match in qmatches]}")
        vignette = question.body[:qmatches[0].start()]
        pieces = []
        for index, (qm, am) in enumerate(zip(qmatches, answer_mcq)):
            qend = qmatches[index + 1].start() if index + 1 < len(qmatches) else len(question.body)
            aend = answer_mcq[index + 1].start() if index + 1 < len(answer_mcq) else len(answer.body)
            abody = answer.body[am.start():aend]
            if index == 0:
                abody = answer.body[:am.start()] + abody
            pieces.append((qm.group(1), question.body[qm.start():qend], abody))
        verify_slices(question, answer, vignette, pieces)
        return vignette, pieces, "multiple_choice"

    answer_parts = list(PART_ANSWER.finditer(answer.body))
    question_parts = list(PART_QUESTION.finditer(question.body))
    if not answer_parts:
        raise ValueError(f"Set {question.number}: no answer labels")
    answer_labels = [match.group(1).upper() for match in answer_parts]
    question_labels = [(match.group("part") or match.group("letter")).upper()
                       for match in question_parts]
    # The 2024 A Session 1 Set 2 question combines the rolling-yield and total
    # return calculations in Part C. Its key labels the two calculations C and D.
    combined_cd = (question_labels == ["A", "B", "C"]
                   and answer_labels == ["A", "B", "C", "D"]
                   and question_name == "2024 Level III - Mock A Session 1.pdf"
                   and question.number == 2)
    if answer_labels != question_labels and not combined_cd:
        raise ValueError(f"Set {question.number}: part labels differ: "
                         f"{question_labels} vs {answer_labels}")
    vignette = question.body[:question_parts[0].start()]
    pieces = []
    for index, qm in enumerate(question_parts):
        label = question_labels[index]
        qend = question_parts[index + 1].start() if index + 1 < len(question_parts) else len(question.body)
        am = answer_parts[index]
        aend = answer_parts[index + 1].start() if index + 1 < len(answer_parts) else len(answer.body)
        if combined_cd and index == 2:
            aend = len(answer.body)
        abody = answer.body[am.start():aend]
        if index == 0:
            abody = answer.body[:am.start()] + abody
        pieces.append((label, question.body[qm.start():qend], abody))
    verify_slices(question, answer, vignette, pieces)
    return vignette, pieces, "constructed_response"


def render_pair(pair: Pair, question_sets: list[SetBlock], answer_sets: list[SetBlock]) -> tuple[str, dict, list[dict]]:
    if [block.number for block in question_sets] != [block.number for block in answer_sets]:
        raise ValueError(f"Set sequence differs for {pair.question.name}")
    title = pair.question.stem
    lines = [
        r"\documentclass[11pt]{article}",
        r"\usepackage[a4paper,margin=0.78in]{geometry}",
        r"\usepackage{fontspec}",
        r"\setmainfont{Times New Roman}",
        r"\setmonofont{Menlo}",
        r"\usepackage{fvextra}",
        r"\usepackage{amsmath}",
        r"\usepackage[hidelinks]{hyperref}",
        r"\DefineVerbatimEnvironment{SourceText}{Verbatim}{fontsize=\footnotesize,breaklines=true,breakanywhere=true,breaksymbolleft={},breaksymbolright={}}",
        r"\setlength{\parindent}{0pt}",
        r"\setlength{\parskip}{.5em}",
        r"\begin{document}",
        f"\\title{{{tex_escape(title)}}}",
        r"\author{Paired question paper and guideline answers}",
        r"\date{}",
        r"\maketitle",
        f"\\noindent\\textit{{Question source: {tex_escape(pair.question.name)}; "
        f"answer source: {tex_escape(pair.answer_key.name)}.}}\\par",
        r"\tableofcontents",
        r"\clearpage",
    ]
    count = Counter()
    recovered_equations = 0
    item_records = []
    bank_id = re.sub(r"[^a-z0-9]+", "-", pair.question.stem.lower()).strip("-")
    for question, answer in zip(question_sets, answer_sets):
        topic_match = TOPIC.search(question.body)
        topic = topic_match.group(1).strip() if topic_match else ""
        heading = f"Question Set {question.number}" + (f": {topic}" if topic else "")
        lines += [f"\\section*{{{tex_escape(heading)}}}",
                  f"\\addcontentsline{{toc}}{{section}}{{{tex_escape(heading)}}}",
                  f"% Question PDF pages {question.first_page}-{question.last_page}; "
                  f"answer key pages {answer.first_page}-{answer.last_page}"]
        vignette, items, mode = body_items(question, answer, pair.question.name)
        count[mode] += len(items)
        lines += [r"\subsection*{Shared case and instructions}", source_block(vignette)]
        for label, qbody, abody in items:
            subtitle = f"Question {label}" if mode == "multiple_choice" else f"Part {label}"
            lines += [f"\\subsection*{{{tex_escape(subtitle)}}}",
                      r"\textbf{Question}", source_block(qbody),
                      r"\textbf{Answer}", source_block(abody)]
            equation = IMAGE_EQUATIONS.get(
                (pair.answer_key.name, pair.session, question.number, label)
            )
            if mode == "multiple_choice":
                prompt, options = options_and_prompt(qbody, label)
                correct = MCQ_ANSWER.search(abody)
                if not correct or correct.group(1) != label:
                    raise ValueError(f"{pair.question.name} set {question.number} "
                                     f"question {label}: missing answer key")
                correct_key = correct.group(2)
            else:
                prompt = reflow_source_text(re.sub(
                    rf"^[ \t]*(?:Part[ \t]+)?{re.escape(label)}\.?[ \t]*",
                    "", qbody, count=1, flags=re.IGNORECASE,
                ))
                options = []
                correct_key = None
            section_id = f"{bank_id}-set-{question.number:02d}"
            solution = reflow_source_text(abody)
            if equation:
                solution += "\n\n[Image-only source equation transcribed as LaTeX: " + equation + "]"
            item_records.append({
                "id": f"{section_id}-{'q-' if mode == 'multiple_choice' else 'part-'}{label.lower()}",
                "bank_id": bank_id,
                "bank_title": pair.question.stem,
                "section_id": section_id,
                "section_title": heading,
                "group_title": heading,
                "context_text": reflow_source_text(vignette),
                "number": label if mode == "multiple_choice" else f"Part {label}",
                "prompt_text": prompt,
                "options": options,
                "correct_key": correct_key,
                "solution_text": solution,
                "solution_math_latex": equation,
                "source_question_pdf": pair.question.name,
                "source_answer_pdf": pair.answer_key.name,
                "source_question_pages": [question.first_page, question.last_page],
                "source_answer_pages": [answer.first_page, answer.last_page],
            })
            if equation:
                caption = ("Human capital can be calculated by using the following formula:"
                           if (pair.answer_key.name, pair.session, question.number, label)
                           == ("2023_CFA_LIII_MockExamB-Answer Key.pdf", 2, 10, "B")
                           else "Formula transcribed from the answer-key graphic:")
                lines += [r"\noindent\textit{" + tex_escape(caption) + r"}",
                          r"\[" + equation + r"\]"]
                recovered_equations += 1
    lines.append(r"\end{document}")
    paired = count["multiple_choice"] + count["constructed_response"]
    report = {"question_pdf": pair.question.name, "answer_key_pdf": pair.answer_key.name,
              "session": pair.session, "question_sets": len(question_sets),
              "multiple_choice_questions": count["multiple_choice"],
              "constructed_response_parts": count["constructed_response"],
              "paired_answers": paired, "unmatched_question_ids": [],
              "unmatched_answer_ids": [], "image_equations_transcribed": recovered_equations}
    if pair.question.name == "2024 Level III - Mock A Session 1.pdf":
        report["pairing_note"] = ("Set 2 source Part C asks for both rolling yield "
                                  "and total expected return; key Parts C and D follow "
                                  "that single question.")
    return "\n".join(lines) + "\n", report, item_records


def main() -> None:
    OUTPUT.mkdir(parents=True, exist_ok=True)
    cache: dict[Path, list[list[SetBlock]]] = {}
    reports = []
    all_items = []
    for pair in pair_sources():
        question_sets = split_sets(source_text(pair.question), pair.question)
        numbers = [block.number for block in question_sets]
        if numbers != list(range(1, len(numbers) + 1)):
            raise ValueError(f"Nonsequential question sets in {pair.question.name}")
        if pair.answer_key not in cache:
            cache[pair.answer_key] = split_sessions(
                split_sets(source_text(pair.answer_key), pair.answer_key), pair.answer_key,
            )
        answer_sets = cache[pair.answer_key][pair.session - 1]
        tex, report, items = render_pair(pair, question_sets, answer_sets)
        output = OUTPUT / (pair.question.stem + ".tex")
        output.write_text(tex, encoding="utf-8")
        report["tex_file"] = str(output.relative_to(ROOT))
        reports.append(report)
        all_items.extend(items)
        print(f"{output.name}: {report['question_sets']} sets, "
              f"{report['multiple_choice_questions']} MCQs, "
              f"{report['constructed_response_parts']} constructed parts")
    if len(reports) != 24 or sum(r["question_sets"] for r in reports) != 262:
        raise ValueError("Unexpected extraction coverage")
    if len(all_items) != 967 or len({item["id"] for item in all_items}) != len(all_items):
        raise ValueError("Duplicate or missing website item IDs")
    REPORT.write_text(json.dumps(reports, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    ITEMS.write_text(json.dumps(all_items, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {len(reports)} TeX files, {REPORT.relative_to(ROOT)}, "
          f"and {ITEMS.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
