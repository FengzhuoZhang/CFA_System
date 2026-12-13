"""Restore native-text color, yellow highlighting, and bold in Core 1/2 notes.

The source PDFs paint these styles directly into their text/rectangle streams;
they are not PDF Highlight annotations.  Character geometry from pdfplumber is
aligned with the PDF text layer that generated the existing LaTeX.  Styling is
then inserted without changing any source text or page order.  Run after
line_proof_core12.py.  This file is idempotent.
"""

from __future__ import annotations

from collections import Counter
import difflib
import logging
from pathlib import Path
import re
import sys
import unicodedata

import pdfplumber


ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "extraction_codes" / "pdf"))
from cfa_convert_pdfs import escape, get_pages, text_lines  # noqa: E402


logging.getLogger("pdfminer").setLevel(logging.ERROR)
STEMS = (
    "Core 1 Asset Allocation 笔记",
    "Core 2 Portfolio Construction 笔记",
)
MARKER = "% Core 1/2 native PDF emphasis restored"
IMAGE_MARKER = "% Core 1/2 source-image emphasis restored"
TEX_IMAGE_MARKER = "% Core 1/2 hand-transcribed screenshot emphasis restored"
GAP_MARKER = "% Core 1/2 final screenshot emphasis audit complete"
DETAIL_MARKER = "% Core 2 screenshot legend and balance-sheet emphasis restored"
PAGE = re.compile(r"\\subsection\*\{Source page (\d+)\}")
NATIVE = re.compile(r"(\\begingroup\\small\n)(.*?)(\\endgroup)", re.S)
PALETTE = (
    ((0.8627, 0.1765, 0.1176), "red"),
    ((1.0, 0.6863, 0.2196), "orange"),
    ((0.2392, 0.6588, 0.9608), "blue"),
    ((0.4588, 0.7882, 0.251), "green"),
)
RADICALS = str.maketrans({
    "⻛": "风", "⻓": "长", "⻉": "贝", "⻆": "角", "⻅": "见",
    "⺠": "民", "⻢": "马", "⻔": "门",
})


def rgb_matches(value, target, tolerance=0.014) -> bool:
    return isinstance(value, tuple) and len(value) == 3 and all(
        abs(float(a) - b) <= tolerance for a, b in zip(value, target)
    )


def style_of_char(char: dict, yellow_rects: list[dict]) -> tuple[str | None, bool, bool]:
    color = char.get("non_stroking_color")
    emphasis_color = next((name for rgb, name in PALETTE if rgb_matches(color, rgb)), None)
    bold = rgb_matches(color, (0, 0, 0), 0.015) or any(
        name in (char.get("fontname") or "") for name in ("Semibold", "Medium", "Bold")
    )
    x = (char["x0"] + char["x1"]) / 2
    y = (char["top"] + char["bottom"]) / 2
    highlighted = any(
        rect["x0"] - 0.2 <= x <= rect["x1"] + 0.2
        and rect["top"] - 0.2 <= y <= rect["bottom"] + 0.2
        for rect in yellow_rects
    )
    return emphasis_color, bold, highlighted


def canonical(char: str) -> str:
    return "".join(
        glyph for glyph in unicodedata.normalize("NFKC", char.translate(RADICALS))
        if not glyph.isspace()
    )


def source_lines(raw_page: str) -> list[str]:
    return [re.sub(r" {3,}", "  ", line.strip())
            for line in raw_page.splitlines() if line.strip()]


def align_styles(page, lines: list[str]) -> tuple[list[list[tuple]], Counter]:
    yellow_rects = [rect for rect in page.rects if
                    rgb_matches(rect.get("non_stroking_color"), (1.0, 1.0, 0.4902))]
    source = []
    source_styles = []
    for char in page.chars:
        style = style_of_char(char, yellow_rects)
        for glyph in canonical(char["text"]):
            source.append(glyph)
            source_styles.append(style)
    target = []
    target_positions = []
    for line_number, line in enumerate(lines):
        for char_number, char in enumerate(line):
            for glyph in canonical(char):
                target.append(glyph)
                target_positions.append((line_number, char_number))
    assigned = [[(None, False, False) for _ in line] for line in lines]
    counts = Counter()
    matcher = difflib.SequenceMatcher(None, source, target, autojunk=False)
    for tag, first, last, target_first, _ in matcher.get_opcodes():
        if tag != "equal":
            continue
        for source_index, target_index in zip(range(first, last), range(target_first, target_first + last - first)):
            line_number, char_number = target_positions[target_index]
            color, bold, yellow = source_styles[source_index]
            if not (color or bold or yellow):
                continue
            old_color, old_bold, old_yellow = assigned[line_number][char_number]
            assigned[line_number][char_number] = (
                color or old_color, bold or old_bold, yellow or old_yellow
            )
            counts["styled_matched"] += 1
    counts["source_chars"] = len(source)
    counts["target_chars"] = len(target)
    counts["matched_chars"] = sum(last - first for tag, first, last, _, _ in matcher.get_opcodes() if tag == "equal")
    counts["yellow_rects"] = len(yellow_rects)
    for color, bold, yellow in source_styles:
        if color:
            counts[f"source_{color}"] += 1
        if bold:
            counts["source_bold"] += 1
        if yellow:
            counts["source_yellow"] += 1
    for row in assigned:
        for color, bold, yellow in row:
            if color:
                counts[f"applied_{color}"] += 1
            if bold:
                counts["applied_bold"] += 1
            if yellow:
                counts["applied_yellow"] += 1
    return assigned, counts


def wrap(text: str, style: tuple[str | None, bool, bool]) -> str:
    color, bold, yellow = style
    result = escape(text)
    if bold:
        result = r"\textbf{" + result + "}"
    if color:
        result = r"\textcolor{" + color + "}{" + result + "}"
    if yellow:
        result = r"\colorbox{yellow!50}{" + result + "}"
    return result


