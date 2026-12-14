"""Flag likely sentence continuations still split across exam JSON lines.

The three exam builders keep table rows and question/answer labels on separate
lines. This check focuses on prose: an unpunctuated line followed by a
lowercase continuation. Review flags against the source before editing.
"""

from __future__ import annotations

from collections import Counter
from pathlib import Path
import json
import re


ROOT = Path(__file__).resolve().parents[2]
SOURCES = (
    "2022_2025_mock_items.json", "2026_mock_items.json", "pz_exam_items.json",
)
FIELDS = ("context_text", "prompt_text", "solution_text")
STRUCTURE = re.compile(
    r"^(?:[ABC][.)]\s|Correct Answer|Question Set|Question |Part |TOPIC:|LOS:|Reference:|"
    r"Exhibit |Table |Figure |Module |Learning Module |Step \d|\d+(?:\.\d+)*[.)]\s|"
    r"[ivx]+[.)]\s|[•▪◦·\-*]\s)", re.I,
)
MATH = re.compile(r"(?:\s=\s|\s[×÷±]\s|\b(?:BPV|POD|LGD|IRR|NPV)\s*=)")
INCOMPLETE_END = re.compile(
    r"\b(?:a|an|and|as|at|by|for|from|in|into|of|on|or|the|to|with|using|"
    r"between|than|that|those|its|their)$", re.I,
)


def candidate(before: str, after: str, *, conservative_table_skip: bool) -> bool:
    if not before.strip() or not after.strip():
        return False
    if " | " in before or " | " in after:
        return False
    if re.match(r"^[ABC][.)]\s", after.strip()):
        return False
    if len(after.split()) == 1 and re.search(r"[()=+\-×÷]", after):
        return False
    # A fixed-width 2025 exhibit wraps this two-part column heading.
    if before.strip() == "Expected Return" and after.strip() == "of Returns":
        return False
    incomplete_prose = (len(before.split()) >= 4 and
                        bool(INCOMPLETE_END.search(before.strip())))
    if STRUCTURE.match(after.strip()) and not incomplete_prose:
        return False
    if conservative_table_skip and (
        re.search(r" {3,}", before + after) or len(after) - len(after.lstrip()) >= 3
    ):
        return False
    left = before.rstrip()
    right = after.lstrip()
    if MATH.search(left) or MATH.search(right):
        return False
    if left.endswith((".", "?", "!", ":", "：", ";", "。", "？", "！", ")", "]")):
        return False
    if left.endswith(("\"", "'")) and len(left) > 1 and left[-2] in ".?!":
        return False
    return bool(re.match(r"[a-z]", right) or
                incomplete_prose and re.match(r"[A-Z]", right))


def main() -> None:
    total = Counter()
    examples: list[tuple[str, str, str, int, str, str]] = []
    for source in SOURCES:
        items = json.loads((ROOT / "extraction_codes/qa" / source).read_text(encoding="utf-8"))
        for item in items:
            for field in FIELDS:
                lines = str(item.get(field) or "").splitlines()
                for index, (before, after) in enumerate(zip(lines, lines[1:]), 1):
                    if candidate(before, after, conservative_table_skip=source.startswith("2022")):
                        total[source] += 1
                        if len(examples) < 80:
                            examples.append((source, item["id"], field, index,
                                             before.strip()[-95:], after.strip()[:95]))
    for source in SOURCES:
        print(f"{source}: {total[source]} likely wrapped prose boundaries")
    for example in examples:
        print(" | ".join(map(str, example)))


if __name__ == "__main__":
    main()
