"""Transfer visible source-PDF emphasis to the Core 3/4 note transcriptions.

The pass is deliberately scoped: it decorates existing, verified text in place.
It never re-extracts or rewrites the transcription. Run it once after generating
the notes; a second invocation is a no-op. The JSON report records alignment
coverage and any source lines that could not be decorated reliably.
"""

from __future__ import annotations

from collections import Counter
from difflib import SequenceMatcher
import json
import logging
from pathlib import Path
import re
import runpy
import subprocess
import unicodedata

import pdfplumber
from pypdf import PdfReader
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
SOURCE = ROOT / "original_files"
TARGET = ROOT / "extracted_files"
QA = ROOT / "extraction_codes" / "qa"
POPPLER = Path("/Users/fengzz/.cache/codex-runtimes/codex-primary-runtime/dependencies/native/poppler/poppler/bin")
logging.getLogger("pdfminer").setLevel(logging.ERROR)

NAMES = {
    3: "Core 3 Performance Measurement 笔记",
    4: "Core 4 Derivatives and Risk Management 笔记",
}
COLOR_MAP = {
    (0.8627, 0.1765, 0.1176): "red",
    (1.0, 0.6863, 0.2196): "orange",
    (0.2392, 0.6588, 0.9608): "blue",
    (0.4588, 0.7882, 0.251): "green",
}
# Some PDF glyphs use radical components and nonstandard apostrophes. These
# normalizations are for matching only; the original transcription is unchanged.
EQUIVALENTS = str.maketrans({
    "⻛": "风", "⻓": "长", "⻉": "贝", "⻆": "角", "⻅": "见",
    "⺠": "民", "⻢": "马", "⻔": "门", "⼀": "一", "⽣": "生",
    "ʼ": "’", "‘": "'", "’": "'", "–": "-", "−": "-",
})
RADICALS = str.maketrans({
    "⻛": "风", "⻓": "长", "⻉": "贝", "⻆": "角",
    "⻅": "见", "⺠": "民", "⻢": "马", "⻔": "门",
})