def short_chunks(text: str, limit: int = 11) -> list[str]:
    """Limit each colorbox so source line wrapping remains possible."""
    return [text[index:index + limit] for index in range(0, len(text), limit)]


def styled_text(text: str, styles: list[tuple]) -> str:
    if not text:
        return ""
    pieces = []
    start = 0
    while start < len(text):
        style = styles[start]
        end = start + 1
        while end < len(text) and styles[end] == style:
            end += 1
        part = text[start:end]
        if style[2]:
            # TeX cannot break inside a colorbox. Keep source spaces outside
            # the boxes, and split long CJK/number spans into short boxes.
            for fragment in re.findall(r"\s+|\S+", part):
                if fragment.isspace():
                    pieces.append(escape(fragment))
                else:
                    pieces.extend(wrap(chunk, style) for chunk in short_chunks(fragment))
        else:
            pieces.append(wrap(part, style))
        start = end
    return "".join(pieces)


def style_native_group(original: str, raw_page: str, page, page_number: int) -> tuple[str, Counter]:
    expected = text_lines(raw_page, indent=True)
    actual = original.splitlines()
    if actual != expected:
        raise RuntimeError(f"Source page {page_number}: native TeX no longer matches source text")
    lines = source_lines(raw_page)
    styles, counts = align_styles(page, lines)
    output = []
    index = 0
    for line in expected:
        if not line.startswith(r"\noindent "):
            output.append(line)
            continue
        plain = lines[index]
        encoded = escape(plain)
        suffix = encoded + r"\par"
        if not line.endswith(suffix):
            raise RuntimeError(f"Source page {page_number}: cannot locate native line {index}")
        output.append(line[:-len(suffix)] + styled_text(plain, styles[index]) + r"\par")
        index += 1
    if index != len(lines):
        raise RuntimeError(f"Source page {page_number}: missing styled lines")
    return "\n".join(output) + ("\n" if original.endswith("\n") else ""), counts


def style_document(stem: str) -> Counter:
    pdf_path = ROOT / "original_files" / (stem + ".pdf")
    tex_path = ROOT / "extracted_files" / (stem + ".tex")
    tex = tex_path.read_text(encoding="utf-8")
    if MARKER in tex:
        print(f"{stem}: already styled")
        return Counter()
    raw_pages = get_pages(pdf_path)
    headings = list(PAGE.finditer(tex))
    if len(headings) != len(raw_pages):
        raise RuntimeError(f"{stem}: page count differs")
    totals = Counter()
    replacements = []
    with pdfplumber.open(pdf_path) as pdf:
        for index, heading in enumerate(headings):
            page_number = int(heading.group(1))
            if page_number != index + 1:
                raise RuntimeError(f"{stem}: unexpected page order")
            start = heading.end()
            stop = headings[index + 1].start() if index + 1 < len(headings) else len(tex)
            block = tex[start:stop]
            match = NATIVE.search(block)
            if not match:
                raise RuntimeError(f"{stem}: source page {page_number} lacks native text group")
            styled, counts = style_native_group(match.group(2), raw_pages[index], pdf.pages[index], page_number)
            totals.update(counts)
            if counts["source_chars"] and counts["matched_chars"] / counts["source_chars"] < 0.75:
                print(f"{stem} page {page_number}: low character alignment "
                      f"{counts['matched_chars']}/{counts['source_chars']}")
            replacements.append((start + match.start(2), start + match.end(2), styled))
    for start, stop, replacement in reversed(replacements):
        tex = tex[:start] + replacement + tex[stop:]
    package_line = r"\usepackage{amsmath,amssymb,graphicx,geometry,longtable,array}"
    if package_line not in tex:
        raise RuntimeError(f"{stem}: preamble changed")
    tex = tex.replace(package_line, package_line + "\n" + r"\usepackage{xcolor}" +
                      "\n" + r"\setlength{\fboxsep}{0pt}" + "\n" + MARKER, 1)
    tex_path.write_text(tex, encoding="utf-8")
    print(f"{stem}: {len(raw_pages)} pages; {totals['matched_chars']}/{totals['source_chars']} "
          f"native chars aligned; yellow={totals['applied_yellow']}, red={totals['applied_red']}, "
          f"bold={totals['applied_bold']}")
    return totals


# These are manually checked against the embedded source screenshots.  The
# screenshot's text has already been transcribed by the OCR proofreading pass;
# these edits only put its visible emphasis back on matching words.  Values
# are deliberately scoped to a numbered source image, so that identical
# phrases on another page are never changed accidentally.
IMAGE_RED = {
    1: {
        1: ["robust", "Complex and time-consuming.", "quickly", "consistency",
            "false sense", "Rarely forecasts turning points well."],
        2: ["Intuitive and simple.", "revision.", "identifying turning points.",
            "false signals."],
        3: ["Subjective, arbitrary, and judgmental.", "Flexible.",
            "Time-consuming.", "no consistency"],
        7: ["low.", "decline", "Negative output gap is large.", "Cyclical assets"],
        8: ["Output gap remains negative.", "short rates move up."],
        9: ["Output gap has closed.", "commodities outperform."],
        10: ["high.", "may invert.", "Inflation continues to rise."],
        11: ["Short-term rates and bond yields drop.", "eases"],
        12: ["Accelerate", "Restrictive", "Inverts",
             "Decline but bottoming", "Tops out, then declines", "Rises later in recession"],
        13: ["rising", "particularly attractive", "highest-quality bonds"],
        14: ["within", "able to pass along rising costs.", "downward pressure"],
        15: ["Inflation above expectation", "Deflation"],
    },
    2: {
        50: ["Economic balance sheet:",
             "surplus/economic net worth = net worth + human capital - consumption - bequests"],
        62: ["sold"],
        75: ["Taxes reduced the potential investment gain by approximately 42\\%."],
        88: ["contribution size", "Pension fund", "Employee bears the risk",
             "Employer bears the risk", "participant"],
        89: ["Expected vesting"],
        90: ["Higher funded status", "Lower debt ratios",
             "higher profitability"],
        91: ["Lower correlation", "lower risk tolerance",
             "Younger workforce", "more active lives"],
        93: ["above average", "overfunded", "balance sheet is strong",
             "profitable", "average age of its workforce is low."],
        94: ["Insulate the budget and economy", "socioeconomic projects",
             "Share wealth across generations", "negative carry cost",
             "pension-related contingent liabilities"],
        96: ["Preserve capital", "Avoid cyclical assets", "correlated"],
        97: ["national economic development"],
        98: ["future generations", "maintain purchasing power",
             "funding ongoing government activities"],
        99: [],
        100: ["meet future unfunded pension"],
    },
}


