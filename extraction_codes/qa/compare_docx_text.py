"""Compare source DOCX and extracted LaTeX text at word level.

Run from the workspace root: python3 extraction_codes/qa/compare_docx_text.py
Reports are written to extraction_codes/qa/diffs/. They are review aids: content
carried by embedded source images must still be checked against those images.
"""

from __future__ import annotations

from dataclasses import dataclass
from difflib import SequenceMatcher
from pathlib import Path
import re
import subprocess


ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "original_files"
FINAL = ROOT / "extracted_files"
OUT = Path(__file__).resolve().parent / "diffs"
STEMS = [
    "Core 1 Asset Allocation 题库",
    "Core 2 Portfolio Construction 题库",
    "Core 3 Performance Measurement 题库",
    "Core 4 Derivatives and Risk Management 题目",
    "Core5：Ethical and ProfessionalStandards题库",
    "Pathway-Portfolio Management 题库",
]
TOKEN = re.compile(r"\d+(?:[.,]\d+)*%?|[\w]+(?:[’'-][\w]+)*", re.UNICODE)


@dataclass
class Word:
    value: str
    line: int


def plain(path: Path, format_name: str) -> str:
    result = subprocess.run(
        ["pandoc", "-f", format_name, "-t", "plain", "--wrap=none", str(path)],
        check=True,
        capture_output=True,
        text=True,
    )
    return result.stdout


def latex_visible_text(path: Path) -> str:
    """Extract displayed prose and table-cell values without Pandoc's table loss."""
    value = path.read_text(encoding="utf-8")
    value = value.split(r"\begin{document}", 1)[1]
    value = re.sub(r"\\includegraphics(?:\[[^\]]*\])?\{[^}]*\}", " ", value)
    value = re.sub(r"^\\(?:begin|end)\{[^}]+\}[^\n]*$", " ", value, flags=re.M)
    value = re.sub(r"\\hypertarget\{[^}]*\}\{%?", " ", value)
    value = re.sub(r"\\label\{[^}]*\}", " ", value)
    for escaped, literal in [(r"\%", "%"), (r"\$", "$"), (r"\&", "&"), (r"\_", "_")]:
        value = value.replace(escaped, literal)
    value = re.sub(r"\\[A-Za-z]+\*?(?:\[[^\]]*\])?", " ", value)
    value = re.sub(r"\\[^A-Za-z\s]", " ", value)
    return value.replace("{", " ").replace("}", " ").replace("&", " ")


def words(text: str) -> list[Word]:
    # Fix line wrap hyphenation present in the Word versions of the question banks.
    text = re.sub(r"([A-Za-z]+)-[ \t]*\n\s*([a-z]+)", r"\1\2", text)
    text = text.replace("’", "'").replace("–", "-").replace("—", "-")
    result = []
    line = 1
    last = 0
    for match in TOKEN.finditer(text):
        line += text.count("\n", last, match.start())
        result.append(Word(match.group().lower(), line))
        last = match.end()
    return result


def main() -> None:
    OUT.mkdir(exist_ok=True, parents=True)
    for stem in STEMS:
        source = words(plain(SOURCE / f"{stem}.docx", "docx"))
        final = words(latex_visible_text(FINAL / f"{stem}.tex"))
        matches = SequenceMatcher(
            None,
            [word.value for word in source],
            [word.value for word in final],
            autojunk=True,
        ).get_opcodes()
        changed = [op for op in matches if op[0] != "equal"]
        exact = sum(a2 - a1 for action, a1, a2, _, _ in matches if action == "equal")
        lines = [
            f"{stem}",
            f"Source tokens: {len(source)}; LaTeX tokens: {len(final)}; exact aligned tokens: {exact}",
            f"Difference blocks: {len(changed)}",
            "",
        ]
        for n, (action, a1, a2, b1, b2) in enumerate(changed, 1):
            before = " ".join(word.value for word in source[max(0, a1 - 8) : a1])
            after = " ".join(word.value for word in source[a2 : a2 + 8])
            src = " ".join(word.value for word in source[a1:a2])
            dst = " ".join(word.value for word in final[b1:b2])
            sl = source[min(a1, len(source) - 1)].line
            fl = final[min(b1, len(final) - 1)].line
            lines.extend(
                [
                    f"[{n}] {action} source line {sl}, LaTeX line {fl} ({a2-a1} → {b2-b1} tokens)",
                    f"  Context before: {before}",
                    f"  Source: {src or '∅'}",
                    f"  LaTeX: {dst or '∅'}",
                    f"  Context after: {after}",
                    "",
                ]
            )
        target = OUT / f"{stem}.txt"
        target.write_text("\n".join(lines), encoding="utf-8")
        print(f"{stem}: {len(source)} → {len(final)} tokens; {exact} exact; {len(changed)} blocks")


if __name__ == "__main__":
    main()