def normalize_char(char: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFKC", char.translate(EQUIVALENTS)) if not c.isspace())


def flatten_with_refs(lines: list[str]) -> tuple[str, list[tuple[int, int]]]:
    chars: list[str] = []
    refs: list[tuple[int, int]] = []
    for li, line in enumerate(lines):
        for ci, ch in enumerate(line):
            for normalized in normalize_char(ch):
                chars.append(normalized)
                refs.append((li, ci))
    return "".join(chars), refs


def source_content(core: int, raw: str) -> str:
    s = raw.strip()
    if core == 3:
        return re.sub(r" {3,}", "  ", s)
    return unicodedata.normalize("NFKC", s.replace("\x00", "ft").replace("\ufeff", "")).translate(RADICALS)


def escape(core: int, s: str) -> str:
    if core == 3:
        s = "".join(ch for ch in s if ch == "\t" or (ord(ch) >= 32 and unicodedata.category(ch) not in ("Cf", "Cs") and ch not in ("\ufe0f", "\u20e3")))
        s = s.replace("\t", "    ")
        d = {
            "\\": r"\textbackslash{}", "{": r"\{", "}": r"\}", "$": r"\$", "&": r"\&",
            "#": r"\#", "%": r"\%", "_": r"\_", "^": r"\textasciicircum{}",
            "~": r"\textasciitilde{}", "∆": r"$\Delta$", "△": r"$\Delta$", "π": r"$\pi$",
            "λ": r"$\lambda$", "σ": r"$\sigma$", "φ": r"$\varphi$",
            "γ": r"$\gamma$", "α": r"$\alpha$", "⍺": r"$\alpha$",
            "β": r"$\beta$", "ε": r"$\epsilon$", "≈": r"$\approx$",
            "≠": r"$\ne$", "⬆": r"$\uparrow$", "⬇": r"$\downarrow$",
            "⬅": r"$\leftarrow$", "➡": r"$\rightarrow$",
            "❌": r"$\times$", "✔": r"$\checkmark$",
        }
    else:
        d = {
            "\\": r"\textbackslash{}", "{": r"\{", "}": r"\}", "$": r"\$",
            "&": r"\&", "#": r"\#", "%": r"\%", "_": r"\_",
            "^": r"\textasciicircum{}", "~": r"\textasciitilde{}",
        }
    return "".join(d.get(ch, ch) for ch in s)


def is_yellow(rect: dict) -> bool:
    fill = rect.get("non_stroking_color")
    return (isinstance(fill, tuple) and len(fill) == 3
            and abs(fill[0]-1) < .01 and abs(fill[1]-1) < .01
            and abs(fill[2]-.4902) < .02 and rect["width"] > 3
            and rect["height"] > 3)


def glyph_style(char: dict, highlights: list[dict]) -> tuple[bool, str, bool]:
    fill = char.get("non_stroking_color")
    if isinstance(fill, list):
        fill = tuple(fill)
    color = COLOR_MAP.get(fill, "")
    font = char.get("fontname", "")
    bold = fill == (0.0, 0.0, 0.0) or "Semibold" in font or "Medium" in font
    midx = (char["x0"]+char["x1"])/2
    midy = (char["top"]+char["bottom"])/2
    yellow = any(r["x0"]-.5 <= midx <= r["x1"]+.5 and r["top"]-.5 <= midy <= r["bottom"]+.5 for r in highlights)
    return bold, color, yellow


def pdf_chars(core: int, page: dict) -> list[dict]:
    if core == 4:
        return page.chars
    # Core 3 was extracted by Poppler in visual line order. This line iterator
    # approximates that order better than the raw PDF text object sequence.
    return [c for line in page.extract_text_lines(y_tolerance=8, return_chars=True)
            for c in line["chars"]]


def align_styles(core: int, contents: list[str], page: dict) -> tuple[list[list[tuple[bool, str, bool] | None]], dict]:
    glyphs = pdf_chars(core, page)
    source, src_refs = flatten_with_refs(contents)
    glyph_text, glyph_refs = flatten_with_refs([str(c["text"]) for c in glyphs])
    mapped = [dict() for _ in contents]
    match = SequenceMatcher(None, source, glyph_text, autojunk=False)
    for block in match.get_matching_blocks():
        for offset in range(block.size):
            li, ci = src_refs[block.a+offset]
            gi, _ = glyph_refs[block.b+offset]
            mapped[li][ci] = gi

    # Rescue reordered marginal annotations by searching each still-unmapped
    # source line as an exact, unique normalized span within the PDF glyphs.
    rescued = 0
    for li, content in enumerate(contents):
        local, local_refs = flatten_with_refs([content])
        if not local or len(mapped[li]) >= len(set(ci for _, ci in local_refs)):
            continue
        start = glyph_text.find(local)
        if start < 0 or glyph_text.find(local, start+1) >= 0:
            continue
        for i, (_, ci) in enumerate(local_refs):
            if ci not in mapped[li]:
                mapped[li][ci] = glyph_refs[start+i][0]
                rescued += 1

    highlights = [r for r in page.rects if is_yellow(r)]
    glyph_styles = [glyph_style(c, highlights) for c in glyphs]
    out: list[list[tuple[bool, str, bool] | None]] = []
    expected = matched = styled = 0
    for li, content in enumerate(contents):
        row: list[tuple[bool, str, bool] | None] = []
        for ci, ch in enumerate(content):
            if not normalize_char(ch):
                row.append(None)
                continue
            expected += 1
            gi = mapped[li].get(ci)
            if gi is None:
                row.append(None)
            else:
                matched += 1
                style = glyph_styles[gi]
                styled += int(any(style))
                row.append(style)
        out.append(row)
    return out, {"expected_chars": expected, "matched_chars": matched,
                 "styled_chars": styled, "rescued_chars": rescued,
                 "yellow_rectangles": len(highlights)}


def decorate(core: int, content: str, styles: list[tuple[bool, str, bool] | None]) -> tuple[str, Counter]:
    counts: Counter = Counter()
    out: list[str] = []
    i = 0
    while i < len(content):
        style = styles[i] if i < len(styles) else None
        if style is None or not any(style) or content[i].isspace():
            out.append(escape(core, content[i]))
            i += 1
            continue
        # A yellow box is unbreakable; cap the run and leave inter-word space
        # outside boxes. Adjacent boxes get an explicit legal break point.
        j = i+1
        cap = 12 if style[2] else 1000
        while j < len(content) and j-i < cap and styles[j] == style and not content[j].isspace():
            j += 1
        value = escape(core, content[i:j])
        bold, color, yellow = style
        if color:
            value = rf"\textcolor{{{color}}}{{{value}}}"
            counts[color] += j-i
        if bold:
            value = rf"\textbf{{{value}}}"
            counts["bold"] += j-i
        if yellow:
            value = rf"\colorbox{{yellow!50}}{{{value}}}"
            counts["yellow"] += j-i
        out.append(value)
        if yellow and j < len(content) and styles[j] == style and not content[j].isspace():
            out.append(r"\allowbreak")
        i = j
    return "".join(out), counts


def source_lines(core: int, pdf: Path) -> list[list[str]]:
    if core == 3:
        raw = subprocess.run([str(POPPLER/"pdftotext"), "-layout", str(pdf), "-"],
                             check=True, capture_output=True).stdout.decode("utf-8", "replace")
        pages = raw.split("\f")[:-1]
    else:
        pages = [p.extract_text(extraction_mode="layout") for p in PdfReader(pdf).pages]
    return [[line for line in p.splitlines() if line.strip()] for p in pages]


def replace_native_lines(core: int, tex: str, all_lines: list[list[str]], doc: pdfplumber.PDF) -> tuple[str, dict]:
    report: dict = {"pages": [], "style_chars": Counter(), "unmatched_tex_lines": []}
    for page_number, (raw_lines, pdf_page) in enumerate(zip(all_lines, doc.pages), 1):
        contents = [source_content(core, raw) for raw in raw_lines]
        rows, stat = align_styles(core, contents, pdf_page)
        if core == 3:
            begin = rf"\subsection*{{Source page {page_number}}}"
            section_end = r"\endgroup"
        else:
            begin = rf"\section*{{Original page {page_number}}}"
            section_end = r"\clearpage" if page_number < len(all_lines) else r"\end{document}"
        start = tex.find(begin)
        if start < 0:
            raise RuntimeError(f"Missing page marker: {begin}")
        end = tex.find(section_end, start+len(begin))
        if end < 0:
            raise RuntimeError(f"Missing section end: {page_number}")
        section = tex[start:end]
        cursor = 0
        replacements = 0
        for li, (raw, content, styles) in enumerate(zip(raw_lines, contents, rows), 1):
            plain = escape(core, content)
            if core == 3:
                pattern = re.escape(r"\noindent ") + r"(?:\\hspace\*\{[^}]+\})?" + re.escape(plain) + re.escape(r"\par")
            else:
                pattern = (r"(?:\\noindent\\hspace\*\{[\d.]+mm\}|\\subsection\*\{)"
                           + re.escape(plain) + r"(?:\\par|\})")
            match = re.search(pattern, section[cursor:])
            if not match:
                report["unmatched_tex_lines"].append({"core": core, "page": page_number,
                                                       "line": li, "text": content[:100]})
                continue
            a = cursor+match.start()
            b = cursor+match.end()
            whole = section[a:b]
            if not any(s and any(s) for s in styles):
                cursor = b
                continue
            decorated, counts = decorate(core, content, styles)
            replacement = whole.replace(plain, decorated, 1)
            section = section[:a]+replacement+section[b:]
            cursor = a+len(replacement)
            replacements += 1
            report["style_chars"].update(counts)
        stat["page"] = page_number
        stat["styled_lines"] = replacements
        report["pages"].append(stat)
        tex = tex[:start]+section+tex[end:]
    report["style_chars"] = dict(report["style_chars"])
    return tex, report


def image_records(core: int) -> dict[str, dict]:
    name = "c3_style_chars.jsonl" if core == 3 else "c4_style_chars.jsonl"
    path = ROOT/"extraction_codes"/"pdf"/"ocr_data"/name
    return {Path(rec["file"]).name: rec for rec in (json.loads(line) for line in path.read_text().splitlines())}


def image_pixels(core: int, pdf: Path, names: list[str]) -> dict[str, Image.Image]:
    root = Path("/private/tmp/cfa_core3_imgs" if core == 3 else "/tmp/c4_images")
    if not all((root/name).exists() for name in names):
        root.mkdir(parents=True, exist_ok=True)
        if core == 3:
            subprocess.run([str(POPPLER/"pdfimages"), "-png", str(pdf), str(root/"img")], check=True)
        else:
            for pi, page in enumerate(PdfReader(pdf).pages, 1):
                for ii, item in enumerate(page.images, 1):
                    item.image.convert("RGB").save(root/f"c4_p{pi:03d}_i{ii}.png")
    return {name: Image.open(root/name).convert("RGB") for name in names}


def pixel_style(box: tuple[int, int, int, int], im: Image.Image) -> tuple[bool, str, bool]:
    x, y, w, h = box
    if w < 2 or h < 2:
        return False, "", False
    crop = im.crop((x, im.height-y-h, x+w, im.height-y))
    red = orange = blue = green = yellow = ink = 0
    for r, g, b in crop.get_flattened_data():
        # Yellow here is an actual filled background, not pale antialiasing.
        if r > 210 and g > 180 and b < 155 and r-g < 65:
            yellow += 1
            continue
        if min(r, g, b) < 210:
            ink += 1
        if r > 95 and g < .38*r and b < .43*r:
            red += 1
        elif r > 120 and .38*r <= g < .78*r and b < .40*r:
            orange += 1
        elif g > 70 and g > 1.30*r and g > 1.20*b:
            green += 1
        elif b > 80 and b > 1.25*r and b > 1.15*g:
            blue += 1
    dominant = max(((red, "red"), (orange, "orange"),
                    (green, "green"), (blue, "blue")), key=lambda item: item[0])
    color = dominant[1] if dominant[0] >= 8 and dominant[0] >= .28*max(ink, 1) else ""
    highlighted = yellow >= 15 and yellow >= .18*(w*h)
    # Stroke weight within raster images varies with resolution, so bold is
    # intentionally left unset unless it is represented by source PDF glyphs.
    return False, color, highlighted


def image_styles(contents: list[str], record: dict, im: Image.Image) -> tuple[list[list[tuple[bool, str, bool] | None]], dict]:
    glyphs = [c for line in record["lines"] for c in line["characters"]]
    source, src_refs = flatten_with_refs(contents)
    observed, obs_refs = flatten_with_refs([str(g["text"]) for g in glyphs])
    mapped: list[dict[int, int]] = [dict() for _ in contents]
    for block in SequenceMatcher(None, source, observed, autojunk=False).get_matching_blocks():
        for offset in range(block.size):
            li, ci = src_refs[block.a+offset]
            gi, _ = obs_refs[block.b+offset]
            mapped[li][ci] = gi
    box_cache: dict[tuple[int, int, int, int], tuple[bool, str, bool]] = {}
    glyph_styles = []
    for glyph in glyphs:
        box = tuple(round(glyph[k]*d) for k, d in
                    (("x", im.width), ("y", im.height), ("w", im.width), ("h", im.height)))
        if box not in box_cache:
            box_cache[box] = pixel_style(box, im)
        glyph_styles.append(box_cache[box])
    rows = []
    expected = matched = styled = 0
    for li, content in enumerate(contents):
        row = []
        for ci, ch in enumerate(content):
            if not normalize_char(ch):
                row.append(None)
                continue
            expected += 1
            gi = mapped[li].get(ci)
            if gi is None:
                row.append(None)
            else:
                matched += 1
                style = glyph_styles[gi]
                styled += int(any(style))
                row.append(style)
        rows.append(row)
    return rows, {"expected_chars": expected, "matched_chars": matched, "styled_chars": styled}


def visible_tex_text(body: str) -> tuple[str, list[int]]:
    """Readable characters in a proofread screenshot block, with TeX offsets."""
    chars: list[str] = []
    offsets: list[int] = []
    offset = 0
    math = False
    for line in body.splitlines(keepends=True):
        stripped = line.lstrip()
        if stripped.startswith((r"\begin{align", r"\begin{equation", r"\[")):
            math = True
        if math or stripped.startswith((r"\begin", r"\end", r"\hline", r"\setlength", r"\paragraph", r"\medskip")):
            if stripped.startswith((r"\end{align", r"\end{equation", r"\]")):
                math = False
            offset += len(line)
            continue
        inline_math = False
        i = 0
        while i < len(line):
            ch = line[i]
            if ch == "\\":
                if i+1 < len(line) and not line[i+1].isalpha():
                    i += 2
                else:
                    i += 1
                    while i < len(line) and line[i].isalpha():
                        i += 1
                    if i < len(line) and line[i] == "*":
                        i += 1
                continue
            if ch == "$":
                inline_math = not inline_math
                i += 1
                continue
            if not inline_math and ch not in "{}&" and not ch.isspace():
                chars.append(ch)
                offsets.append(offset+i)
            i += 1
        offset += len(line)
    return "".join(chars), offsets


def structured_image_styles(body: str, record: dict, im: Image.Image) -> tuple[str, dict]:
    visible, offsets = visible_tex_text(body)
    if not visible:
        return body, {"visible_chars": 0, "matched_chars": 0, "styled_chars": 0, "styled_runs": 0}
    rows, stat = image_styles([visible], record, im)
    styles = rows[0]
    runs = []
    i = 0
    while i < len(visible):
        style = styles[i]
        if style is None or not any(style):
            i += 1
            continue
        j = i+1
        while (j < len(visible) and styles[j] == style and offsets[j] == offsets[j-1]+1
               and j-i < (12 if style[2] else 100)):
            j += 1
        left_partial = (i > 0 and offsets[i] == offsets[i-1]+1
                        and visible[i-1].isascii() and visible[i-1].isalnum()
                        and visible[i].isascii() and visible[i].isalnum())
        right_partial = (j < len(visible) and offsets[j] == offsets[j-1]+1
                         and visible[j-1].isascii() and visible[j-1].isalnum()
                         and visible[j].isascii() and visible[j].isalnum())
        if j-i >= (2 if style[2] else 4) and not left_partial and not right_partial:
            runs.append((offsets[i], offsets[j-1]+1, style))
        i = j
    for a, b, style in reversed(runs):
        value = body[a:b]
        _, color, yellow = style
        if color:
            value = rf"\textcolor{{{color}}}{{{value}}}"
        if yellow:
            value = rf"\colorbox{{yellow!50}}{{{value}}}"
        body = body[:a]+value+body[b:]
    return body, {"visible_chars": len(visible), "matched_chars": stat["matched_chars"],
                  "styled_chars": sum(b-a for a,b,_ in runs), "styled_runs": len(runs)}


def core3_images(tex: str, records: dict[str, dict], pixels: dict[str, Image.Image]) -> tuple[str, dict]:
    ocr_root = ROOT/"extraction_codes"/"pdf"/"ocr_data"
    ocr6 = json.loads((ocr_root/"cfa_core3_ocr.json").read_text())
    ocr11 = json.loads((ocr_root/"cfa_core3_ocr11.json").read_text())
    report = {"blocks": [], "style_chars": Counter()}
    pattern = re.compile(r"\\paragraph\*\{Text from source image (\d+) \(page (\d+)\)\}\n"
                         r"\\begingroup\\footnotesize\\raggedright\n(.*?)\\endgroup", re.S)
    image_name = lambda i: f"img-{i:03d}.png"
    def apply(match: re.Match) -> str:
        index = int(match.group(1))-1
        name = image_name(index)
        six = ocr6[name]["text"].strip()
        eleven = ocr11[name]["text"].strip()
        val = eleven if len(eleven) > len(six)*1.2 else six
        contents = [source_content(3, raw) for raw in val.splitlines() if raw.strip()]
        styles, stat = image_styles(contents, records[name], pixels[name])
        body = match.group(3)
        cursor = 0
        counts = Counter()
        missed = 0
        for content, row in zip(contents, styles):
            plain = escape(3, content)
            line_pattern = re.escape(r"\noindent ") + re.escape(plain) + re.escape(r"\par")
            found = re.search(line_pattern, body[cursor:])
            if not found:
                missed += 1
                continue
            a, b = cursor+found.start(), cursor+found.end()
            if any(s and any(s) for s in row):
                decorated, used = decorate(3, content, row)
                replacement = body[a:b].replace(plain, decorated, 1)
                body = body[:a]+replacement+body[b:]
                cursor = a+len(replacement)
                counts.update(used)
            else:
                cursor = b
        stat.update({"image": name, "page": int(match.group(2)), "unmatched_lines": missed})
        report["blocks"].append(stat)
        report["style_chars"].update(counts)
        return match.group(0).replace(match.group(3), body, 1)
    tex = pattern.sub(apply, tex)
    report["style_chars"] = dict(report["style_chars"])
    return tex, report


def core4_images(tex: str, records: dict[str, dict], pixels: dict[str, Image.Image]) -> tuple[str, dict]:
    by_page: dict[int, list[str]] = {}
    for name in records:
        match = re.fullmatch(r"c4_p(\d{3})_i(\d+)\.png", name)
        if match:
            by_page.setdefault(int(match.group(1)), []).append(name)
    for names in by_page.values():
        names.sort(key=lambda name: int(re.search(r"_i(\d+)", name).group(1)))
    # These image regions were replaced during earlier line-by-line table
    # proofreading. The page 19 chart remains included, without a marker.
    replaced = {18: {1}, 19: {1, 2}, 23: {1}, 28: {1},
                30: {2}, 36: {2}, 37: {1}}
    overrides = runpy.run_path(str(ROOT/"extraction_codes"/"pdf"/"c4_formula_overrides.py"))["OVERRIDES"]
    report = {"blocks": [], "style_chars": Counter(), "unmapped_images": []}
    image_marker = re.compile(r"\\medskip\\noindent\\textit\{(Embedded material|Figure) from the original page:\}\\par\n")
    for page, names in by_page.items():
        names = [name for name in names if int(re.search(r"_i(\d+)", name).group(1)) not in replaced.get(page, set())]
        start = tex.find(rf"\section*{{Original page {page}}}")
        end = tex.find(rf"\section*{{Original page {page+1}}}", start)
        if end < 0:
            end = len(tex)
        section = tex[start:end]
        markers = list(image_marker.finditer(section))
        if len(markers) != len(names):
            report["unmapped_images"].extend(names)
            continue
        for mi in range(len(markers)-1, -1, -1):
            name = names[mi]
            marker = markers[mi]
            if marker.group(1) == "Figure":
                continue
            block_end = markers[mi+1].start() if mi+1 < len(markers) else len(section)
            before = section[:marker.end()]
            body = section[marker.end():block_end]
            after = section[block_end:]
            ocr_lines = [line["text"].strip() for line in records[name]["lines"] if line["text"].strip()]
            contents = [source_content(4, line) for line in ocr_lines]
            rows, stat = image_styles(contents, records[name], pixels[name])
            cursor = 0
            counts = Counter()
            found_lines = 0
            for content, row in zip(contents, rows):
                plain = escape(4, content)
                pattern = re.escape(r"{\small\noindent ") + re.escape(plain) + re.escape(r"\par}")
                found = re.search(pattern, body[cursor:])
                if not found:
                    continue
                found_lines += 1
                a, b = cursor+found.start(), cursor+found.end()
                if any(s and any(s) for s in row):
                    decorated, used = decorate(4, content, row)
                    replacement = body[a:b].replace(plain, decorated, 1)
                    body = body[:a]+replacement+body[b:]
                    cursor = a+len(replacement)
                    counts.update(used)
                else:
                    cursor = b
            if found_lines == 0 and name not in overrides:
                # Prior proofreading rewrote some OCR into prose or tabular
                # LaTeX. Match only literal visible runs shared with the slide.
                native = re.search(r"(?=\\noindent\\hspace\*|\\subsection\*|\\clearpage)", body)
                end_custom = native.start() if native else len(body)
                custom, structured = structured_image_styles(body[:end_custom], records[name], pixels[name])
                body = custom+body[end_custom:]
                stat["structured"] = structured
            stat.update({"image": name, "page": page, "found_lines": found_lines, "total_lines": len(contents)})
            report["blocks"].append(stat)
            report["style_chars"].update(counts)
            section = before+body+after
        tex = tex[:start]+section+tex[end:]
    report["style_chars"] = dict(report["style_chars"])
    return tex, report


def style_core4_replaced_tables(tex: str) -> tuple[str, dict]:
    """Restore emphases in seven image tables replaced by proofread TeX."""
    changes: dict[int, list[tuple[str, str]]] = {
        18: [
            (r"Strike price & Premium", r"\colorbox{orange}{\textcolor{white}{\textbf{Strike price}}} & \colorbox{orange}{\textcolor{white}{\textbf{Premium}}}"),
            (r"\$40 & \$10.50", r"\colorbox{yellow!50}{\textbf{\$40}} & \colorbox{yellow!50}{\textbf{\$10.50}}"),
            (r"\$50 & \$1.91", r"\colorbox{yellow!50}{\textbf{\$50}} & \colorbox{yellow!50}{\textbf{\$1.91}}"),
        ],
        19: [
            ("Stock price one month later & Profit for BM",
             r"\colorbox{orange}{\textcolor{white}{\textbf{Stock price}}} \colorbox{orange}{\textcolor{white}{\textbf{one month later}}} & \colorbox{orange}{\textcolor{white}{\textbf{Profit for BM}}}"),
            (r"\$50 or higher & \$10.00 - \$1.50 + \$1.91 = \$10.41",
             r"\colorbox{yellow!50}{\$50 or higher} & \textbf{\$10.00} \textcolor{red}{- \$1.50 + \$1.91} = \textbf{\$10.41}"),
            (r"\$40 or lower & \$0 - \$1.50 + \$1.91 = \$0.41",
             r"\colorbox{yellow!50}{\$40 or lower} & \textbf{\$0} \textcolor{red}{- \$1.50 + \$1.91} = \textbf{\$0.41}"),
        ],
        23: [
            ("Expected move in implied volatility & Bearish underlying & Trading range / neutral view & Bullish underlying",
             r"\textcolor{orange}{\textbf{Expected move in implied volatility}} & \textcolor{orange}{\textbf{Bearish underlying}} & \textcolor{orange}{\textbf{Trading range / neutral view}} & \textcolor{orange}{\textbf{Bullish underlying}}"),
            ("Decrease & Write calls & Write straddle & Write puts",
             r"\textcolor{orange}{\textbf{Decrease}} & \colorbox{yellow!50}{Write calls} & \colorbox{yellow!50}{Write straddle} & \colorbox{yellow!50}{Write puts}"),
            ("Remain unchanged & Write calls and buy puts & Calendar spread & Buy calls and write puts",
             r"\textcolor{orange}{\textbf{Remain unchanged}} & \colorbox{yellow!50}{Write calls} \colorbox{yellow!50}{and buy puts} & \colorbox{yellow!50}{Calendar} \colorbox{yellow!50}{spread} & \colorbox{yellow!50}{Buy calls} \colorbox{yellow!50}{and write puts}"),
            ("Increase & Buy puts & Buy straddle & Buy calls",
             r"\textcolor{orange}{\textbf{Increase}} & \colorbox{yellow!50}{Buy puts} & \colorbox{yellow!50}{Buy straddle} & \colorbox{yellow!50}{Buy calls}"),
        ],
        28: [
            (" & Bond A & Bond B", r" & \colorbox{orange}{\textcolor{white}{\textbf{Bond A}}} & \colorbox{orange}{\textcolor{white}{\textbf{Bond B}}}"),
            ("Conversion factor & 1.03 & 0.88",
             r"\colorbox{yellow!50}{\textbf{Conversion factor}} & \colorbox{yellow!50}{1.03} & \colorbox{yellow!50}{0.88}"),
            (r"Purchasing value & \$120,750 & \$126,500",
             r"\colorbox{yellow!50}{\textbf{Purchasing value}} & \colorbox{yellow!50}{\$120,750} & \colorbox{yellow!50}{\$126,500}"),
        ],
        30: [
            (r"CTD bond clean price & \$128.50", r"\colorbox{yellow!50}{CTD bond clean price} & \colorbox{yellow!50}{\$128.50}"),
            (r"CTD bond accrued interest & \$0.50", r"\colorbox{yellow!50}{CTD bond accrued interest} & \colorbox{yellow!50}{\$0.50}"),
            ("Conversion factor & 1.03", r"\colorbox{yellow!50}{Conversion factor} & \colorbox{yellow!50}{1.03}"),
            (r"Contract size & \$100,000", r"\colorbox{yellow!50}{Contract size} & \colorbox{yellow!50}{\$100,000}"),
            ("Modified duration & 7.38", r"\colorbox{yellow!50}{Modified duration} & \colorbox{yellow!50}{7.38}"),
        ],
        36: [
            (r"Stock & Current (\$150m) & New (\$180m) & Transaction",
             r"\textbf{Stock} & \textbf{Current (\$150m)} & \textbf{New (\$180m)} & \textbf{Transaction}"),
            (r"Bonds & Current (\$50m) & New (\$20m) & Transaction",
             r"\textbf{Bonds} & \textbf{Current (\$50m)} & \textbf{New (\$20m)} & \textbf{Transaction}"),
            ("Large cap &", r"\textbf{Large cap} &"),
            ("Mid cap &", r"\textbf{Mid cap} &"),
            ("Small cap &", r"\textbf{Small cap} &"),
            ("Government &", r"\textbf{Government} &"),
            ("Corporate &", r"\textbf{Corporate} &"),
        ],
        37: [
            ("Stock & Transaction", r"\textbf{Stock} & \textbf{Transaction}"),
            ("Bonds & Transaction", r"\textbf{Bonds} & \textbf{Transaction}"),
            ("Large cap &", r"\textbf{Large cap} &"),
            ("Mid cap &", r"\textbf{Mid cap} &"),
            ("Small cap &", r"\textbf{Small cap} &"),
            ("Government &", r"\textbf{Government} &"),
            ("Corporate &", r"\textbf{Corporate} &"),
            (r"\noindent Example.", r"\noindent \colorbox{orange}{\textcolor{white}{\textbf{Example}}}."),
            ("Equity swap 1:", r"\textbf{Equity swap 1:}"),
            ("Equity swap 1:", r"\textbf{Equity swap 1:}"),
            ("Fixed-income swap 1:", r"\textbf{Fixed-income swap 1:}"),
            ("Fixed-income swap 2:", r"\textbf{Fixed-income swap 2:}"),
        ],
    }
    report: dict = {"pages": {}, "missing": []}
    for page, items in changes.items():
        start = tex.find(rf"\section*{{Original page {page}}}")
        end = tex.find(rf"\section*{{Original page {page+1}}}", start)
        section = tex[start:end]
        applied = 0
        for before, after in items:
            if before not in section:
                report["missing"].append({"page": page, "literal": before})
                continue
            section = section.replace(before, after, 1)
            applied += 1
        tex = tex[:start]+section+tex[end:]
        report["pages"][page] = applied
    return tex, report


def style_core4_formula_images(tex: str) -> tuple[str, dict]:
    """Style proofread formula overrides only where the screenshot is explicit."""
    overrides = runpy.run_path(str(ROOT/"extraction_codes"/"pdf"/"c4_formula_overrides.py"))["OVERRIDES"]
    full_red = {
        "c4_p029_i2.png", "c4_p030_i1.png", "c4_p033_i1.png",
        "c4_p033_i2.png", "c4_p045_i1.png", "c4_p045_i2.png",
        "c4_p046_i1.png", "c4_p046_i2.png", "c4_p058_i1.png",
        "c4_p059_i1.png",
    }
    custom: dict[str, list[tuple[str, str]]] = {
        "c4_p001_i1.png": [
            (r"\textbf{Put-call parity:}", r"\textcolor{orange}{\textbf{Put-call parity:}}"),
            (r"a fiduciary call", r"a \textcolor{orange}{\textbf{fiduciary call}}"),
            (r"a protective put", r"a \textcolor{orange}{\textbf{protective put}}"),
            ("European style", r"\textcolor{red}{European style}"),
            ("same strike and expiration", r"\textcolor{red}{same strike and expiration}"),
            (r"\textbf{Put-call-forward parity:}", r"\textcolor{orange}{\textbf{Put-call-forward parity:}}"),
        ],
        "c4_p015_i1.png": [
            (r"\text{Short risk reversal}", r"\text{\textcolor{red}{Short} \textcolor{orange}{risk reversal}}"),
            (r"\text{long put at }", r"\text{\textcolor{red}{long} put at }"),
            (r"\text{short call at }", r"\text{\textcolor{red}{short} call at }"),
        ],
        "c4_p015_i2.png": [
            (r"\text{Long risk reversal}", r"\text{\textcolor{red}{Long} \textcolor{orange}{risk reversal}}"),
            (r"\text{short put at }", r"\text{\textcolor{red}{short} put at }"),
            (r"\text{long call at }", r"\text{\textcolor{red}{long} call at }"),
        ],
        "c4_p024_i1.png": [
            (r"D_{\text{fixed receiver}}", r"\textcolor{red}{D_{\text{fixed receiver}}}"),
            (r"D_{\text{fixed payer}}", r"\textcolor{red}{D_{\text{fixed payer}}}"),
            (">0", r"\textcolor{red}{>0}"),
            ("<0", r"\textcolor{red}{<0}"),
        ],
        "c4_p025_i1.png": [
            (r"N_s", r"\textcolor{red}{N_s}"),
            (r"\mathrm{MDUR}_T", r"\textcolor{violet}{\mathrm{MDUR}_T}"),
            (r"\mathrm{MDUR}_p", r"\textcolor{blue}{\mathrm{MDUR}_p}"),
            (r"\mathrm{MDUR}_s", r"\textcolor{red}{\mathrm{MDUR}_s}"),
            (r"\mathrm{MV}_p", r"\textcolor{blue}{\mathrm{MV}_p}"),
        ],
        "c4_p031_i1.png": [
            ("预期利率上升", r"\textcolor{blue}{\textbf{预期利率上升}}"),
            ("预期利率下降", r"\textcolor{blue}{\textbf{预期利率下降}}"),
            ("利率互换合约", r"\textcolor{blue}{\textbf{利率互换合约}}"),
            ("债券期货合约", r"\textcolor{blue}{\textbf{债券期货合约}}"),
            ("赚钱：收浮动、付固定；把久期改短", r"赚钱：\textcolor{red}{收浮动、付固定；把久期改短}"),
            ("赚钱：收固定、付浮动；把久期改长", r"赚钱：\textcolor{red}{收固定、付浮动；把久期改长}"),
            (r"利率上升，债券价值下跌，国债期货合约报价下跌，做空；把久期改短，$D_T<D_P$，$HR<0$",
             r"\textcolor{red}{利率上升，债券价值下跌，国债期货合约报价下跌，做空；把久期改短，$D_T<D_P$，$HR<0$}"),
            (r"利率下降，债券价值上升，国债期货合约报价上升，做多；把久期改长，$D_T>D_P$，$HR>0$",
             r"\textcolor{red}{利率下降，债券价值上升，国债期货合约报价上升，做多；把久期改长，$D_T>D_P$，$HR>0$}"),
        ],
        "c4_p044_i1.png": [
            ("long position", r"\textbf{long position}"),
            (r"V_{\mathrm{long},t}", r"\textcolor{red}{V_{\mathrm{long},t}}"),
            (r"\mathrm{strike}^2", r"\textcolor{red}{\mathrm{strike}^2}"),
        ],
        "c4_p057_i1.png": [
            ("Buy / Invest", r"\colorbox{orange}{\textcolor{blue}{\textbf{Buy / Invest}}}"),
            ("Sell / Borrow", r"\colorbox{orange}{\textcolor{green}{\textbf{Sell / Borrow}}}"),
            ("Implementing the carry trade", r"\colorbox{yellow!50}{\textbf{Implementing the}} \colorbox{yellow!50}{\textbf{carry trade}}"),
            ("Trading the forward rate bias", r"\colorbox{yellow!50}{\textbf{Trading the}} \colorbox{yellow!50}{\textbf{forward rate bias}}"),
            ("high-yield currency", r"\colorbox{yellow!50}{\textcolor{blue}{high-yield currency}}"),
            ("low-yield currency", r"\colorbox{yellow!50}{low-yield currency}"),
            ("forward discount currency", r"\colorbox{yellow!50}{\textcolor{blue}{forward discount}} \colorbox{yellow!50}{\textcolor{blue}{currency}}"),
            ("forward premium currency", r"\colorbox{yellow!50}{\textcolor{green}{forward premium}} \colorbox{yellow!50}{\textcolor{green}{currency}}"),
        ],
    }
    report = {"full_red": [], "custom": {}, "missing": []}
    for name in full_red:
        original = overrides[name]
        if original.startswith(r"\[") and original.endswith(r"\]"):
            replacement = r"\[\textcolor{red}{" + original[2:-2] + r"}\]"
        elif original.startswith(r"\begin{align*}"):
            lines = original.splitlines()
            inside = []
            for line in lines[1:-1]:
                parts = re.split(r"(&|\\\\)", line)
                inside.append("".join(part if part in ("&", r"\\") or not part.strip()
                                      else r"\textcolor{red}{"+part+r"}"
                                      for part in parts))
            replacement = "\n".join([lines[0], *inside, lines[-1]])
        else:
            report["missing"].append({"image": name, "reason": "unsupported math"})
            continue
        if original not in tex:
            report["missing"].append({"image": name, "reason": "source block absent"})
        else:
            tex = tex.replace(original, replacement, 1)
            report["full_red"].append(name)
    for name, edits in custom.items():
        original = overrides[name]
        if original not in tex:
            report["missing"].append({"image": name, "reason": "source block absent"})
            continue
        replacement = original
        count = 0
        for before, after in edits:
            if before not in replacement:
                report["missing"].append({"image": name, "literal": before})
                continue
            replacement = replacement.replace(before, after, 1)
            count += 1
        tex = tex.replace(original, replacement, 1)
        report["custom"][name] = count
    return tex, report


def style_core4_structured_details(tex: str) -> tuple[str, dict]:
    """Hand checked bold and color that raster stroke weight cannot infer."""
    changes = {
        29: [
            (r"\mathrm{BPV}_{\rm bond}&=\mathrm{MDUR}_{\rm bond}(\%)\times\mathrm{MV}_{\rm bond}\times0.01",
             r"\textcolor{red}{\mathrm{BPV}_{\rm bond}}&=\textcolor{red}{\mathrm{MDUR}_{\rm bond}(\%)\times\mathrm{MV}_{\rm bond}\times0.01}"),
            (r" =\mathrm{MDUR}_{\rm bond}\times\mathrm{MV}_{\rm bond}\times0.01\%",
             r" \textcolor{red}{=\mathrm{MDUR}_{\rm bond}\times\mathrm{MV}_{\rm bond}\times0.01\%}"),
            (r"\mathrm{MV}_{\rm CTD}", r"\textcolor{red}{\mathrm{MV}_{\rm CTD}}"),
            (r"\text{CTD quoted price}/100", r"\textcolor{red}{\text{CTD quoted price}/100}"),
            (r"\text{contract size}", r"\textcolor{red}{\text{contract size}}"),
        ],
        30: [
            (r"\mathrm{BPVHR}&=\frac{\mathrm{BPV}_T-\mathrm{BPV}_p}{\mathrm{BPV}_F}",
             r"\textcolor{red}{\mathrm{BPVHR}}&=\textcolor{red}{\frac{\mathrm{BPV}_T-\mathrm{BPV}_p}{\mathrm{BPV}_F}}"),
            (r"=\frac{\mathrm{BPV}_T-\mathrm{BPV}_p}{\mathrm{BPV}_{\rm CTD}}\times\mathrm{CF}.",
             r"\textcolor{red}{=\frac{\mathrm{BPV}_T-\mathrm{BPV}_p}{\mathrm{BPV}_{\rm CTD}}\times\mathrm{CF}.}"),
            (r"\mathrm{BPVHR}&=\frac{\mathrm{MDUR}_T-\mathrm{MDUR}_p}{\mathrm{MDUR}_F}\times\frac{\mathrm{MV}_p}{P_F},",
             r"\textcolor{red}{\mathrm{BPVHR}}&=\textcolor{red}{\frac{\mathrm{MDUR}_T-\mathrm{MDUR}_p}{\mathrm{MDUR}_F}\times\frac{\mathrm{MV}_p}{P_F}},"),
        ],
        31: [
            (r"\noindent 投资者参与右图权益互换的逻辑是什么？\par",
             r"\noindent \textcolor{blue}{\textbf{投资者参与右图权益互换的逻辑是什么？}}\par"),
            ("认为未来股票的回报会超过5\\%。", r"\textcolor{red}{认为未来股票的回报会超过5\%。}"),
            ("借钱买股票：融资成本5\\%，获取股票收益。", r"\textcolor{red}{借钱买股票：融资成本5\%，获取股票收益。}"),
            ("低成本地改变资产配置，如持有债券多，想换股票。", r"\textcolor{red}{低成本地改变资产配置，如持有债券多，想换股票。}"),
            ("对手方持有股票，具有投票权与分红权。", r"\textcolor{red}{对手方持有股票，具有投票权与分红权。}"),
        ],
        49: [
            (r"\textbf{Forward hedge example.}", r"\textcolor{orange}{\textbf{Forward hedge example.}}"),
            (r"\textbf{Hedge rebalancing and roll-yield example.}",
             r"\textcolor{orange}{\textbf{Hedge rebalancing and roll-yield example.}}"),
            (" & One month ago & Today", r" & \colorbox{orange}{\textcolor{white}{\textbf{One month ago}}} & \colorbox{orange}{\textcolor{white}{\textbf{Today}}}"),
            ("Value of assets (MXN)", r"\textbf{Value of assets (MXN)}"),
            ("MXN/GBP spot rate (bid--offer)", r"\textbf{MXN/GBP spot rate (bid--offer)}"),
            ("One-month forward points (bid--offer)", r"\textbf{One-month forward points (bid--offer)}"),
            ("Two-month forward points (bid--offer)", r"\textbf{Two-month forward points (bid--offer)}"),
        ],
        60: [
            ("sensitivity of the portfolio's domestic-currency return to percentage changes in the spot rate",
             r"\textcolor{red}{sensitivity of the portfolio's domestic-currency return to percentage changes in the spot rate}"),
            ("The SMI return is highly sensitive to CHF appreciation",
             r"\textcolor{red}{The SMI return is highly sensitive to CHF appreciation}"),
            ("long CHF1,000,000 SMI exposure", r"\textbf{long CHF1,000,000 SMI exposure}"),
            ("short CHF position against GBP of approximately CHF1,350,000",
             r"\textbf{short CHF position against GBP of approximately CHF1,350,000}"),
            ("long CHF/GBP forward position", r"\textcolor{blue}{long CHF/GBP forward position}"),
        ],
    }
    report = {"applied": {}, "missing": []}
    for page, edits in changes.items():
        start = tex.find(rf"\section*{{Original page {page}}}")
        end = tex.find(rf"\section*{{Original page {page+1}}}", start)
        section = tex[start:end]
        total = 0
        for before, after in edits:
            found = section.count(before)
            if not found:
                report["missing"].append({"page": page, "literal": before})
            section = section.replace(before, after)
            total += found
        tex = tex[:start]+section+tex[end:]
        report["applied"][page] = total
    return tex, report


def main() -> None:
    QA.mkdir(exist_ok=True)
    report_path = QA/"style_core34_data.json"
    all_report = json.loads(report_path.read_text()) if report_path.exists() else {}
    for core, stem in NAMES.items():
        path = TARGET / (stem + ".tex")
        pdf = SOURCE / (stem + ".pdf")
        original = path.read_text(encoding="utf-8")
        if f"% source-style-pass: core{core}" in original:
            print(f"Core {core}: already styled; skipped")
            continue
        lines = source_lines(core, pdf)
        with pdfplumber.open(pdf) as doc:
            styled, report = replace_native_lines(core, original, lines, doc)
        records = image_records(core)
        pixels = image_pixels(core, pdf, list(records))
        if core == 3:
            styled, image_report = core3_images(styled, records, pixels)
        else:
            styled, structured_report = style_core4_structured_details(styled)
            styled, image_report = core4_images(styled, records, pixels)
            styled, table_report = style_core4_replaced_tables(styled)
            image_report["replaced_tables"] = table_report
            styled, formula_report = style_core4_formula_images(styled)
            image_report["formula_overrides"] = formula_report
            image_report["structured_details"] = structured_report
        report["images"] = image_report
        preamble = (f"% source-style-pass: core{core}\n"
                    r"\usepackage{xcolor}" + "\n"
                    + (r"\sloppy" + "\n" if core == 3 else ""))
        styled = styled.replace(r"\begin{document}", preamble+r"\begin{document}", 1)
        path.write_text(styled, encoding="utf-8")
        all_report[f"core{core}"] = report
        matched = sum(p["matched_chars"] for p in report["pages"])
        expected = sum(p["expected_chars"] for p in report["pages"])
        print(f"Core {core}: matched {matched}/{expected} glyphs, style characters {report['style_chars']}, unmatched source lines {len(report['unmatched_tex_lines'])}")
    if all_report:
        report_path.write_text(json.dumps(all_report, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