def numbered_image_block(content: str, image_number: int) -> tuple[int, int, str]:
    marker = rf"\paragraph*{{Text from source image {image_number} ("
    start = content.find(marker)
    if start < 0:
        raise RuntimeError(f"Source image {image_number}: heading missing")
    following = [position for token in (r"\paragraph*{Text from source image ",
                                        r"\clearpage", r"\subsection*{Source page")
                 if (position := content.find(token, start + len(marker))) >= 0]
    stop = min(following) if following else len(content)
    return start, stop, content[start:stop]


def replace_checked(block: str, old: str, new: str, image_number: int,
                    count: int = 1) -> str:
    actual = block.count(old)
    if actual != count:
        raise RuntimeError(f"Source image {image_number}: expected {count} copies of {old!r}, found {actual}")
    return block.replace(old, new)


def paint_red(block: str, phrase: str, image_number: int, bold: bool) -> str:
    inner = r"\textbf{" + phrase + "}" if bold else phrase
    return replace_checked(block, phrase, r"\textcolor{red}{" + inner + "}", image_number)


def shade_row(block: str, image_number: int, row_prefix: str,
              colors: tuple[str, ...]) -> str:
    lines = block.splitlines(keepends=True)
    hits = [i for i, line in enumerate(lines) if line.startswith(row_prefix)]
    if len(hits) != 1:
        raise RuntimeError(f"Source image {image_number}: table row {row_prefix!r} not unique")
    i = hits[0]
    cells = lines[i].split(" & ")
    if len(cells) != len(colors):
        raise RuntimeError(f"Source image {image_number}: expected {len(colors)} cells in row")
    lines[i] = " & ".join((rf"\cellcolor{{{color}}}" if color else "") + cell
                          for color, cell in zip(colors, cells))
    return "".join(lines)


def core2_image2(block: str) -> str:
    number = 2
    # The prior transcription shortened three cells; restore the source's
    # wording while touching only this screenshot table.
    for old, new in (
        ("Modest outperformance (20--30 bps); low active risk",
         "Modest outperformance (20 bps to 30 bps) Low active risk"),
        ("Primary factors matched, especially duration",
         "Primary factors matched (in particular, duration)"),
        ("Risk factors deviate", "Risk factors deviation"),
    ):
        block = replace_checked(block, old, new, number)
    for old, new in (
        ("Exactly matched", r"\textcolor{red}{Exactly matched}"),
        ("Primary factors matched (in particular, duration)",
         r"\textcolor{red}{Primary factors matched} (in particular, \textcolor{red}{\textbf{duration}})"),
        ("Risk factors deviation", r"\textcolor{red}{Risk factors deviation}"),
    ):
        block = replace_checked(block, old, new, number)
    # The source has an orange header and approach column, then progressively
    # stronger yellow fill in the three rows of the data columns.
    for prefix, colors in (
        (r"\textbf{Approach} & ", ("orange!75",)*5),
        ("Pure indexing & ", ("orange!75", "yellow!13", "yellow!13", "yellow!13", "yellow!13")),
        ("Enhanced indexing & ", ("orange!75", "yellow!30", "yellow!30", "yellow!30", "yellow!30")),
        ("Active management & ", ("orange!75", "yellow!52", "yellow!52", "yellow!52", "yellow!52")),
    ):
        block = shade_row(block, number, prefix, colors)
    # Orange source labels are white.
    for label in ("Pure indexing", "Enhanced indexing", "Active management"):
        block = replace_checked(block, rf"\cellcolor{{orange!75}}{label}",
                                rf"\cellcolor{{orange!75}}\textcolor{{white}}{{{label}}}", number)
    for label in ("Approach", "Objective", "Weights", "Risk factors", "Turnover"):
        block = replace_checked(block, rf"\cellcolor{{orange!75}}\textbf{{{label}}}",
                                rf"\cellcolor{{orange!75}}\textcolor{{white}}{{\textbf{{{label}}}}}", number)
    return block


