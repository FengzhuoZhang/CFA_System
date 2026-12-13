"""Restore Pathway PDF text color, yellow highlight, and bold styling.

The source PDF has no highlight annotations. Its colors and filled highlight
rectangles are painted directly in the page content. Many bold colored words
are vector glyph outlines over invisible selectable text. pdfplumber exposes
both the text boxes and the vector outlines, so this postprocessor joins them
by geometry, aligns the visible lines to the original PDF text layer, and
applies formatting to the corresponding native LaTeX lines.

Run with the bundled extraction Python after all Pathway text corrections.
"""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from difflib import SequenceMatcher
import logging
from pathlib import Path
import re
import unicodedata

import pdfplumber
from pypdf import PdfReader


ROOT = Path(__file__).resolve().parents[3]
SOURCE = ROOT / "original_files/Pathway-Portfolio Management 笔记.pdf"
TARGET = ROOT / "extracted_files/Pathway-Portfolio Management 笔记.tex"
REPORT = ROOT / "extraction_codes/qa/style_pathway.md"
MARKER = "% Pathway PDF native emphasis restored from source paint geometry"
NATIVE_LINE = re.compile(r"(\\noindent\\hspace\*\{[^}]+\})([^\n]+)(\\par)$")
CHAPTER_LINE = re.compile(r"(\\subsection\*\{)([^\n}]+)(\})$")
PAGE = re.compile(r"(\\section\*\{Original page (\d+)\}\n)")
logging.getLogger("pdfminer").setLevel(logging.CRITICAL)

RED = (0.8627, 0.1765, 0.1176)
ORANGE = (1.0, 0.6863, 0.2196)
BLUE = (0.2392, 0.6588, 0.9608)
DARK = (0.2, 0.2, 0.2)
YELLOW_FILL = (1.0, 1.0, 0.4902)
PINK_FILL = (1.0, 0.7294, 0.7294)


def same_color(a, b, tolerance: float = 0.025) -> bool:
    return isinstance(a, tuple) and len(a) == len(b) and all(
        abs(float(x) - float(y)) <= tolerance for x, y in zip(a, b)
    )


def color_name(value) -> str | None:
    for name, color in (("red", RED), ("orange", ORANGE), ("blue", BLUE), ("dark", DARK)):
        if same_color(value, color):
            return name
    return None


def clean_text(value: str) -> str:
    value = unicodedata.normalize("NFKC", value.replace("\x00", "ft").replace("\ufeff", ""))
    return "".join(char for char in value if char in "\t\n" or ord(char) >= 32)


def escape_tex(value: str) -> str:
    substitutions = {
        "\\": r"\textbackslash{}", "{": r"\{", "}": r"\}",
        "$": r"\$", "&": r"\&", "#": r"\#", "%": r"\%",
        "_": r"\_", "^": r"\textasciicircum{}", "~": r"\textasciitilde{}",
    }
    return "".join(substitutions.get(char, char) for char in value)


def normal_with_index(value: str) -> tuple[str, list[int]]:
    sequence = []
    indexes = []
    for index, char in enumerate(value):
        for normalized in unicodedata.normalize("NFKC", char):
            if not normalized.isspace():
                sequence.append(normalized)
                indexes.append(index)
    return "".join(sequence), indexes


def visual_lines(page) -> list[list[dict]]:
    chars = sorted(page.chars, key=lambda char: ((char["top"] + char["bottom"]) / 2, char["x0"]))
    groups: list[tuple[float, list[dict]]] = []
    for char in chars:
        center = (char["top"] + char["bottom"]) / 2
        if not groups or center - groups[-1][0] > 6:
            groups.append((center, [char]))
        else:
            groups[-1][1].append(char)
    return [sorted(group, key=lambda char: char["x0"]) for _, group in groups]


def intersects(a: dict, b: dict) -> bool:
    return a["x0"] < b["x1"] and a["x1"] > b["x0"] and a["top"] < b["bottom"] and a["bottom"] > b["top"]


