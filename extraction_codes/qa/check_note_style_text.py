"""Verify that note styling has not changed the proofread LaTeX content.

Compares each current note with the pre-styling Git revision after unwrapping
only the new presentation commands. Run from any directory.
"""

from __future__ import annotations

import difflib
from pathlib import Path
import re
import subprocess


ROOT = Path(__file__).resolve().parents[2]
BASE_COMMIT = "0f0b4f9de321518721a710b0dd02af19727bf4c6"
STEMS = (
    "Core 1 Asset Allocation 笔记",
    "Core 2 Portfolio Construction 笔记",
    "Core 3 Performance Measurement 笔记",
    "Core 4 Derivatives and Risk Management 笔记",
    "Pathway-Portfolio Management 笔记",
)
SOURCE_CORRECTIONS = {
    "Core 1 Asset Allocation 笔记": (
        # Source image 44 (PDF page 34) has this emphasized heading. Replace the
        # extractor's synthetic equation caption with the source wording.
        (r"\paragraph*{Equation from source page 34}",
         r"\paragraph*{The objective function:}"),
    ),
    # Core 2 source image 2 (PDF page 13) was previously paraphrased in three
    # table cells. These phrases were corrected against the screenshot during
    # the visual styling pass, alongside the unchanged-text audit.
    "Core 2 Portfolio Construction 笔记": (
        ("Modest outperformance (20--30 bps); low active risk",
         "Modest outperformance (20 bps to 30 bps) Low active risk"),
        ("Primary factors matched, especially duration",
         "Primary factors matched (in particular, duration)"),
        ("Risk factors deviate", "Risk factors deviation"),
        # Exact orange badges omitted from five source screenshots.
        (r"\paragraph*{Text from source image 58 (page 55)}" + "\n",
         r"\paragraph*{Text from source image 58 (page 55)}" + "\n"
         + r"\noindent Example\par" + "\n"),
        (r"\paragraph*{Text from source image 61 (page 55)}" + "\n",
         r"\paragraph*{Text from source image 61 (page 55)}" + "\n"
         + r"\noindent Example-Answer\par" + "\n"),
        (r"\noindent The financial leverage multiplier",
         r"\noindent Answer\par" + "\n"
         + r"\noindent The financial leverage multiplier"),
        (r"\[D_E=(2.3", r"\noindent Answer\par" + "\n" + r"\[D_E=(2.3"),
        (r"\[\sigma_{\Delta E/E}^{2}=64",
         r"\noindent Answer\par" + "\n"
         + r"\[\sigma_{\Delta E/E}^{2}=64"),
    ),
    "Core 3 Performance Measurement 笔记": (
        # Orange Example badges from six text-only source screenshots.
        *tuple(
            (f"\\paragraph*{{Text from source image {number} (page {page})}}\n",
             f"\\paragraph*{{Text from source image {number} (page {page})}}\n"
             + r"\noindentExample\par" + "\n")
            for number, page in ((12, 7), (15, 10), (17, 12),
                                 (18, 12), (19, 12), (20, 13))
        ),
        ("Factor marginal contribution to total and specific risk",
         "Factor marginal contribution to total risk and specific risk"),
        ("The fund sponsor hires value and growth portfolio managers.",
         "The fund sponsor hires two managers to manage the fund: Value Portfolio Manager and Growth Portfolio Manager."),
    ),
    "Pathway-Portfolio Management 笔记": (
        # Source PDF page 167, image 1 has an orange/bold Example heading
        # that the earlier editable calculation transcription omitted.
        (r"A manager executes a buy order at \$30.50;",
         r"{\small\noindent Example:\par}" + "\n"
         + r"A manager executes a buy order at \$30.50;"),
    ),
}


def argument(text: str, start: int) -> tuple[str, int]:
    if start >= len(text) or text[start] != "{":
        raise ValueError(f"Expected a braced argument near {text[start:start + 40]!r}")
    depth = 1
    index = start + 1
    while index < len(text):
        if text[index] == "\\" and index + 1 < len(text) and text[index + 1] in "{}":
            index += 2
            continue
        if text[index] == "{":
            depth += 1
        elif text[index] == "}":
            depth -= 1
            if depth == 0:
                return text[start + 1:index], index + 1
        index += 1
    raise ValueError("Unclosed styling argument")


def strip_style(text: str) -> str:
    diagram = (r"\begin{center}\includegraphics[width=\linewidth,height=.28\textheight,"
               r"keepaspectratio]{c4_p031_i2.png}\end{center}" + "\n")
    text = text.replace(diagram, "")
    text = text.replace(r"\allowbreak", "")
    text = re.sub(r"\\(?:cellcolor|rowcolor)\{[^{}]+\}", "", text)
    wrappers = {"textbf": 1, "boldsymbol": 1, "textcolor": 2,
                "colorbox": 2, "fcolorbox": 3, "underline": 1,
                "emph": 1, "resizebox": 3}
    output = []
    index = 0
    while index < len(text):
        matched = False
        for name, count in wrappers.items():
            command = "\\" + name
            if not text.startswith(command, index):
                continue
            next_index = index + len(command)
            if next_index >= len(text) or text[next_index] != "{":
                continue
            args = []
            for _ in range(count):
                value, next_index = argument(text, next_index)
                args.append(value)
            output.append(strip_style(args[-1]))
            index = next_index
            matched = True
            break
        if not matched:
            output.append(text[index])
            index += 1
    return "".join(output)


def body(text: str) -> str:
    marker = r"\begin{document}"
    return text.split(marker, 1)[1] if marker in text else text


def main() -> None:
    failures = 0
    for stem in STEMS:
        relative = f"extracted_files/{stem}.tex"
        base = subprocess.check_output(["git", "show", f"{BASE_COMMIT}:{relative}"], cwd=ROOT).decode("utf-8")
        current = (ROOT / relative).read_text(encoding="utf-8")
        before = strip_style(body(base))
        after = strip_style(body(current))
        for original, corrected in SOURCE_CORRECTIONS.get(stem, ()):
            expected_count = 2 if original == "Factor marginal contribution to total and specific risk" else 1
            if before.count(original) != expected_count:
                raise ValueError(f"Baseline correction target count changed: {original}")
            before = before.replace(original, corrected)
        if before == after:
            label = ("style-only changes plus documented screenshot corrections"
                     if stem in SOURCE_CORRECTIONS else "proofread text unchanged")
            print(f"PASS: {stem}: {label}")
            continue
        failures += 1
        diff = difflib.unified_diff(before.splitlines(), after.splitlines(),
                                    fromfile="pre-styling", tofile="styled", lineterm="")
        print(f"FAIL: {stem}\n" + "\n".join(list(diff)[:80]))
    if failures:
        raise SystemExit(f"{failures} note files changed text beyond styling")


if __name__ == "__main__":
    main()