def shade_other_tables(core: int, image_number: int, block: str) -> str:
    if core == 2 and image_number == 12:
        # These are source slide cell fills, not yellow text highlights.
        rows = (
            ("Portfolio notional principal & ", "yellow!50"),
            ("Average coupon per ", "yellow!28"),
            ("Coupon frequency & ", "yellow!12"),
            ("Investment horizon & ", "yellow!50"),
            ("Current average bond price & ", "yellow!28"),
            ("Expected average bond price in one year", "yellow!12"),
            ("Average bond convexity & ", "yellow!12"),
            ("Average modified duration & ", "yellow!28"),
            ("Expected benchmark yield change & ", "yellow!50"),
            ("Expected spread change & ", "yellow!12"),
            ("Expected currency loss from pound depreciation", "yellow!28"),
        )
        for prefix, color in rows:
            block = shade_row(block, image_number, prefix, (color, color))
    if core == 2 and image_number == 16:
        for prefix, color in ((r"\textbf{Liability type} & ", "orange!75"),
                              ("Type I & ", "yellow!50"),
                              ("Type II & ", "yellow!28"),
                              ("Type III & ", "yellow!50"),
                              ("Type IV & ", "yellow!28")):
            block = shade_row(block, image_number, prefix, (color,)*5)
        for label in ("Liability type", "Amount", "Timing", "Examples", "Interest-rate risk measure"):
            block = replace_checked(block, rf"\cellcolor{{orange!75}}\textbf{{{label}}}",
                                    rf"\cellcolor{{orange!75}}\textcolor{{white}}{{\textbf{{{label}}}}}", image_number)
        for phrase in ("Macaulay duration", "modified duration", "money duration", "PVBP"):
            block = paint_red(block, phrase, image_number, False)
        for phrase, expected in (("Effective duration", 3), ("Uncertain", 4)):
            if block.count(phrase) != expected:
                raise RuntimeError(f"Source image 16: unexpected {phrase!r} count")
            block = block.replace(phrase, r"\textcolor{red}{" + phrase + "}")
    if core == 2 and image_number in (119, 121, 124):
        rows = {
            119: (("Bid & BM & ", "yellow!50"), ("Bid & BY & ", "yellow!28"),
                  ("Bid & BS & ", "yellow!12"), ("Ask & BS & ", "yellow!50"),
                  ("Ask & BM & ", "yellow!28"), ("Ask & BY & ", "yellow!12")),
            121: (("1 & 10.21 & ", "yellow!50"), ("2 & 10.23 & ", "yellow!28")),
            124: ((r"1 & \$20.34 & ", "yellow!50"), (r"2 & \$20.35 & ", "yellow!28"),
                  (r"3 & \$20.34 & ", "yellow!50"), (r"4 & \$20.39 & ", "yellow!28")),
        }
        size = 5 if image_number == 121 else 4
        for prefix, color in rows[image_number]:
            block = shade_row(block, image_number, prefix, (color,)*size)
    return block


def style_source_images(stem: str, core: int) -> Counter:
    path = ROOT / "extracted_files" / (stem + ".tex")
    content = path.read_text(encoding="utf-8")
    if IMAGE_MARKER in content:
        print(f"{stem}: source images already styled")
        return Counter()
    counts = Counter()
    images = sorted(set(IMAGE_RED[core]) | ({2, 12, 16, 119, 121, 124} if core == 2 else {16, 18}))
    for image_number in images:
        start, stop, block = numbered_image_block(content, image_number)
        if core == 2 and image_number == 2:
            block = core2_image2(block)
            counts["corrected_cells"] += 3
        for phrase in IMAGE_RED[core].get(image_number, []):
            block = paint_red(block, phrase, image_number, core == 1)
            counts["red_phrases"] += 1
        if core == 2 and image_number == 94:
            note = re.search(r"图中批注：[^\n]+", block)
            if not note:
                raise RuntimeError("Core 2 image 94: red source annotations missing")
            block = replace_checked(block, note.group(0),
                                    r"\textcolor{red}{" + note.group(0) + "}", image_number)
            counts["red_phrases"] += 1
        if core == 1 and image_number == 12:
            block = replace_checked(block, r"Inflation & \(\downarrow\) & Low &",
                                    r"Inflation & \(\downarrow\) & \textcolor{red}{\textbf{Low}} &", image_number)
            block = replace_checked(block, " & Peaking & ",
                                    r" & \textcolor{red}{\textbf{Peaking}} & ", image_number)
            block = replace_checked(block, "Yield curve & Steepens & Flattens & Flattens",
                                    r"Yield curve & Steepens & \textcolor{red}{\textbf{Flattens}} & Flattens", image_number)
            block = replace_checked(block, "短期利率与长期利率变化方向基本一致；短期利率反应更敏感，长期利率反应较慢，二者共同影响收益率曲线。",
                                    r"\textcolor{red}{短期利率与长期利率变化方向基本一致；短期利率反应更敏感，长期利率反应较慢，二者共同影响收益率曲线。}", image_number)
            counts["red_phrases"] += 4
        if core == 1 and image_number == 9:
            block = replace_checked(block, "Interest rates are rising as",
                                    r"Interest rates are \textcolor{red}{\textbf{rising}} as", image_number)
            counts["red_phrases"] += 1
        if core == 1 and image_number == 13:
            block = replace_checked(block, "Relatively attractive in",
                                    r"Relatively \textcolor{red}{\textbf{attractive}} in", image_number)
            counts["red_phrases"] += 1
        if core == 1 and image_number == 16:
            for word in ("high", "mid-level", "low"):
                old = word + " nominal rates"
                occurrences = block.count(old)
                if occurrences != (2 if word == "mid-level" else 1):
                    raise RuntimeError(f"Source image 16: unexpected {word} count {occurrences}")
                block = block.replace(old, rf"\textcolor{{red}}{{\textbf{{{word}}}}} nominal rates")
                counts["red_phrases"] += occurrences
        if core == 1 and image_number == 18:
            opening = r"\[" + "\n"
            closing = "\n" + r"\]"
            block = replace_checked(block, opening, opening + r"\textcolor{red}{", image_number)
            block = replace_checked(block, closing, "}" + closing, image_number)
            counts["red_phrases"] += 1
        if core == 2 and image_number == 62:
            block = replace_checked(block, r"\textbf{Special provisions may exist}",
                                    r"\textbf{Special provisions \textcolor{red}{may} exist}", image_number)
            if block.count("annually") != 2:
                raise RuntimeError("Source image 62: expected two accrual-taxation rows")
            block = block.replace("annually", r"\textcolor{red}{annually}")
            counts["red_phrases"] += 3
        if core == 2 and image_number in (90, 91):
            old = "greater risk tolerance"
            occurrences = block.count(old)
            if occurrences != (3 if image_number == 90 else 1):
                raise RuntimeError(f"Source image {image_number}: unexpected risk-tolerance count")
            block = block.replace(old, r"\textcolor{red}{greater} risk tolerance")
            counts["red_phrases"] += occurrences
        if core == 2 and image_number == 99:
            block = replace_checked(block, "cost of monetary-stabilization bonds,",
                                    r"cost of \textcolor{red}{monetary-stabilization bonds},", image_number)
            counts["red_phrases"] += 1
        block = shade_other_tables(core, image_number, block)
        content = content[:start] + block + content[stop:]
        counts["styled_images"] += 1
    content = content.replace(MARKER, MARKER + "\n" + IMAGE_MARKER, 1)
    content = content.replace(r"\usepackage{xcolor}", r"\usepackage[table]{xcolor}", 1)
    path.write_text(content, encoding="utf-8")
    print(f"{stem}: {counts['styled_images']} source-image blocks, "
          f"{counts['red_phrases']} red phrases, {counts['corrected_cells']} source-wording corrections")
    return counts