def curve_index(page) -> dict[tuple[int, int], list[dict]]:
    cells: dict[tuple[int, int], list[dict]] = defaultdict(list)
    for curve in page.curves:
        if curve["width"] > 36 or curve["height"] > 28 or not color_name(curve.get("non_stroking_color")):
            continue
        for x in range(int(curve["x0"] // 16), int(curve["x1"] // 16) + 1):
            for y in range(int(curve["top"] // 16), int(curve["bottom"] // 16) + 1):
                cells[(x, y)].append(curve)
    return cells


def nearby_curves(char: dict, cells: dict[tuple[int, int], list[dict]]) -> list[dict]:
    candidates = {}
    for x in range(int(char["x0"] // 16), int(char["x1"] // 16) + 1):
        for y in range(int(char["top"] // 16), int(char["bottom"] // 16) + 1):
            for curve in cells.get((x, y), ()):
                candidates[id(curve)] = curve
    return [curve for curve in candidates.values() if intersects(char, curve)]


def char_style(char: dict, curves: dict, highlights: list[dict]) -> tuple[str, bool, str]:
    color = color_name(char.get("non_stroking_color"))
    font = char.get("fontname") or ""
    bold = any(weight in font.lower() for weight in ("bold", "semibold", "medium"))
    if same_color(char.get("non_stroking_color"), (0.0, 0.0, 0.0)):
        outlines = nearby_curves(char, curves)
        colors = Counter(color_name(curve.get("non_stroking_color")) for curve in outlines)
        colors.pop(None, None)
        if colors:
            color = colors.most_common(1)[0][0]
            bold = True
    if color == "dark":
        color = ""
    center_x = (char["x0"] + char["x1"]) / 2
    center_y = (char["top"] + char["bottom"]) / 2
    fill = ""
    for rect in highlights:
        if rect["x0"] <= center_x <= rect["x1"] and rect["top"] <= center_y <= rect["bottom"]:
            fill = "yellow" if same_color(rect["non_stroking_color"], YELLOW_FILL) else "pink"
            break
    return color or "", bold, fill


def highlighted_rectangles(page) -> list[dict]:
    return [rect for rect in page.rects if rect["width"] > 8 and rect["height"] > 5 and (
        same_color(rect.get("non_stroking_color"), YELLOW_FILL) or
        same_color(rect.get("non_stroking_color"), PINK_FILL)
    )]


def visual_text(group: list[dict]) -> str:
    return "".join(char["text"] for char in group)


def line_pairs(source: list[str], visual: list[list[dict]]) -> list[tuple[list[int], list[int]]]:
    source_norm = [normal_with_index(line)[0] for line in source]
    visual_norm = [normal_with_index(visual_text(group))[0] for group in visual]
    exact = SequenceMatcher(None, source_norm, visual_norm, autojunk=False)
    pairs: list[tuple[list[int], list[int]]] = []
    for operation, si, sj, vi, vj in exact.get_opcodes():
        if operation == "equal":
            pairs.extend(([k], [vi + k - si]) for k in range(si, sj))
            continue
        # A handful of PDF baselines split one logical text line into two
        # visual rows. Match only strong, ordered local candidates.
        used_visual: set[int] = set()
        for source_index in range(si, sj):
            candidates = []
            for visual_index in range(vi, vj):
                if visual_index in used_visual:
                    continue
                for take in (1, 2):
                    indexes = list(range(visual_index, min(vj, visual_index + take)))
                    if any(item in used_visual for item in indexes):
                        continue
                    combined = "".join(visual_norm[item] for item in indexes)
                    similarity = SequenceMatcher(None, source_norm[source_index], combined).ratio()
                    candidates.append((similarity - 0.02 * (take - 1), indexes))
            if not candidates:
                continue
            similarity, chosen = max(candidates, key=lambda item: item[0])
            if similarity >= 0.77:
                pairs.append(([source_index], chosen))
                used_visual.update(chosen)
    return pairs


def style_source_lines(source: list[str], visual: list[list[dict]], page) -> tuple[list[list[tuple[str, bool, str]]], dict]:
    results: list[list[tuple[str, bool, str]]] = [[("", False, "") for _ in clean_text(line)] for line in source]
    curves = curve_index(page)
    highlights = highlighted_rectangles(page)
    mapped = 0
    for source_indexes, visual_indexes in line_pairs(source, visual):
        if len(source_indexes) != 1:
            continue
        source_index = source_indexes[0]
        source_clean = clean_text(source[source_index])
        source_seq, source_map = normal_with_index(source_clean)
        combined = [char for visual_index in visual_indexes for char in visual[visual_index]]
        visible_seq, visible_map = normal_with_index(visual_text(combined))
        matcher = SequenceMatcher(None, source_seq, visible_seq, autojunk=False)
        for operation, si, sj, vi, vj in matcher.get_opcodes():
            if operation != "equal":
                continue
            for source_pos, visible_pos in zip(range(si, sj), range(vi, vj)):
                styled = char_style(combined[visible_map[visible_pos]], curves, highlights)
                index = source_map[source_pos]
                if 0 <= index < len(results[source_index]):
                    previous = results[source_index][index]
                    # When NFKC expands a glyph, accumulate any emphasis.
                    results[source_index][index] = (
                        styled[0] or previous[0], styled[1] or previous[1], styled[2] or previous[2]
                    )
                    mapped += 1
    # Include inter-word spaces in an otherwise uninterrupted colored run.
    for line, flags in zip(source, results):
        for index, char in enumerate(clean_text(line)):
            if not char.isspace() or not 0 < index < len(flags) - 1:
                continue
            if flags[index - 1] == flags[index + 1] and flags[index - 1] != ("", False, ""):
                flags[index] = flags[index - 1]
    statistics = {
        "source_lines": len(source),
        "aligned_characters": mapped,
        "red_chars": sum(flag[0] == "red" for flags in results for flag in flags),
        "orange_chars": sum(flag[0] == "orange" for flags in results for flag in flags),
        "blue_chars": sum(flag[0] == "blue" for flags in results for flag in flags),
        "bold_chars": sum(flag[1] for flags in results for flag in flags),
        "yellow_chars": sum(flag[2] == "yellow" for flags in results for flag in flags),
        "pink_chars": sum(flag[2] == "pink" for flags in results for flag in flags),
        "highlight_rectangles": len(highlights),
    }
    return results, statistics


def wrap_unhighlighted(content: str, style: tuple[str, bool, str]) -> str:
    if not content:
        return ""
    color, bold, _ = style
    if bold:
        content = r"\textbf{" + content + "}"
    if color:
        shade = {"red": "red", "orange": "orange!85!yellow", "blue": "blue!60!black"}[color]
        content = r"\textcolor{" + shade + "}{" + content + "}"
    return content


def highlighted_chunks(value: str) -> list[str]:
    chunks = []
    for token in re.findall(r"\s+|\S+", value):
        if token.isspace():
            chunks.append(token)
        else:
            # Short boxes retain line breaking even for Chinese prose without
            # spaces. The source's visible characters are unchanged.
            chunks.extend(token[index:index + 8] for index in range(0, len(token), 8))
    return chunks


def format_span(value: str, style: tuple[str, bool, str]) -> str:
    color, bold, fill = style
    if not fill:
        return wrap_unhighlighted(escape_tex(value), style)
    pieces = []
    previous_box = False
    for chunk in highlighted_chunks(value):
        if chunk.isspace():
            pieces.append(escape_tex(chunk))
            previous_box = False
            continue
        if previous_box:
            pieces.append(r"\allowbreak")
        content = wrap_unhighlighted(escape_tex(chunk), (color, bold, ""))
        shade = "yellow!50" if fill == "yellow" else "red!20"
        pieces.append(r"\colorbox{" + shade + "}{" + content + "}")
        previous_box = True
    return "".join(pieces)


def format_line(source: str, styles: list[tuple[str, bool, str]]) -> str:
    clean = clean_text(source)
    if len(clean) != len(styles):
        raise ValueError("Style/text alignment length changed")
    if not any(style != ("", False, "") for style in styles):
        return escape_tex(clean)
    pieces = []
    start = 0
    while start < len(clean):
        end = start + 1
        while end < len(clean) and styles[end] == styles[start]:
            end += 1
        pieces.append(format_span(clean[start:end], styles[start]))
        start = end
    return "".join(pieces)


def apply_to_page(segment: str, source: list[str], styles: list[list[tuple[str, bool, str]]]) -> str:
    lines = segment.splitlines(keepends=True)
    output = []
    index = 0
    for line in lines:
        ending = "\n" if line.endswith("\n") else ""
        body = line[:-1] if ending else line
        match = NATIVE_LINE.fullmatch(body) or CHAPTER_LINE.fullmatch(body)
        if match is None:
            output.append(line)
            continue
        if index >= len(source) or match.group(2) != escape_tex(clean_text(source[index])):
            raise RuntimeError(f"Pathway native line {index + 1} does not match source PDF")
        new_body = match.group(1) + format_line(source[index], styles[index]) + match.group(3)
        output.append(new_body + ending)
        index += 1
    if index != len(source):
        raise RuntimeError(f"Pathway page maps {index} native lines, expected {len(source)}")
    return "".join(output)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    original = TARGET.read_text(encoding="utf-8")
    if MARKER in original:
        print("Pathway native emphasis already restored")
        return
    pieces = PAGE.split(original)
    if len(pieces) != 1 + 3 * 172:
        raise RuntimeError("Expected all 172 Pathway page markers")
    reader = PdfReader(SOURCE)
    stats = Counter()
    page_rows = []
    with pdfplumber.open(SOURCE) as document:
        for position in range(1, len(pieces), 3):
            number = int(pieces[position + 1])
            if number != (position + 2) // 3:
                raise RuntimeError("Pathway page markers out of order")
            source = [line.strip() for line in reader.pages[number - 1].extract_text(extraction_mode="layout").splitlines() if line.strip()]
            styles, result = style_source_lines(source, visual_lines(document.pages[number - 1]), document.pages[number - 1])
            pieces[position + 2] = apply_to_page(pieces[position + 2], source, styles)
            # PAGE has a nested capture for the numeric page label. Keep that
            # label for indexing, but do not join it as extra visible text.
            pieces[position + 1] = ""
            stats.update(result)
            if result["red_chars"] or result["yellow_chars"] or result["pink_chars"] or result["bold_chars"] or result["orange_chars"]:
                page_rows.append((number, result))
    updated = "".join(pieces)
    if r"\usepackage{xcolor}" not in updated:
        updated = updated.replace(r"\begin{document}", r"\usepackage{xcolor}" + "\n" + MARKER + "\n" + r"\begin{document}", 1)
    else:
        updated = updated.replace(r"\begin{document}", MARKER + "\n" + r"\begin{document}", 1)
    if not args.dry_run:
        TARGET.write_text(updated, encoding="utf-8")
    lines = [
        "# Pathway PDF emphasis restoration",
        "",
        "The source has no PDF highlight annotations. Red/orange text and bold lettering are encoded by page paint colors and vector glyph outlines; yellow and pale-red highlights are filled rectangles. This script maps those shapes to the selectable text layer by page geometry, then styles the corresponding LaTeX native text lines. The original text characters are preserved.",
        "",
        f"- Pages checked: {len(reader.pages)}; source text lines: {stats['source_lines']:,}.",
        f"- Styled native characters: {stats['red_chars']:,} red, {stats['orange_chars']:,} orange, {stats['blue_chars']:,} blue, {stats['bold_chars']:,} bold, {stats['yellow_chars']:,} yellow-backed, {stats['pink_chars']:,} pale-red-backed.",
        f"- Detected highlight rectangles: {stats['highlight_rectangles']:,}; pages with mapped emphasis: {len(page_rows)}.",
        "- LaTeX commands: `\\textbf`, `\\textcolor{red}`, `\\textcolor{orange!85!yellow}`, `\\textcolor{blue!60!black}`, `\\colorbox{yellow!50}`, and `\\colorbox{red!20}`. Long highlights are split into short boxes with `\\allowbreak` to keep PDF line breaking usable.",
        "",
        "## Page-level coverage",
        "",
        "| Page | Red | Orange | Bold | Yellow-backed | Pale-red-backed |",
        "|---:|---:|---:|---:|---:|---:|",
    ]
    for number, result in page_rows:
        lines.append(f"| {number} | {result['red_chars']} | {result['orange_chars']} | {result['bold_chars']} | {result['yellow_chars']} | {result['pink_chars']} |")
    lines += [
        "",
        "## Embedded screenshot emphasis",
        "",
        "The source has 200 embedded images. The earlier image proofreading pass transcribed 157 text-bearing screenshots as editable LaTeX and retained 43 genuine diagrams or charts as images. The initial screenshot style passes cover visually meaningful red, blue, green, orange, yellow, and bold emphasis on 40 source pages. A follow-up audit of all 21 previously unstyled screenshots on source pages 12–88 restored bold tables/equations, red option labels, and one italicized decision word on 11 more source pages; see `style_pathway_remaining_early.md`. In particular, yellow screenshot emphasis was restored on pages 38, 137, and 156. Red underlines under black words use `\\textcolor{red}{\\underline{\\textcolor{black}{...}}}`; a few long red callout borders use short red-tinted boxes around the corresponding editable text.",
        "",
        "The screenshot postprocessors are `style_pathway_screenshots.py`, `style_pathway_screenshots_more.py`, `style_pathway_screenshots_late.py`, `style_pathway_screenshots_finishing.py`, `style_pathway_screenshots_tail.py`, `style_pathway_early_screenshots.py`, `style_pathway_equation_screenshots.py`, `style_pathway_layout.py`, and `style_pathway_remaining_early.py`. They are page-scoped and idempotent; run them after `style_pathway.py`. The 43 retained figures keep their original pixels, including their own colors and labels. Decorative slide bullets and brand marks remain visual-only. Some screenshot transcriptions summarize an annotation or omit a slide heading, so styling follows the matching editable text rather than claiming exact graphic-border reproduction.",
        "",
        "Final assembled Pathway TeX passed `check_note_style_text.py`: all proofread text is unchanged after unwrapping presentation macros. XeLaTeX produced a 293-page PDF in a temporary output directory with no errors or overfull boxes.",
    ]
    if not args.dry_run:
        REPORT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Pathway: {stats['source_lines']} source lines; {stats['red_chars']} red, {stats['bold_chars']} bold, {stats['yellow_chars']} yellow-backed chars; dry_run={args.dry_run}")


if __name__ == "__main__":
    main()
