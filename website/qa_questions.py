"""Independent source-to-website checks for the six CFA question banks.

Run after build_questions.py. This checks that every source question appears in
order, that module boundaries survive, and that every automatically graded key
is supported by the corresponding source solution.
"""

from __future__ import annotations

from collections import Counter
import json
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[1]
QUESTIONS = ROOT / "website/data/questions.json"
SOURCES = {
    "core1": "Core 1 Asset Allocation 题库.tex",
    "core2": "Core 2 Portfolio Construction 题库.tex",
    "core3": "Core 3 Performance Measurement 题库.tex",
    "core4": "Core 4 Derivatives and Risk Management 题目.tex",
    "core5": "Core5：Ethical and ProfessionalStandards题库.tex",
    "pathway": "Pathway-Portfolio Management 题库.tex",
}
QUESTION_HEADING = re.compile(r"\\subsection\{Question\s+(\d+)\}")
MODULE_HEADING = re.compile(r"\\section\{")
SOLUTION_HEADING = re.compile(r"\\textbf\{Solution\s+\d+\}")


def source_key(solution: str) -> str | None:
    text = solution[:900]
    text = text.replace(r"\emph{s}", "s")
    text = re.sub(r"\[A-Za-z]+\{([^}]*)\}", r"\1", text)
    text = " ".join(text.split())
    text = text.replace("c orrect", "correct").replace("i s correct", "is correct")
    patterns = (
        r"\bThe correct answer is\s+([A-D])\b",
        r"\b([A-D])\s+is\s+(?:the\s+|a\s+)?correct(?:\s+answer)?\b",
        r"\b([A-D])\s+is\s+an\s+incorrect statement\b",
    )
    matches = [m for pattern in patterns for m in re.finditer(pattern, text, re.I)]
    return min(matches, key=lambda m: m.start()).group(1).upper() if matches else None


def source_questions(path: Path):
    source = path.read_text(encoding="utf-8")
    modules = list(MODULE_HEADING.finditer(source))
    headings = list(QUESTION_HEADING.finditer(source))
    rows = []
    for index, heading in enumerate(headings):
        end = headings[index + 1].start() if index + 1 < len(headings) else len(source)
        chunk = source[heading.end():end]
        solution = SOLUTION_HEADING.search(chunk)
        module_index = sum(m.start() < heading.start() for m in modules)
        rows.append({
            "number": heading.group(1),
            "module_index": module_index,
            "solution": chunk[solution.end():] if solution else "",
        })
    table_count = len(re.findall(r"\\begin\{(?:longtable|tabular)\}", source))
    return rows, len(modules), len(re.findall(r"\\subsubsection\{", source)), table_count


def main() -> None:
    questions = json.loads(QUESTIONS.read_text(encoding="utf-8"))
    if len({q["id"] for q in questions}) != len(questions):
        raise AssertionError("Duplicate question IDs")
    errors = []
    total_graded = 0
    for bank, filename in SOURCES.items():
        source, module_count, vignette_count, table_count = source_questions(ROOT / "extracted_files" / filename)
        generated = [q for q in questions if q["bank_id"] == bank]
        if len(source) != len(generated):
            errors.append(f"{bank}: source {len(source)} questions, website {len(generated)}")
        sections = list(dict.fromkeys(q["section_id"] for q in generated))
        if len(sections) != module_count:
            errors.append(f"{bank}: source {module_count} modules, website {len(sections)}")
        group_count = len(set(q["group_id"] for q in generated))
        if group_count < vignette_count:
            errors.append(f"{bank}: source {vignette_count} vignettes, website {group_count} groups")
        contexts = {}
        for question in generated:
            group_id = question["group_id"]
            if group_id and group_id in contexts and contexts[group_id] != question["context_html"]:
                errors.append(f"{bank}: inconsistent shared context for {group_id}")
            contexts[group_id] = question["context_html"]
        rendered_tables = (
            sum(context.count("<table") for context in contexts.values())
            + sum(q["prompt_html"].count("<table") + q["solution_html"].count("<table")
                  for q in generated)
        )
        if rendered_tables != table_count:
            errors.append(f"{bank}: source {table_count} tables, website {rendered_tables}")
        graded = 0
        for index, (raw, question) in enumerate(zip(source, generated), 1):
            if str(question["number"]) != raw["number"]:
                errors.append(f"{bank} index {index}: source Q{raw['number']}, website Q{question['number']}")
            if question["section_id"] != sections[raw["module_index"] - 1]:
                errors.append(f"{bank} index {index}: module assignment differs")
            if not question["prompt_html"] or not question["solution_html"]:
                errors.append(f"{bank} index {index}: missing prompt or solution")
            if question["grading_status"] == "graded":
                graded += 1
                options = [option["key"] for option in question["options"]]
                key = question["correct_key"]
                if len(options) < 2 or len(set(options)) != len(options) or key not in options:
                    errors.append(f"{bank} index {index}: invalid options/key {options}/{key}")
                expected = source_key(raw["solution"])
                if expected != key:
                    errors.append(f"{bank} index {index}: source key {expected}, website key {key}")
            elif question["correct_key"] is not None:
                errors.append(f"{bank} index {index}: ungraded question exposes a key")
        total_graded += graded
        print(f"{bank}: {len(source)} questions, {module_count} modules, "
              f"{vignette_count} vignettes, {graded} graded, {table_count} tables")
    print(f"Total: {len(questions)} questions; {total_graded} graded")
    if errors:
        print("\n".join(errors))
        raise SystemExit(f"{len(errors)} QA discrepancies")
    print("Question order, structure, and graded source keys match")


if __name__ == "__main__":
    main()