def style_hand_transcribed_screenshots(stem: str, core: int) -> Counter:
    """Style screenshot tables entered as custom TeX rather than OCR blocks."""
    path = ROOT / "extracted_files" / (stem + ".tex")
    content = path.read_text(encoding="utf-8")
    if TEX_IMAGE_MARKER in content:
        print(f"{stem}: hand-transcribed screenshots already styled")
        return Counter()
    counts = Counter()
    if core == 1:
        start, stop, block = numbered_image_block(content, 17)
        for value in ("Steep", "Flatten", "Inverted", "Steepen"):
            old = " & " + value + r"\tabularnewline"
            actual = block.count(old)
            expected = 2 if value == "Flatten" else 1
            if actual != expected:
                raise RuntimeError(f"Core 1 image 17: expected {expected} {value!r} entries, found {actual}")
            block = block.replace(old, " & " + rf"\textcolor{{red}}{{\textbf{{{value}}}}}" + r"\tabularnewline")
            counts["red_phrases"] += actual
        content = content[:start] + block + content[stop:]
        start = content.index(r"\paragraph*{Strategic considerations}")
        stop = content.index(r"\clearpage", start)
        block = content[start:stop]
        replacements = (
            (r"\paragraph*{Strategic considerations}",
             r"\paragraph*{\textcolor{red}{\textbf{Strategic considerations}}}"),
            ("Higher transaction costs &", r"Higher \textcolor{orange}{transaction costs} &"),
            ("More risk-averse investors &", r"More \textcolor{orange}{risk-averse} investors &"),
            ("Less correlated with others &", r"\textcolor{orange}{Less correlated} with others &"),
            ("Beliefs in momentum / mean-reversion &",
             r"Beliefs in \textcolor{orange}{momentum / mean-reversion} &"),
            ("Taxes &", r"\textcolor{orange}{Taxes} &"),
            ("Illiquid investments &", r"\textcolor{orange}{Illiquid investments} &"),
            ("Derivatives &", r"\textcolor{orange}{Derivatives} &"),
            (r"\paragraph*{Case study: rebalancing ranges}",
             r"\paragraph*{\textcolor{orange}{Case study: rebalancing ranges}}"),
            ("four-asset strategic mix", r"\textcolor{orange}{\emph{four-asset strategic mix}}"),
            ("the proportional range approach", r"\textcolor{orange}{\emph{the proportional range approach}}"),
            ("is wider than the domestic equity range using the cost-benefit approach.",
             r"is \textcolor{orange}{\emph{wider than}} the domestic equity range using \textcolor{orange}{\emph{the cost-benefit approach}}."),
            (r"\item Higher transaction costs for",
             r"\item \textcolor{orange}{\emph{Higher transaction costs}} for"),
            ("has a higher correlation with", r"has \textcolor{orange}{\emph{a higher correlation}} with"),
        )
        for old, new in replacements:
            block = replace_checked(block, old, new, 41)
            counts["colored_phrases"] += 1
        content = content[:start] + block + content[stop:]
        counts["styled_images"] += 4  # source images 17 and 41--43
    else:
        start, stop, block = numbered_image_block(content, 75)
        block = replace_checked(block, "Example -- tax drag with accrual taxation.",
                                r"\textcolor{orange}{\textbf{Example -- tax drag with accrual taxation.}}", 75)
        content = content[:start] + block + content[stop:]
        counts["colored_phrases"] += 1
        for number, labels in (
            (119, ("Side", "Dealer", "Price", "Size")),
            (121, ("Trade", "Price", "Size", "Prevailing bid", "Prevailing offer")),
            (124, ("Trade", "Price", "Total trade volume", "BM trade size")),
        ):
            start, stop, block = numbered_image_block(content, number)
            prefix = rf"\textbf{{{labels[0]}}} & "
            block = shade_row(block, number, prefix, ("orange!75",)*len(labels))
            for label in labels:
                block = replace_checked(block, rf"\cellcolor{{orange!75}}\textbf{{{label}}}",
                                        rf"\cellcolor{{orange!75}}\textcolor{{white}}{{\textbf{{{label}}}}}", number)
            content = content[:start] + block + content[stop:]
            counts["colored_cells"] += len(labels)
        counts["styled_images"] += 4
    content = content.replace(IMAGE_MARKER, IMAGE_MARKER + "\n" + TEX_IMAGE_MARKER, 1)
    path.write_text(content, encoding="utf-8")
    print(f"{stem}: {counts['styled_images']} extra screenshot blocks, "
          f"{counts['red_phrases']} red phrases, {counts['colored_phrases']} colored phrases")
    return counts


def finish_screenshot_gaps(stem: str, core: int) -> Counter:
    """Check formula-only screenshots and the remaining text-image blocks.

    Formula-only screenshots were entered as standalone equations, so they
    were outside the numbered OCR-block passes above.  The replacements here
    are all tied to a visually checked source image and assert a unique match.
    """
    path = ROOT / "extracted_files" / (stem + ".tex")
    content = path.read_text(encoding="utf-8")
    if GAP_MARKER in content:
        print(f"{stem}: final screenshot audit already applied")
        return Counter()
    counts = Counter()

    if core == 1:
        # Source images 20--24 are red, bold formula-only images on pp18--19.
        for number, formula in (
            (20, r"E(R_e) \approx \frac{D_1}{P}+g"),
            (21, r"E(R_e) \approx \frac{D}{P}+(\%\Delta E-\%\Delta S)+\%\Delta P/E"),
            (22, r"RP_i^G=\beta_{i,GM}RP_{GM}=\rho_{i,GM}\sigma_i\left(\frac{RP_{GM}}{\sigma_{GM}}\right)"),
            (23, r"RP_i^S=1\times RP_i^S=1\times\sigma_i\left(\frac{RP_i^S}{\sigma_i}\right)"),
            (24, r"RP_i=\varphi RP_i^G+(1-\varphi)RP_i^S"),
        ):
            content = replace_checked(content, formula,
                                      r"\textcolor{red}{\boldsymbol{" + formula + "}}", number)
            counts["red_bold_equations"] += 1
        # Source image 29 (p25): only these words are red; the full lead-in is bold.
        old = r"\noindent Computed from historical return data. For a portfolio with three assets A, B, and C:\par"
        new = (r"\noindent \textbf{Computed from \textcolor{red}{historical return data}"
               r". For a portfolio with three assets A, B, and C:}\par")
        content = replace_checked(content, old, new, 29)
        counts["red_bold_phrases"] += 1
        # Source images 38--40 (p32) are orange formula-only screenshots.
        for number, formula in (
            (38, r"\mathrm{MCTR}_i=\beta_i\sigma_p"),
            (39, r"\mathrm{ACTR}_i=\mathrm{Weight}_i\times\mathrm{MCTR}_i"),
            (40, r"\text{Ratio of excess return to MCTR}=\frac{E(r_i)-r_f}{\mathrm{MCTR}_i}"),
        ):
            content = replace_checked(content, formula,
                                      r"\textcolor{orange}{" + formula + "}", number)
            counts["orange_equations"] += 1
        # Source image 44 (p34): red heading, orange first equation, black second.
        old = (r"\paragraph*{Equation from source page 34}" + "\n" + r"\[" + "\n"
               r"\begin{aligned}U_m&=E(R_m)-0.005\lambda\sigma_m^2\\U_m&=E(R_m)-0.5\lambda\sigma_m^2\end{aligned}")
        new = (r"\paragraph*{\textcolor{red}{\textbf{The objective function:}}}" + "\n" + r"\[" + "\n"
               r"\begin{aligned}\textcolor{orange}{U_m}&\textcolor{orange}{=E(R_m)-0.005\lambda\sigma_m^2}\\U_m&=E(R_m)-0.5\lambda\sigma_m^2\end{aligned}")
        content = replace_checked(content, old, new, 44)
        counts["restored_source_headings"] += 1
        counts["orange_equations"] += 1

    else:
        # Source image 14 (p20) uses red with blue borrowed-capital terms and
        # green investment-return terms.  The small source yellow math fills
        # cannot be put in a breakable equation without changing the math.
        formula = (r"R_p=\frac{(V_E+V_B)R_I-V_BR_B}{V_E}" + "\n"
                   r"=R_I+\frac{V_B}{V_E}(R_I-R_B).")
        styled = (r"\textcolor{red}{R_p=\frac{(V_E+\textcolor{blue}{V_B})\textcolor{green}{R_I}"
                  r"-\textcolor{blue}{V_B}\textcolor{blue}{R_B}}{V_E}" + "\n"
                  r"=\textcolor{green}{R_I}+\frac{\textcolor{blue}{V_B}}{V_E}"
                  r"(\textcolor{green}{R_I}-\textcolor{blue}{R_B}).}")
        content = replace_checked(content, formula, styled, 14)
        counts["colored_equations"] += 1
        # Source image 6 (p17): every line in the return decomposition is red and bold.
        start, stop, block = numbered_image_block(content, 6)
        for line in (
            r"\noindent \(E(R)\approx\) coupon income",
            r"\(\quad+/-\) rolldown return",
            r"\(\quad+/-\) \(E(\Delta\text{price due to investor’s view of benchmark yield})\)",
            r"\(\quad+/-\) \(E(\Delta\text{price due to investor’s view of yield spreads})\)",
            r"\(\quad+/-\) \(E(\Delta\text{price due to investor’s view of currency value changes})\)",
        ):
            prefix, body = (r"\noindent ", line[len(r"\noindent "):]) if line.startswith(r"\noindent ") else ("", line)
            block = replace_checked(block, line,
                                    prefix + r"\textcolor{red}{\textbf{" + body + "}}", 6)
            counts["red_bold_phrases"] += 1
        block = replace_checked(block, "Rolling yield comprises",
                                r"\textcolor{red}{\textbf{Rolling yield}} comprises", 6)
        content = content[:start] + block + content[stop:]

        # Source image 28 (p32): first-column fund-family labels are bold.
        start, stop, block = numbered_image_block(content, 28)
        for label in ("Hedge funds", "Private equity, private credit, real estate, and real asset funds"):
            block = replace_checked(block, label + " & ", r"\textbf{" + label + "} & ", 28)
            counts["bold_labels"] += 1
        content = content[:start] + block + content[stop:]

        # Source image 47 (p49): navy life-stage names and light-blue key phrases.
        start, stop, block = numbered_image_block(content, 47)
        for label in ("Education", "Early Career", "Career Development", "Peak Accumulation",
                      "Pre-retirement", "Early Retirement", "Late Retirement"):
            block = replace_checked(block, r"\noindent " + label,
                                    r"\noindent \textcolor{blue}{\textbf{" + label + "}}", 47)
            counts["blue_bold_labels"] += 1
        for phrase in ("young children", "debt to", "purchase a home", "save for their children’s education",
                       "income and housing expenses growth", "reached maximum earnings", "retirement income",
                       "minimizing taxes", "highest point of wealth accumulation", "outlives",
                       "longevity risk"):
            block = replace_checked(block, phrase, r"\textcolor{blue}{" + phrase + "}", 47)
            counts["blue_phrases"] += 1
        for phrase in ("outlives", "their financial resources in retirement"):
            old = (r"\textcolor{blue}{outlives}" if phrase == "outlives" else phrase)
            block = replace_checked(block, old, r"\underline{" + old + "}", 47)
        content = content[:start] + block + content[stop:]

        # Orange badges in remaining text-only screenshot transcriptions.
        badges = {
            52: "Example", 53: "Example", 54: "Example-Answer to Q1",
            55: "Example-Answer to Q2", 56: "Example-Answer to Q3",
            57: "Example-Answer to Q4", 59: "Example", 60: "Example",
            63: "Example", 65: "Example-Answer to Q1", 66: "Example-Answer to Q2",
            67: "Example-Answer to Q3", 69: "Example - accrual taxes",
            71: "Example - deferral taxes (B=1)", 73: r"Example -- deferral taxes (\(B\ne1\))",
            79: "Example - Inflation", 80: "Example -- answer.",
            92: "Example:", 102: "Example:", 105: "Solution 1:",
            106: "Solution 2:", 107: "Solution 3:",
            110: "Example:", 112: "Example:", 114: "Example:", 122: "Example:",
        }
        for number, badge in badges.items():
            start, stop, block = numbered_image_block(content, number)
            old = ((r"\noindent \textbullet\ " if number in (105, 106, 107) else r"\noindent ") + badge)
            prefix = r"\noindent \textbullet\ " if number in (105, 106, 107) else r"\noindent "
            block = replace_checked(block, old, prefix + r"\textcolor{orange}{\textbf{" + badge + "}}", number)
            content = content[:start] + block + content[stop:]
            counts["orange_badges"] += 1
        # Five source badges omitted entirely by the previous OCR transcription.
        # Their exact locations and source pages are recorded in style_core12.md.
        for number, page, badge, anchor in (
            (58, 55, "Example", "Cheung, age 32, is single"),
            (61, 55, "Example-Answer", r"\textbf{Risk-tolerance assessment}"),
        ):
            start, stop, block = numbered_image_block(content, number)
            if anchor not in block:
                raise RuntimeError(f"Source image {number}: badge anchor missing")
            heading = rf"\paragraph*{{Text from source image {number} (page {page})}}" + "\n"
            block = replace_checked(block, heading,
                                    heading + r"\noindent \textcolor{orange}{\textbf{" + badge + r"}}\par" + "\n", number)
            content = content[:start] + block + content[stop:]
            counts["restored_source_badges"] += 1
        for number, page, answer_line in (
            (110, 91, r"\noindent The financial leverage multiplier"),
            (112, 92, r"\[D_E=(2.3"),
            (114, 93, r"\[\sigma_{\Delta E/E}^{2}=64"),
        ):
            start, stop, block = numbered_image_block(content, number)
            block = replace_checked(block, answer_line,
                                    r"\noindent \textcolor{orange}{\textbf{Answer}}\par" + "\n" + answer_line,
                                    number)
            content = content[:start] + block + content[stop:]
            counts["restored_source_badges"] += 1

        # Bold verbs in the two goal questions and their answer slides.
        for number, phrases in {
            53: ("Identify", "Discuss"), 54: ("Identify",), 55: ("Identify",),
            56: ("Discuss",), 57: ("Discuss",), 60: ("Determine", "Justify"),
        }.items():
            start, stop, block = numbered_image_block(content, number)
            for phrase in phrases:
                block = block.replace(phrase + " ", r"\textbf{" + phrase + "} ")
            content = content[:start] + block + content[stop:]
            counts["bold_question_blocks"] += 1
        # Image 61's answer table is fully bold in the source, not just the header.
        start, stop, block = numbered_image_block(content, 61)
        for label in ("Describes herself as conservative", "Large asset base after inheritance",
                      "Emotional attachment to stock", "Long investment time horizon",
                      "Little knowledge of investments", "More current income than needed",
                      "Does not want to lose any of the money", "No major expenditures anticipated"):
            block = replace_checked(block, label, r"\textbf{" + label + "}", 61)
            counts["bold_table_cells"] += 1
        content = content[:start] + block + content[stop:]
        # Image 92's red rectangles identify these exact facts in the case text.
        start, stop, block = numbered_image_block(content, 92)
        for phrase in ("small company", "highly cyclical", "rising earnings and a strong, low-debt balance sheet",
                       "no retired employees", "EUR8 million surplus", "39 years"):
            block = replace_checked(block, phrase, r"\textcolor{red}{" + phrase + "}", 92)
            counts["red_box_phrases"] += 1
        content = content[:start] + block + content[stop:]

        # Formula-only red screenshots (images 101, 109, 111, 113, 120, 123).
        for number, formula in (
            (101, r"\mathrm{Spending}_{t+1}=w\,[\mathrm{Spending}_t(1+\mathrm{inflation})]+(1-w)(\mathrm{spending\ rate}\times\mathrm{average\ AUM})."),
            (109, r"\%\Delta E=\%\Delta A\,M-\%\Delta L\,(M-1),\qquad M=\frac{A}{E}."),
            (111, r"D_E=D_A M-D_L(M-1)\frac{\Delta i}{\Delta y}."),
            (113, r"\sigma_{\Delta E/E}^{2}=M^2\sigma_{\Delta A/A}^{2}+(M-1)^2\sigma_{\Delta L/L}^{2}-2M(M-1)\rho\,\sigma_{\Delta A/A}\sigma_{\Delta L/L}."),
        ):
            content = replace_checked(content, formula, r"\textcolor{red}{" + formula + "}", number)
            counts["red_equations"] += 1
        for number in (120,):
            start, stop, block = numbered_image_block(content, number)
            opening = r"\[\text{Effective-spread transaction cost estimate}="
            block = replace_checked(block, opening,
                                    r"\[\textcolor{red}{\text{Effective-spread transaction cost estimate}=", number)
            block = replace_checked(block, r"\end{cases}\]", r"\end{cases}}\]", number)
            content = content[:start] + block + content[stop:]
            counts["red_equations"] += 1
        old = r"\paragraph*{VWAP transaction cost estimate}"
        new = r"\paragraph*{\textcolor{red}{VWAP transaction cost estimate}}"
        content = replace_checked(content, old, new, 123)
        old = (r"\text{Cost}=\text{trade size}\times" + "\n" + r"\begin{cases}" + "\n"
               r"\text{trade VWAP}-\text{benchmark VWAP},&\text{buy order},\\" + "\n"
               r"\text{benchmark VWAP}-\text{trade VWAP},&\text{sell order}." + "\n" + r"\end{cases}")
        content = replace_checked(content, old, r"\textcolor{red}{" + old + "}", 123)
        counts["red_equations"] += 1

        # The worked shortfall screenshot uses a bold red result and red cost labels.
        start, stop, block = numbered_image_block(content, 122)
        for label in ("Paper portfolio gain", "Actual portfolio gain"):
            block = replace_checked(block, label, r"\textbf{" + label + "}", 122)
        block = replace_checked(block, "Implementation shortfall:",
                                r"\textcolor{red}{\textbf{Implementation shortfall}}:", 122)
        for label in ("commission", "delay", "market impact", "missed trade opportunity"):
            block = replace_checked(block, label + " ", r"\textcolor{red}{" + label + "} ", 122)
        content = content[:start] + block + content[stop:]
        counts["red_bold_phrases"] += 1

        # Image 116 red outlines label the four risk factors in its first column.
        start, stop, block = numbered_image_block(content, 116)
        for label in ("Surrender penalties", "predictable underwriting losses",
                      "diversification of insurance business", "Catastrophic insurance risk"):
            block = replace_checked(block, label, r"\textcolor{red}{" + label + "}", 116)
            counts["red_box_phrases"] += 1
        content = content[:start] + block + content[stop:]

    content = content.replace(TEX_IMAGE_MARKER, TEX_IMAGE_MARKER + "\n" + GAP_MARKER, 1)
    path.write_text(content, encoding="utf-8")
    print(f"{stem}: final screenshot audit: " + ", ".join(f"{key}={value}" for key, value in counts.items()))
    return counts


def polish_screenshot_details(stem: str, core: int) -> Counter:
    """Restore visible screenshot legend and data-table bold found in render QA."""
    if core != 2:
        return Counter()
    path = ROOT / "extracted_files" / (stem + ".tex")
    content = path.read_text(encoding="utf-8")
    if DETAIL_MARKER in content:
        print(f"{stem}: screenshot detail audit already applied")
        return Counter()
    counts = Counter()
    # Source image 58 (p55) prints every balance-sheet body cell in bold.
    start, stop, block = numbered_image_block(content, 58)
    for label in ("Cash", "Mortgage on residence", "Taxable investments",
                  "Tax-deferred investments", "Personal residence", "Net worth",
                  "Total assets", "Total liabilities and net worth"):
        old = label + " & " if label in ("Cash", "Taxable investments", "Tax-deferred investments",
                                       "Personal residence", "Total assets") else " & " + label + " & "
        new = old.replace(label, r"\textbf{" + label + "}")
        block = replace_checked(block, old, new, 58)
        counts["bold_balance_labels"] += 1
    for value, expected in (("5,000", 1), ("400,000", 1), ("25,000", 1),
                            ("50,000", 1), ("450,000", 1), ("130,000", 1),
                            ("530,000", 2)):
        old = r"\$" + value
        block = replace_checked(block, old, r"\textbf{" + old + "}", 58, expected)
        counts["bold_balance_values"] += expected
    content = content[:start] + block + content[stop:]
    # Source image 101 (p82) uses red legend symbols and boxed rule names.
    start, stop, block = numbered_image_block(content, 101)
    for old, new in (
        (r"Here \(w\) is", r"Here \textcolor{red}{\(w\)} is"),
        ("; AUM means", r"; \textcolor{red}{AUM} means"),
        ("; inflation is measured", r"; \textcolor{red}{inflation} is measured"),
        ("Higher Education Price Index (HEPI, 高等教育价格指数)",
         r"\textcolor{red}{Higher Education Price Index (HEPI, 高等教育价格指数)}"),
        ("constant growth rule", r"\textcolor{red}{constant growth rule}"),
        ("market value rule", r"\textcolor{red}{market value rule}"),
    ):
        block = replace_checked(block, old, new, 101)
        counts["red_legend_terms"] += 1
    content = content[:start] + block + content[stop:]
    # Formula-only screenshots 109/111 have colored legend terms as well.
    for number, old, new in (
        (109, r"\(M\) is the financial leverage multiplier.",
         r"\textcolor{red}{\(M\)} is the \textcolor{red}{financial leverage multiplier}."),
        (111, "relative sensitivity of asset and liability yields.",
         r"relative \textcolor{red}{sensitivity} of \textcolor{red}{asset and liability yields}."),
    ):
        content = replace_checked(content, old, new, number)
        counts["red_legend_terms"] += 1
    content = content.replace(GAP_MARKER, GAP_MARKER + "\n" + DETAIL_MARKER, 1)
    path.write_text(content, encoding="utf-8")
    print(f"{stem}: screenshot detail audit: " + ", ".join(f"{k}={v}" for k, v in counts.items()))
    return counts


def main() -> None:
    for core, stem in enumerate(STEMS, 1):
        style_document(stem)
        style_source_images(stem, core)
        style_hand_transcribed_screenshots(stem, core)
        finish_screenshot_gaps(stem, core)
        polish_screenshot_details(stem, core)


if __name__ == "__main__":
    main()
