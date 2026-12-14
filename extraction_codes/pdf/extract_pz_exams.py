"""OCR PZ scanned exam PDFs and build editable, paired question/answer LaTeX.

The PDFs in ``original_files/PZ_exam`` have one full-page raster image per
page and almost no selectable text. This script extracts the embedded image
without a render/recompression pass, runs macOS Vision via
``pz_vision_jsonl.swift``, and stores page-level OCR records for review.

Run from the repository root with the PDF runtime Python:

    /Users/fengzz/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3 \
      extraction_codes/pdf/extract_pz_exams.py --ocr
    /Users/fengzz/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3 \
      extraction_codes/pdf/extract_pz_exams.py --build

Vision needs the macOS OCR service. In this workspace the OCR command must run
with the tool's escalated sandbox permission. Intermediate page images stay
in a temporary directory and are removed after each PDF. Text-only pages and
tables are transcribed rather than kept as pictures.
"""

from __future__ import annotations

import argparse
from collections import Counter
from difflib import SequenceMatcher
from html import unescape
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile

from PIL import Image
from io import BytesIO
from pypdf import PdfReader


ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "original_files" / "PZ_exam"
OUTPUT = ROOT / "extracted_files" / "PZ_exam"
CACHE = ROOT / "extraction_codes" / "pdf" / "ocr_data" / "pz_exam"
CACHE_BW = ROOT / "extraction_codes" / "pdf" / "ocr_data" / "pz_exam_bw"
CACHE_ZH = ROOT / "extraction_codes" / "pdf" / "ocr_data" / "pz_exam_zh"
REPORT = ROOT / "extraction_codes" / "qa" / "pz_exam_report.json"
ITEMS = ROOT / "extraction_codes" / "qa" / "pz_exam_items.json"
VERIFIED_TABLES = ROOT / "extraction_codes" / "qa" / "pz_verified_tables.json"
ADDITIONAL_TABLE_AUDITS = [ROOT / "extraction_codes" / "qa" / name for name in (
    "pz_remaining_my.json", "pz_remaining_root.json", "pz_remaining_2026_agent.json",
    "pz_remaining_equity_agent2.json", "pz_remaining_extra_2026.json",
    "pz_remaining_performance_agent2.json", "pz_remaining_two_col_2026.json",
    "pz_remaining_two_col_agent2.json", "pz_remaining_two_col_asset_agent2.json",
    "pz_remaining_alternative_root2.json", "pz_remaining_small_root2.json",
    "pz_reflow_table_fixes.json", "pz_website_table_fixes.json")]
PICTURES = ROOT / "extracted_files" / "pictures" / "PZ_exam"
SWIFT = Path(__file__).with_name("pz_vision_jsonl.swift")

# Normalized source-image crop bounds. These are genuine flow/arrow diagrams;
# surrounding financial and teaching tables remain editable LaTeX.
FIGURE_CROPS = {
    ("Asset allocation", 35): [
        ("asset-allocation-p35-monte-carlo-percentiles.jpg", (.54, .13, .84, .291),
         "Monte Carlo percentile line chart")],
    ("Equity-Pathway", 45): [
        ("equity-pathway-p45-active-risk-return.jpg", (.15, .708, .86, .91),
         "Active risk versus active return chart for Fund 1 and the new fund")],
    ("Fixed Income-Core", 4): [
        ("fixed-income-core-p04-bond-roles.jpg", (.14, .095, .86, .30),
         "Bond roles: diversification, cash flows, and inflation protection")],
    ("Fixed Income-Pathway", 18): [
        ("fixed-income-pathway-p18-ldi-flow.jpg", (.14, .624, .86, .745),
         "Liability-driven investing flow diagram")],
    ("Fixed Income-Pathway", 28): [
        ("fixed-income-pathway-p28-total-return-swap.jpg", (.315, .587, .838, .635),
         "Total-return-swap cash-flow arrows")],
    ("Fixed Income-Pathway", 47): [
        ("fixed-income-pathway-p47-credit-flow.jpg", (.155, .185, .845, .241),
         "Bottom-up credit strategy flow diagram")],
    ("Performance-Core", 18): [
        ("performance-core-p18-manager-selection-flow.jpg", (.14, .085, .86, .365),
         "Manager selection decision flow and Type I/II error matrix")],
}

PAGE18_OVERLAY_ROWS = [
    ["Instrument", "Managing the Duration Gap with Derivatives Overlay"],
    ["Futures", "Asset portfolio BPV + (N_f × Futures BPV) = Liability portfolio BPV"],
    ["Interest rate swap", "Asset BPV + [NP × (Swap BPV / 100)] = Liability BPV. "
     "Active management of the hedging ratio: lower rates → raise the hedging ratio."],
    ["Swaption", "Negative duration gap → long receiver swaption."],
    ["Swaption collar", "Buying a receiver swaption and writing a payer swaption."],
]

PAGE13_LEVERAGE_ROWS = [
    ["Method", "Leverage or risk characteristics"],
    ["Futures contracts (explicit)", "Futures leverage = (Notional value − Margin) / Margin."],
    ["Swap agreements (explicit)", "The fixed-rate payer is effectively short a fixed-rate bond "
     "and long a floating-rate bond. Only collateral is required to enter the swap."],
    ["Structured financial instruments (implicit)", "An inverse floater magnifies the inverse "
     "relationship between price and yield. Embedded leverage adds price volatility."],
    ["Repurchase agreements (borrower's standpoint)", "To the lender these are reverse repos. "
     "Cash-driven transactions borrow cash against owned bonds, often with general collateral. "
     "Security-driven transactions seek a particular security. Repos can be bilateral or tri-party."],
    ["Securities lending", "Motivations include short sales and financing or collateralized "
     "borrowing. Collateral is cash or high-credit-quality bonds. Unlike repos, loans are typically "
     "open-ended."],
]

PAGE24_MATCHING_ROWS = [
    ["Advantages", "Challenges"],
    ["Mimics prevailing characteristics of overall investments.",
     "Bond markets are large and broad; full replication is neither feasible nor cost effective."],
    ["Consistent with the efficient markets hypothesis.",
     "Fixed-income securities have a wide range of characteristics."],
    ["Broad exposure to the fixed-income universe and greater diversification.",
     "Issuance and trading patterns are often unique and over the counter."],
    ["Lower fees from low trading frequency and no need for in-depth analysis; avoids downside risk "
     "from active management.",
     "Bond market indexes require frequent rebalancing."],
]


def sources() -> list[Path]:
    files = sorted(SOURCE.glob("*.pdf"))
    if len(files) != 14:
        raise ValueError(f"Expected 14 PZ PDFs, found {len(files)}")
    return files


def read_table_audits() -> dict:
    """Combine independent source comparisons without editing each other's files."""
    result = {"tables": [], "regions": [], "reviewed_pages": [], "false_positives": []}
    for path in (VERIFIED_TABLES, *ADDITIONAL_TABLE_AUDITS):
        if not path.exists():
            continue
        data = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(data, list):
            result["tables"].extend(data)
        else:
            for key in result:
                result[key].extend(data.get(key, []))
    return result


def cache_path(pdf: Path, variant: str = "raw") -> Path:
    return {"raw": CACHE, "bw": CACHE_BW, "zh": CACHE_ZH}[variant] / (pdf.stem + ".jsonl")


def image_for_page(page, destination: Path, bw: bool = False) -> Path:
    candidates = []
    for image in page.images:
        try:
            size = Image.open(BytesIO(image.data)).size
        except Exception:
            continue
        candidates.append((size[0] * size[1], len(image.data), image))
    if not candidates:
        raise ValueError(f"No embedded page image in {destination.name}")
    _, _, image = max(candidates, key=lambda item: item[:2])
    extension = Path(image.name).suffix.lower()
    if extension not in {".jpg", ".jpeg", ".png"}:
        raise ValueError(f"Unexpected PZ page image type {image.name}")
    path = destination.with_suffix(".png" if bw else extension)
    if bw:
        grayscale = Image.open(BytesIO(image.data)).convert("L")
        grayscale.point(lambda value: 0 if value < 210 else 255, mode="1").save(path)
    else:
        path.write_bytes(image.data)
    return path


def ocr_one(pdf: Path, force: bool = False, variant: str = "raw") -> None:
    cache = cache_path(pdf, variant)
    if cache.exists() and not force:
        print(f"Cached {pdf.name}", flush=True)
        return
    reader = PdfReader(pdf)
    with tempfile.TemporaryDirectory(prefix="pz-exam-pages-") as temp:
        page_images = [image_for_page(page, Path(temp) / f"page-{index:04d}",
                                      bw=variant != "raw")
                       for index, page in enumerate(reader.pages, 1)]
        env = os.environ.copy()
        env["SWIFT_MODULECACHE_PATH"] = "/tmp/pz_swift_cache"
        env["CLANG_MODULE_CACHE_PATH"] = "/tmp/pz_clang_cache"
        if variant == "zh":
            env["PZ_OCR_CHINESE_FIRST"] = "1"
        result = subprocess.run(["swift", str(SWIFT), *map(str, page_images)],
                                text=True, capture_output=True, env=env)
        if result.returncode:
            raise RuntimeError(f"Vision OCR failed for {pdf.name}: {result.stderr[-1500:]}")
        rows = [json.loads(line) for line in result.stdout.splitlines() if line.strip()]
        if len(rows) != len(reader.pages):
            raise ValueError(f"{pdf.name}: {len(rows)} OCR records for {len(reader.pages)} pages")
        cleaned = []
        for index, row in enumerate(rows, 1):
            if Path(row["file"]).name != page_images[index - 1].name:
                raise ValueError(f"OCR page order mismatch in {pdf.name} page {index}")
            cleaned.append({"page": index, "lines": row["lines"]})
        cache.parent.mkdir(parents=True, exist_ok=True)
        tmp = cache.with_suffix(".jsonl.tmp")
        tmp.write_text("\n".join(json.dumps(row, ensure_ascii=False)
                                 for row in cleaned) + "\n", encoding="utf-8")
        tmp.replace(cache)
        print(f"OCR {variant} {pdf.name}: {len(cleaned)} pages, "
              f"{sum(len(row['lines']) for row in cleaned)} lines", flush=True)


def read_cache(pdf: Path, variant: str = "raw") -> list[dict]:
    cache = cache_path(pdf, variant)
    if not cache.exists():
        raise FileNotFoundError(f"Missing OCR cache {cache}; run --ocr first")
    rows = [json.loads(line) for line in cache.read_text(encoding="utf-8").splitlines()
            if line.strip()]
    if [row["page"] for row in rows] != list(range(1, len(rows) + 1)):
        raise ValueError(f"Unordered OCR pages in {cache}")
    return rows


def normalized_text(value: str) -> str:
    return "".join(char.casefold() for char in value if char.isalnum())


def merge_lines(raw: list[dict], extra: list[dict], chinese_only: bool = False) -> list[dict]:
    """Use secondary OCR to fill omissions without duplicating recognized lines."""
    result = [dict(line) for line in raw]
    for line in extra:
        value = line["text"].strip()
        if chinese_only and not re.search(r"[\u4e00-\u9fff]", value):
            continue
        same_row = [item for item in result
                    if abs((item["y"] + item["h"] / 2) -
                           (line["y"] + line["h"] / 2)) < .010]
        key = normalized_text(value)
        if not key:
            continue
        if any(abs(item["x"] - line["x"]) < .033 and
               (key == normalized_text(item["text"]) or
                len(key) >= 5 and key in normalized_text(item["text"]))
               for item in same_row):
            continue
        nearby = [item for item in same_row if abs(item["x"] - line["x"]) < .08]
        if nearby:
            best = max(nearby, key=lambda item: SequenceMatcher(
                None, key, normalized_text(item["text"])).ratio())
            old_key = normalized_text(best["text"])
            similarity = SequenceMatcher(None, key, old_key).ratio()
            if old_key in key and len(key) > len(old_key) + 1:
                best.update(line)
                continue
            if similarity >= .7:
                if chinese_only and sum('\u4e00' <= ch <= '\u9fff' for ch in value) > \
                   sum('\u4e00' <= ch <= '\u9fff' for ch in best["text"]):
                    best.update(line)
                elif len(key) > len(old_key) and float(line.get("confidence", 0)) >= .5:
                    best.update(line)
                continue
        result.append(dict(line))
    return result


def merged_cache(pdf: Path) -> list[dict]:
    raw = read_cache(pdf)
    if cache_path(pdf, "bw").exists():
        contrast = read_cache(pdf, "bw")
        if len(contrast) != len(raw):
            raise ValueError(f"BW OCR page count differs for {pdf.name}")
        for page, second in zip(raw, contrast):
            page["lines"] = merge_lines(page["lines"], second["lines"])
    if cache_path(pdf, "zh").exists():
        chinese = read_cache(pdf, "zh")
        if len(chinese) != len(raw):
            raise ValueError(f"Chinese OCR page count differs for {pdf.name}")
        for page, second in zip(raw, chinese):
            page["lines"] = merge_lines(page["lines"], second["lines"], chinese_only=True)
    if "Equity-Pathway" in pdf.stem:
        # Page 45 contains a plotted chart. OCR of its axis labels creates a
        # false table; retain the graph itself as a cropped figure instead.
        raw[44]["lines"] = [line for line in raw[44]["lines"]
                            if not .105 <= line["y"] <= .275]
    return raw


ANSWER = re.compile(r"^(?:Correct\s*Answer|正确答案|参考答案|答案)\s*[:：]\s*(.*)$", re.I)
OPTION = re.compile(r"^([A-D])[.)]\s*(.*)$")
QUESTION_NUMBER = re.compile(r"^(\(?\d+(?:\.\d+)*[.)])\s+(.+)$")
CASE_NUMBER = re.compile(r"^(\d+\.\d+)(?:\s+|\b)(.+)$")
HEADER = re.compile(r"^(?:品职教育(?:\s*CFA)?|扫码查看|PZACADEMY|ZACADEMY)", re.I)


def usable_lines(record: dict) -> list[dict]:
    """Drop repeated scanned-page furniture, retaining the exam's text."""
    result = []
    for line in record["lines"]:
        value = " ".join(line["text"].split())
        if not value or line["y"] > .925 or line["y"] < .065:
            continue
        if HEADER.match(value):
            continue
        if line["y"] < .10 and re.fullmatch(r"\d{1,3}", value):
            continue
        result.append({**line, "text": value})
    return sorted(result, key=lambda line: (-(line["y"] + line["h"] / 2), line["x"]))


def line_rows(record: dict) -> list[list[dict]]:
    """Group text recognized on the same baseline, preserving cell positions."""
    rows: list[list[dict]] = []
    for line in usable_lines(record):
        center = line["y"] + line["h"] / 2
        if rows and abs(center - sum(item["y"] + item["h"] / 2
                                   for item in rows[-1]) / len(rows[-1])) <= .0065:
            rows[-1].append(line)
        else:
            rows.append([line])
    for row in rows:
        row.sort(key=lambda item: item["x"])
        deduped: list[dict] = []
        for item in row:
            key = normalized_text(item["text"])
            duplicate = next((old for old in deduped
                              if abs(old["x"] - item["x"]) < .009
                              and (normalized_text(old["text"]).startswith(key)
                                   or key.startswith(normalized_text(old["text"])))), None)
            if duplicate is None:
                deduped.append(item)
            elif len(key) > len(normalized_text(duplicate["text"])):
                deduped[deduped.index(duplicate)] = item
        row[:] = deduped
    return rows


def table_row(row: list[dict]) -> bool:
    if len(row) < 2:
        return False
    if OPTION.match(row[0]["text"]) or QUESTION_NUMBER.match(row[0]["text"]):
        return False
    if ANSWER.match(row[0]["text"]):
        return False
    return max(item["x"] for item in row) - min(item["x"] for item in row) >= .08


def table_at(rows: list[list[dict]], start: int) -> int:
    """Return the end of an OCR table run, or start when it is prose."""
    if not table_row(rows[start]):
        return start
    end = start
    multi = 0
    while end < len(rows):
        row = rows[end]
        if end > start:
            previous = rows[end - 1]
            gap = (previous[0]["y"] + previous[0]["h"] / 2) - \
                  (row[0]["y"] + row[0]["h"] / 2)
            if gap > .042:
                break
        if table_row(row):
            multi += 1
        elif len(row) == 1 and end > start and row[0]["x"] > rows[start][0]["x"] + .06:
            pass  # continuation inside a non-first column
        else:
            break
        end += 1
    return end if multi >= 2 else start


def table_run_count(rows: list[list[dict]], start: int, end: int) -> int:
    count = 0
    index = start
    while index < end:
        next_index = table_at(rows, index)
        if next_index > index:
            count += 1
            index = next_index
        else:
            index += 1
    return count


def latex_escape(value: str) -> str:
    """Escape text syntax while keeping OCR formulas editable as characters."""
    value = unescape(value)
    mapping = {"\\": r"\textbackslash{}", "{": r"\{", "}": r"\}",
               "$": r"\$", "&": r"\&", "%": r"\%", "#": r"\#",
               "_": r"\_", "^": r"\textasciicircum{}", "~": r"\textasciitilde{}",
               "★": r"\textcolor{red}{\ensuremath{\bigstar}}",
               "σ": r"\ensuremath{\sigma}"}
    return "".join(mapping.get(char, char) for char in value)


def render_table(rows: list[list[dict]]) -> str:
    """Make scanned text-only exhibit cells into an editable LaTeX table."""
    expanded = []
    for row in rows:
        pieces = []
        for item in row:
            glued = re.match(r"^([\d,.]+)\s+([A-D])$", item["text"])
            if glued and item["w"] > .05:
                pieces.append({**item, "text": glued.group(1), "w": item["w"] - .02})
                pieces.append({**item, "text": glued.group(2),
                               "x": item["x"] + item["w"] - .018, "w": .018})
            else:
                pieces.append(item)
        expanded.append(pieces)
    rows = expanded
    positions = sorted(item["x"] for row in rows if table_row(row) for item in row)
    columns: list[float] = []
    for position in positions:
        if columns and abs(position - columns[-1]) < .032:
            columns[-1] = (columns[-1] + position) / 2
        else:
            columns.append(position)
    if len(columns) > 10:
        # The OCR sometimes splits one word into two adjacent boxes. Keep the
        # rows editable as prose if a stable table grid cannot be inferred.
        return "\n".join(render_row(row) for row in rows)
    if len(columns) < 2:
        return "\n".join(render_row(row) for row in rows)
    data: list[list[str]] = []
    for row in rows:
        cells = [""] * len(columns)
        for item in row:
            index = min(range(len(columns)), key=lambda i: abs(columns[i] - item["x"]))
            cells[index] += (" " if cells[index] else "") + item["text"]
        if len(row) == 1 and data and any(cells[1:]):
            for index, value in enumerate(cells):
                if value:
                    data[-1][index] += " " + value
        else:
            data.append(cells)
    return render_table_cells(data)


def render_table_cells(data: list[list[str]], widths: list[float] | None = None) -> str:
    columns = len(data[0])
    if any(len(row) != columns for row in data):
        raise ValueError("Verified table rows have different column counts")
    widths = widths or ({2: [.22, .70], 3: [.42, .25, .25],
                         4: [.25, .22, .22, .22]}.get(columns)
                        or [.92 / columns] * columns)
    spec = "@{}" + "".join(r">{\raggedright\arraybackslash}p{" +
                           f"{width:.3f}\\linewidth" + "}"
                           for width in widths) + "@{}"
    font = r"\tiny" if columns >= 7 else r"\scriptsize" if columns >= 4 else r"\footnotesize"
    result = [r"\par\smallskip\begingroup" + font,
              r"\setlength{\tabcolsep}{2pt}",
              r"\begin{longtable}{" + spec + "}", r"\hline"]
    for cells in data:
        result.append(" & ".join(latex_escape(value) for value in cells) + r" \\ \hline")
    result.extend([r"\end{longtable}", r"\endgroup\smallskip"])
    return "\n".join(result)


def render_row(row: list[dict]) -> str:
    text = "  ".join(item["text"] for item in row)
    answer = ANSWER.match(text)
    if answer:
        return r"\Answer{" + latex_escape(answer.group(1)) + "}"
    option = OPTION.match(text)
    if option:
        return (r"\noindent\hspace*{1em}\textbf{" + option.group(1) + ".} "
                + latex_escape(option.group(2)) + r"\par")
    numbered = QUESTION_NUMBER.match(text)
    if numbered and not re.match(r"^\d+[.)]\s+(?:The|Even|ALM|Fixed|Monte)", text):
        return (r"\par\smallskip\noindent\textbf{" + latex_escape(numbered.group(1))
                + "} " + latex_escape(numbered.group(2)) + r"\par")
    if re.match(r"^(?:Exhibit|Table|Figure)\s+\d+\b", text, re.I):
        return r"\par\smallskip\noindent\textbf{" + latex_escape(text) + r"}\par"
    return r"\noindent " + latex_escape(text) + r"\par"


# Vision records the source's physical line wraps.  They are not paragraph or
# sentence boundaries, and rendering every one as a LaTeX \par produces the
# broken sentences visible in the first build.  Reflow only prose: explicit
# options, numbered prompts, answers, tables, formulas, and page labels retain
# their own boundaries.
PROSE_START = re.compile(
    r"^(?:[•◦▪●*]\s*|[A-D][.)]\s+|"
    r"(?:\d+(?:\.\d+)+(?:[.)])?|\d+[.)]|\d+\s+[A-Z]|\(\d+\))\s*|"
    r"(?:Module|Learning Module|Exhibit|Table|Figure|Statement|Observation|Point)\b|"
    r"[ABC]\s+(?:is\s+)?(?:correct|incorrect)\b)")


def prose_boundary(text: str) -> bool:
    """Recognize a fresh question, answer, bullet, label, or source formula."""
    value = text.strip()
    if not value or PROSE_START.match(value):
        return True
    if " | " in value or value.startswith("|") or value.endswith("|"):
        return True
    if formula_boundary(value):
        return True
    return False


def formula_boundary(text: str) -> bool:
    """Keep standalone equations separate from explanatory prose."""
    value = text.strip()
    if r"\frac" in value:
        return True
    if "=" not in value or len(value) >= 125:
        return False
    # Labels such as "5-year CDS weight = ..." are standalone calculation
    # lines, though their first alphabetic character is lowercase.
    if re.match(r"^(?:\d+-[A-Za-z]+\s+)?[A-Z][^,.!?]{0,90}\s*=", value):
        return True
    words = re.findall(r"[A-Za-z]{3,}", value)
    return (len(words) <= 2 or bool(re.match(r"^[^\s]{1,32}\s*=", value)))


def join_prose(previous: str, following: str) -> bool:
    """Join a physical OCR wrap only when it belongs to the same prose unit."""
    old = previous.rstrip()
    new = following.lstrip()
    if not old or not new:
        return False
    # A reference may itself start with a heading word.  The preceding
    # preposition makes clear that it completes the same sentence.
    if (re.match(r"^(?:Exhibit|Table|Figure)\s+\d+\b", new)
            and re.search(r"\b(?:in|on|of|from|to|the|at|see|with|under|per)$", old, re.I)):
        return True
    # The amount after a trailing equals sign remains part of the same
    # displayed calculation, even if OCR put it on the next physical line.
    if old.endswith(("=", "+", "×", "/")) and re.match(r"^(?:\\?\$|\d|\()", new):
        return True
    if prose_boundary(new):
        # An inline calculation is still prose when the new physical line
        # starts with lowercase text ("and Allocation 3 is ... = ...").
        if not (formula_boundary(new) and re.match(r"^[a-z]", new)
                and not PROSE_START.match(new)):
            return False
    # A short title followed by a new capitalized line is a heading, whereas
    # a short article such as "The" followed by lowercase text is a wrap.
    first_letter = re.search(r"[A-Za-z]", new)
    starts_upper = bool(first_letter and first_letter.group().isupper())
    # Source calculations are commonly set on separate physical lines, with
    # no terminal punctuation.  A result such as "... = 3.1%" followed by
    # "The expected utility ..." must not become one paragraph.  Test the
    # last *source* line, not an accumulated paragraph, at the call sites.
    if starts_upper and "=" in old and not old.endswith(("=", "+", "-", "×", "/")):
        return False
    # Vision sometimes reads an equals sign in a printed calculation as a
    # hyphen.  A terminal numeric result still ends that calculation.
    if (starts_upper and re.search(r"(?:=|\+|-|×|/)\s*\d+(?:\.\d+)?(?:\\?%)?$", old)
            and len(re.findall(r"[=+×/]", old)) + len(re.findall(r"(?<=\d)-(?=\d)", old)) >= 2):
        return False
    if starts_upper and "=" in new and not re.search(
        r"\b(?:as|because|for|from|in|of|that|the|to|with)$", old, re.I
    ):
        return False
    if len(old) < 45 and starts_upper and not old.endswith(("-", "–", ",")):
        return False
    if re.search(r"[.!?][\"'’”)]*$", old):
        return not starts_upper
    if old.endswith(":") and starts_upper:
        return False
    if formula_boundary(old):
        return False
    return True


def joined_words(previous: str, following: str) -> str:
    left, right = previous.rstrip(), following.lstrip()
    # Preserve a hyphenated term that was split at the source page margin.
    gap = "" if left.endswith("-") or right.startswith(tuple(",.;:!?")) else " "
    return left + gap + right


def tex_prose_parts(line: str) -> tuple[str, str] | None:
    """Return (LaTeX prefix, text) for a reflowable rendered OCR line."""
    if not line.endswith(r"\par"):
        return None
    for prefix in (r"\noindent\hspace*{1em}\textbf{",
                   r"\par\smallskip\noindent\textbf{"):
        if line.startswith(prefix):
            close = line.find("} ", len(prefix))
            if close < 0:
                return None
            marker = line[len(prefix):close]
            if prefix.startswith(r"\par") and not re.fullmatch(r"\(?\d+\)?[.)]?", marker):
                return None
            return line[:close + 2], line[close + 2:-4]
    if line.startswith(r"\noindent "):
        return r"\noindent ", line[len(r"\noindent "):-4]
    return None


def reflow_tex_prose(tex: str) -> str:
    """Remove physical line endings inside sentences, including across pages."""
    output: list[str] = []
    pending_pages: list[str] = []
    current: tuple[str, str, str] | None = None

    def flush() -> None:
        nonlocal current
        if current is not None:
            output.append(current[0] + current[1] + r"\par")
            current = None
        if pending_pages:
            output.extend(pending_pages)
            pending_pages.clear()

    for line in tex.splitlines():
        if line.startswith("% Source PDF page ") and current is not None:
            pending_pages.append(line)
            continue
        parts = tex_prose_parts(line)
        if parts is None:
            flush()
            output.append(line)
            continue
        prefix, value = parts
        if current is not None and prefix == r"\noindent " and join_prose(current[2], value):
            current = current[0], joined_words(current[1], value), value
        else:
            flush()
            current = prefix, value, value
    flush()
    return "\n".join(output) + ("\n" if tex.endswith("\n") else "")


def reflow_plain_prose(value: str) -> str:
    """Apply the same sentence reflow to one structured website text field."""
    if not value or "\n" not in value:
        return value
    result: list[str] = []
    current: str | None = None
    last_source_line: str | None = None
    for line in value.splitlines():
        if not line.strip() or " | " in line or line.startswith("|") or line.endswith("|"):
            if current is not None:
                result.append(current)
                current = None
                last_source_line = None
            result.append(line)
        elif current is not None and last_source_line is not None and join_prose(last_source_line, line):
            current = joined_words(current, line)
            last_source_line = line
        else:
            if current is not None:
                result.append(current)
            current = line
            last_source_line = line
    if current is not None:
        result.append(current)
    return "\n".join(result)


def restore_currency_equations(pdf: Path, tex: str, items: list[dict]) -> str:
    """Transcribe two equations Vision omitted on Derivatives source page 10."""
    if "Derivatives" not in pdf.stem:
        return tex
    source_line = (
        "The domestic-currency return (Roc) on a portfolio of multiple foreign assets is "
        "Where Rec, is the foreign-currency return on the ith foreign asset, Rex, is the "
        "appreciation of the ith foreign currency against the domestic currency, and wi is "
        "the weight of the asset as a percentage of the aggregate domestic-currency value "
        "of the portfolio. This equation can be rearranged as"
    )
    plain_lines = [
        "The domestic-currency return (R_DC) on a portfolio of multiple foreign assets is",
        "R_DC = Σ_{i=1}^n ω_i(1 + R_FC,i)(1 + R_FX,i) − 1",
        "Where R_FC,i is the foreign-currency return on the ith foreign asset, R_FX,i is the "
        "appreciation of the ith foreign currency against the domestic currency, and ω_i is "
        "the weight of the asset as a percentage of the aggregate domestic-currency value "
        "of the portfolio. This equation can be rearranged as",
        "R_DC = Σ_{i=1}^n ω_i[R_FC,i + R_FX,i + (R_FC,i × R_FX,i)]",
    ]
    replacement = "\n".join(plain_lines)
    matched = [item for item in items if source_line in item["solution_text"]]
    if len(matched) != 1:
        raise ValueError("Expected one Derivatives page-10 equation gap in structured items")
    matched[0]["solution_text"] = matched[0]["solution_text"].replace(source_line, replacement)
    tex_source = r"\noindent " + latex_escape(source_line) + r"\par"
    tex_replacement = "\n".join([
        r"\noindent The domestic-currency return ($R_{DC}$) on a portfolio of multiple foreign assets is\par",
        r"\[R_{DC}=\sum_{i=1}^{n}\omega_i(1+R_{FC,i})(1+R_{FX,i})-1\]",
        r"\noindent Where $R_{FC,i}$ is the foreign-currency return on the $i$th foreign asset, "
        r"$R_{FX,i}$ is the appreciation of the $i$th foreign currency against the domestic "
        r"currency, and $\omega_i$ is the weight of the asset as a percentage of the "
        r"aggregate domestic-currency value of the portfolio. This equation can be rearranged as\par",
        r"\[R_{DC}=\sum_{i=1}^{n}\omega_i\bigl[R_{FC,i}+R_{FX,i}+(R_{FC,i}\times R_{FX,i})\bigr]\]",
    ])
    if tex.count(tex_source) != 1:
        raise ValueError("Expected one Derivatives page-10 equation gap in LaTeX")
    return tex.replace(tex_source, tex_replacement)


def render_page(record: dict, verified: dict[int, list[list[str]]] | None = None,
                figures: list[dict] | None = None,
                source_name: str = "", regions: list[dict] | None = None) -> tuple[str, dict]:
    rows = line_rows(record)
    result = [f"% Source PDF page {record['page']}"]
    table_count = 0
    table_rows = 0
    verified_overrides_applied = 0
    answer_count = 0
    question_count = 0
    index = 0
    pending_figures = sorted(figures or [], key=lambda figure: figure["bounds"][1])
    pending_regions = sorted(regions or [], key=lambda region: -region["top_y"])

    def add_figures_before(y: float) -> None:
        while pending_figures and y < 1 - pending_figures[0]["bounds"][1]:
            figure = pending_figures.pop(0)
            filename = Path(figure["path"]).name
            result.append("% Source diagram: " + figure["description"])
            result.append(r"\par\smallskip\begin{center}\includegraphics[width=.87\linewidth]{"
                          + filename + r"}\end{center}\smallskip")

    while index < len(rows):
        add_figures_before(rows[index][0]["y"])
        region = next((item for item in pending_regions
                       if item["bottom_y"] <= rows[index][0]["y"] <= item["top_y"]), None)
        if region:
            if region["rows"]:
                result.append("% Visually verified full table region")
                result.append(render_table_cells(region["rows"]))
            else:
                result.append("% Source-checked continuation already included in the preceding table")
            verified_overrides_applied += 1
            start = index
            while index < len(rows) and rows[index][0]["y"] >= region["bottom_y"]:
                index += 1
            if region["rows"]:
                table_count += max(1, table_run_count(rows, start, index))
            table_rows += len(region["rows"])
            pending_regions.remove(region)
            continue
        end = table_at(rows, index)
        if end > index:
            table_count += 1
            if (record["page"] == 24 and "Fixed Income-Pathway" in source_name
                    and table_count == 1):
                result.append(r"\noindent\textbf{Total Return Mandates}\par")
                result.append(render_table_cells((verified or {})[1]))
                result.append(r"\noindent\textbf{Enhanced Indexing Strategy}\par")
                result.append(render_table_cells((verified or {})[2]))
                verified_overrides_applied += 2
                result.append(r"\noindent\textbf{Advantages and Challenges of Matching an Index}\par")
                result.append(render_table_cells(PAGE24_MATCHING_ROWS))
                while index < len(rows) and not plain_row(rows[index]).startswith(
                        "6 Index-based Strategies-Benchmark Selection"):
                    index += 1
                table_count = 3
                table_rows += sum(map(len, [(verified or {})[1], (verified or {})[2], PAGE24_MATCHING_ROWS]))
                continue
            if (record["page"] == 13 and "Fixed Income-Core" in source_name
                    and table_count == 1):
                result.append(r"\noindent\textbf{Using leverage:} "
                              r"\(r_p=\frac{\text{Portfolio return}}{\text{Portfolio equity}}"
                              r"=\frac{r_I(V_E+V_B)-V_Br_B}{V_E}"
                              r"=r_I+\frac{V_B}{V_E}(r_I-r_B)\).\par")
                result.append(r"\noindent\textbf{Risks:} Leverage can force liquidation "
                              r"(fire sales); during crises, lenders may withdraw financing.\par")
                result.append(render_table_cells(PAGE13_LEVERAGE_ROWS, [.30, .62]))
                while index < len(rows) and not plain_row(rows[index]).startswith(
                        "6 Fixed-Income Portfolio Taxation"):
                    index += 1
                table_rows += 8
                continue
            if record["page"] == 18 and any("p18-ldi-flow" in f["path"]
                                             for f in figures or []) and table_count == 2:
                result.append(render_table_cells(PAGE18_OVERLAY_ROWS))
                result.append(r"\noindent\textbf{Choice of derivatives overlay:} "
                              r"Swap rate at or below the current rate: receive-fixed swap; "
                              r"swap rate above the current rate: swaption collar; "
                              r"rates reaching a threshold set by option costs and strikes: "
                              r"receiver swaption.\par")
                table_rows += end - index
                index = len(rows)
                continue
            corrected = (verified or {}).get(table_count)
            result.append(render_table_cells(corrected) if corrected else
                          render_table(rows[index:end]))
            verified_overrides_applied += bool(corrected)
            table_rows += end - index
            index = end
            continue
        row = rows[index]
        text = "  ".join(item["text"] for item in row)
        if ANSWER.match(text):
            answer_count += 1
        if QUESTION_NUMBER.match(text) and row[0]["x"] < .21:
            question_count += 1
        if (row[0]["y"] > .79 and len(text) < 85 and
            (re.match(r"^(?:Module|Learning Module|M\d+\s|Core-|.*Pathway$)", text, re.I)
             or text in {"经典考法：", "经典题目："})):
            result.append(r"\section*{" + latex_escape(text) + "}")
        else:
            result.append(render_row(row))
        index += 1
    add_figures_before(-1)
    stats = {"ocr_lines": len(record["lines"]), "retained_lines": sum(map(len, rows)),
             "answer_markers": answer_count, "numbered_prompts": question_count,
             "editable_table_blocks": table_count, "editable_table_rows": table_rows,
             "verified_overrides_applied": verified_overrides_applied,
             "low_confidence_lines": sum(float(line.get("confidence", 1)) < .5
                                         for line in usable_lines(record))}
    return "\n".join(result), stats


def add_verified_ocr_lines(pdf: Path, records: list[dict]) -> None:
    """Restore glyphs checked directly against the scanned source page."""
    def add(page: int, value: str, x: float, y: float, w: float = .015) -> None:
        records[page - 1]["lines"].append({"text": value, "x": x, "y": y,
                                            "w": w, "h": .012, "confidence": 1.0,
                                            "verified_from_source": True})

    if "Equity-Core" in pdf.stem:
        if not any(line["text"].strip() == "1." for line in records[1]["lines"]):
            add(2, "1.", .15, .75, .02)
    if "Trading-Core" in pdf.stem:
        # Bid-side Dealer C on Exhibit 1 row 2 is obscured by the watermark.
        if not any(line["text"].strip() == "C" and .62 < line["y"] < .65
                   and line["x"] < .3 for line in records[1]["lines"]):
            add(2, "C", .224, .631)
    if "机构IPS 选择题" in pdf.stem:
        # Secondary OCR produced duplicate fragments of two otherwise complete
        # sentences. Keep the verified full source line in each case.
        records[1]["lines"] = [line for line in records[1]["lines"]
                               if not (.40 < line["y"] < .42 and line["x"] > .30)]
        records[2]["lines"] = [line for line in records[2]["lines"]
                               if not (.56 < line["y"] < .58 and line["x"] > .45)]
    if "Alternative-Core" in pdf.stem:
        # The p17–18 answer worksheet repeats its prompt in a two-column
        # header across a page break.  Vision interleaved "Justify your
        # response." into the left column and made malformed prose.  The
        # complete prompt appears immediately above the answer worksheet;
        # retain its separate "(Circle one.)" instruction here.
        records[16]["lines"] = [line for line in records[16]["lines"]
                                if not (line["y"] < .13 and line["text"].strip() in {
                                    "Determine the", "asset",
                                    "allocation approach that Justify your response."})]
        records[17]["lines"] = [line for line in records[17]["lines"]
                                if line["text"].strip() != "is most suitable for the"]
        for line in records[17]["lines"]:
            if line["text"].strip() == "Endowment. (Circle one.)":
                line["text"] = "(Circle one.)"
    if "CME-Core" in pdf.stem:
        # A secondary OCR pass duplicated the same words at the right edge
        # of source p13; the scan has the phrase only once.
        records[12]["lines"] = [line for line in records[12]["lines"]
                                if not (line["text"].strip() == "asset-intensive and"
                                        and line["x"] > .65 and .35 < line["y"] < .40)]
        # Page 29's real-estate return equation was checked against the scan.
        # OCR split the parenthesized negative cap-rate change across lines.
        records[28]["lines"] = [line for line in records[28]["lines"]
                                if not (.635 < line["y"] < .645
                                        and line["text"].strip().startswith("3.5%)"))]
        for line in records[28]["lines"]:
            if line["text"].startswith("Using the expression E(Rre)"):
                line["text"] = (
                    "Using the expression E(Rre) = CapRate + NOI growth rate "
                    "− %ΔCapRate = 5.7% + (1% + 1.5%) − (−3.5%) = 11.7%.")
    if "Fixed Income-Pathway" in pdf.stem:
        # The red emphasis stars and adjacent purple conclusion label on the
        # source strategy sheets were read as ASCII fragments by OCR.
        for line in records[39]["lines"]:
            if line["text"].startswith("1. Divergent rate level view:"):
                line["text"] = (
                    "1. Divergent rate level view: expectation of a parallel "
                    "shift in the yield curve ★★★ 结论")
            elif line["text"].startswith("2. Divergent Yield Curve Slope View"):
                line["text"] = "2. Divergent Yield Curve Slope View ★★★ 结论"
        for line in records[40]["lines"]:
            if line["text"].startswith("4. Volatility Strategy"):
                line["text"] = "4. Volatility Strategy ★★★"
        for line in records[47]["lines"]:
            if line["text"].startswith("Parametric methods use expected value"):
                line["text"] = "A. " + line["text"]
        for line in records[56]["lines"]:
            if line["text"].startswith("Higher-rated ABS tranches are attractive"):
                line["text"] = "B. " + line["text"]
        for line in records[46]["lines"]:
            value = line["text"]
            value = value.replace("Examplet", "Example:")
            value = value.replace("Baз/BB-* * *", "Ba3/BB−")
            value = value.replace("Ваа3/Bвв-", "Baa3/BBB−")
            value = value.replace("• By weighted scale: 40% X 70 + 60% X 1,766 = 1087.6",
                                  "• By weighted scale: 40% × 70 + 60% × 1,766 = 1,087.6")
            line["text"] = value
        for line in records[48]["lines"]:
            value = line["text"]
            if value.startswith("x 2142). We can quantify"):
                line["text"] = value.replace("x 2142)", "× 21^(1/2))").replace("(-ModDur x", "(−ModDur ×")
            elif value.startswith("AYield) expression"):
                line["text"] = (value.replace("AYield)", "ΔYield)")
                                .replace("x 1-9.887 x", "× (−9.887 ×")
                                .replace(" x ", " × "))
            elif value.startswith("1.50 bps yield volatility"):
                line["text"] = value.replace(" x 2.33", " × 2.33")
            elif "Calculate Fixed-Rate Bond VaR" in value:
                line["text"] = "Calculate Fixed-Rate Bond VaR: under 99% confidence, expected change in YTM = 2.33 × σ"
            elif "approximate change in bond position" in value:
                line["text"] = "Approximate change in bond position = −duration × (2.33 × σ) × MV"
    if "Derivatives" in pdf.stem:
        formula_page = records[19]
        formula_page["lines"] = [line for line in formula_page["lines"]
                                 if not (.79 < line["y"] < .87)]
        for value, y in [
            ("Return: R_DC = (1+R_FC)(1+R_FX)−1 = R_FC+R_FX+(R_FC)(R_FX)", .864),
            ("Portfolio return: R_DC = Σ(i=1…n) w_i R_DC,i", .849),
            ("Risk: σ²(R_DC) ≈ σ²(R_FC)+σ²(R_FX)+2σ(R_FC)σ(R_FX)ρ(R_FC,R_FX)", .833),
            ("If foreign asset is risk-free: σ(R_DC)=σ(R_FX)(1+R_FC)", .817),
            ("Hedged example: R_FX=(F−S₀)/S₀; σ(R_DC)=σ(R_FC)(1+R_FX)", .801),
        ]:
            add(20, value, .15, y, .7)
    if "Performance-Core" in pdf.stem:
        for line in records[21]["lines"]:
            if line["text"].startswith("A. The level of gross return"):
                line["text"] = "B." + line["text"][2:]
            elif line["text"].startswith("B. The aggregate value of all assets"):
                line["text"] = "C." + line["text"][2:]
        for line in records[27]["lines"]:
            if line["text"].strip() == "Sailboat Asset Management.":
                line["text"] = "B. Sailboat Asset Management."


def figure_specs(pdf: Path, page: int) -> list[tuple[str, tuple[float, float, float, float], str]]:
    return [figure for (name, number), figures in FIGURE_CROPS.items()
            if name in pdf.stem and number == page for figure in figures]


def write_figures(pdf: Path, reader: PdfReader) -> list[dict]:
    """Crop only the verified graphical content from embedded source images."""
    written: list[dict] = []
    for page_number, page in enumerate(reader.pages, 1):
        specs = figure_specs(pdf, page_number)
        if not specs:
            continue
        image = max(page.images, key=lambda item: len(item.data))
        source = Image.open(BytesIO(image.data)).convert("RGB")
        width, height = source.size
        PICTURES.mkdir(parents=True, exist_ok=True)
        for filename, bounds, description in specs:
            box = tuple(round(value * (width if index % 2 == 0 else height))
                        for index, value in enumerate(bounds))
            destination = PICTURES / filename
            source.crop(box).save(destination, quality=92, optimize=True)
            written.append({"page": page_number, "path": f"PZ_exam/{filename}",
                            "description": description, "bounds": list(bounds)})
    return written


def plain_row(row: list[dict]) -> str:
    return " | ".join(item["text"] for item in row)


def structured_items(pdf: Path, records: list[dict], figures: list[dict],
                     verified_tables: dict[tuple[int, int], list[list[str]]],
                     regions: dict[int, list[dict]]) -> tuple[list[dict], list[str]]:
    """Pair inline answers with the preceding question block for the website.

    A source answer follows its question in each PZ book. For a numbered
    question the number is the start boundary. For an unnumbered question,
    the nearest prompt or exhibit before its options is used. Ambiguous
    choices are left ungraded and listed for review.
    """
    rows = []
    for record in records:
        source_rows = line_rows(record)
        index = 0
        table_index = 0
        pending_regions = sorted(regions.get(record["page"], []),
                                 key=lambda region: -region["top_y"])
        while index < len(source_rows):
            region = next((item for item in pending_regions
                           if item["bottom_y"] <= source_rows[index][0]["y"]
                           <= item["top_y"]), None)
            if region:
                start = index
                while index < len(source_rows) and source_rows[index][0]["y"] >= region["bottom_y"]:
                    index += 1
                if region["rows"]:
                    table_index += max(1, table_run_count(source_rows, start, index))
                for offset, cells in enumerate(region["rows"]):
                    fraction = offset / max(1, len(region["rows"]) - 1)
                    rows.append({"page": record["page"],
                                 "y": region["top_y"] +
                                      (region["bottom_y"] - region["top_y"]) * fraction,
                                 "x": source_rows[start][0]["x"],
                                 "text": " | ".join(cells), "cells": cells,
                                 "verified_region": True})
                pending_regions.remove(region)
                continue
            end = table_at(source_rows, index)
            if end > index:
                table_index += 1
                corrected = verified_tables.get((record["page"], table_index))
                if corrected:
                    y_top = source_rows[index][0]["y"]
                    y_bottom = source_rows[end - 1][0]["y"]
                    for offset, cells in enumerate(corrected):
                        fraction = offset / max(1, len(corrected) - 1)
                        rows.append({"page": record["page"],
                                     "y": y_top + (y_bottom - y_top) * fraction,
                                     "x": source_rows[index][0]["x"],
                                     "text": " | ".join(cells), "cells": cells,
                                     "verified_table": table_index})
                else:
                    for row in source_rows[index:end]:
                        rows.append({"page": record["page"], "y": row[0]["y"],
                                     "x": row[0]["x"], "text": plain_row(row),
                                     "cells": [item["text"] for item in row]})
                index = end
            else:
                row = source_rows[index]
                rows.append({"page": record["page"], "y": row[0]["y"],
                             "x": row[0]["x"], "text": plain_row(row),
                             "cells": [item["text"] for item in row]})
                index += 1
    figure_positions = []
    for figure in figures:
        top_y = 1 - figure["bounds"][1]
        position = next((i for i, row in enumerate(rows)
                         if row["page"] == figure["page"] and row["y"] < top_y),
                        next((i for i, row in enumerate(rows)
                              if row["page"] > figure["page"]), len(rows)))
        figure_positions.append((position, figure["path"]))
    answers = [i for i, row in enumerate(rows) if ANSWER.match(row["text"])]
    items = []
    review = []
    slug = hashlib.sha1(pdf.name.encode("utf-8")).hexdigest()[:10]
    bank_id = f"pz-{slug}"
    bank_title = pdf.stem.split("经典题通关课 ", 1)[-1].removesuffix(" 有答案")
    module = ""
    topic = ""
    section_at: list[tuple[str, str]] = []
    for row in rows:
        value = row["text"].strip()
        if row["page"] > 1 and "|" not in value and ".." not in value:
            if (re.match(r"^(?:Module\s*\d+\s*|M\d+\s+)[A-Za-z]", value, re.I)
                    and len(value) < 100):
                module, topic = value, ""
            else:
                candidate = re.match(r"^\d+[.]?\s+(.+)$", value)
                if (candidate and len(value) < 80 and "?" not in value
                        and re.match(r"^[A-Za-z]", candidate.group(1))
                        and not re.match(r"^(?:Prepare|Identify|Determine|Calculate|Describe|Discuss|Explain|Recommend|Evaluate|Which|What|Based)\b",
                                         candidate.group(1), re.I)):
                    words = re.findall(r"[A-Za-z][A-Za-z-]*", candidate.group(1))
                    capitalized = sum(word[0].isupper() for word in words)
                    if len(words) >= 2 and capitalized >= max(2, len(words) * .5):
                        topic = value
                elif (module and row["x"] < .18 and len(value) < 70
                      and re.match(r"^[A-Z][A-Za-z-]+(?:\s+[A-Z][A-Za-z-]+){2,}$", value)
                      and not re.match(r"^(?:Correct Answer|Exhibit|Table|Figure)", value)):
                    topic = value
        title = " — ".join(part for part in (module, topic) if part) or pdf.stem
        section_hash = hashlib.sha1(title.encode("utf-8")).hexdigest()[:8]
        section_at.append((f"{bank_id}-s{section_hash}", title))

    def question_start(previous: int, answer: int) -> tuple[int, str]:
        cases = [i for i in range(previous + 1, answer)
                 if CASE_NUMBER.match(rows[i]["text"])
                 and len(rows[i]["text"]) > 45]
        if cases:
            return max(cases), "case"
        options = [i for i in range(previous + 1, answer)
                   if OPTION.match(rows[i]["text"])]
        before_options = options[0] if options else answer
        subquestions = [i for i in range(previous + 1, before_options)
                        if re.match(r"^(?:\(\d+\)|（\d+）)\s*", rows[i]["text"])]
        if subquestions:
            return max(subquestions), "subquestion"
        numbered = [i for i in range(previous + 1, before_options)
                    if re.match(r"^\d+(?:\.\d+)*[.)]\s*\S", rows[i]["text"])
                    and len(rows[i]["text"]) > 20]
        if numbered:
            return max(numbered), "numbered"
        answer_label = ANSWER.match(rows[answer]["text"]).group(1).strip()
        if not answer_label and options:
            prompts = [i for i in options
                       if re.match(r"^[A-D][.)]\s+(?:Based|Construct|Determine|Identify|Judge|State|Discuss|Calculate|Recommend|Explain|Describe|Provide|Evaluate|Basing)\b",
                                   rows[i]["text"], re.I)]
            if prompts:
                return prompts[-1], "written_part"
        long_numbered = [i for i in range(previous + 1, before_options)
                         if re.match(r"^\d+[.)]\s+", rows[i]["text"])
                         and len(rows[i]["text"]) > 75]
        if long_numbered:
            return max(long_numbered), "numbered_case"
        standalone = [i for i in range(previous + 1, before_options)
                      if re.fullmatch(r"\d+[.)]", rows[i]["text"])]
        if standalone:
            return max(standalone), "numbered"
        leads = [i for i in range(previous + 1, before_options)
                 if re.search(r"(?:\?|:|closest to|most likely|best described as)\s*$",
                              rows[i]["text"], re.I)]
        if leads:
            start = leads[-1]
            # Include the editable exhibit table immediately above an
            # unnumbered prompt, if present in the source.
            exhibit = [i for i in range(max(previous + 1, start - 18), start)
                       if re.match(r"^(?:Exhibit|Fund\s*\|\s*Fund Description)",
                                   rows[i]["text"], re.I)]
            return (exhibit[-1], "exhibit") if exhibit else (start, "prompt")
        return max(previous + 1, answer - 18), "fallback"

    starts = []
    for index, answer in enumerate(answers):
        previous = answers[index - 1] if index else -1
        starts.append(question_start(previous, answer))
    for index, answer in enumerate(answers):
        start, method = starts[index]
        next_start = starts[index + 1][0] if index + 1 < len(starts) else len(rows)
        if next_start <= answer:
            next_start = answers[index + 1] if index + 1 < len(answers) else len(rows)
        answer_label = ANSWER.match(rows[answer]["text"]).group(1).strip()
        key_match = re.match(r"^([A-D])(?:\b|[.)])", answer_label)
        options = []
        for row in rows[start:answer]:
            option = OPTION.match(row["text"])
            if option:
                options.append({"key": option.group(1), "text": option.group(2).strip()})
        # An OCR line can be split into the letter and value boxes; discard
        # duplicate keys only after taking the last nonempty version.
        by_key = {item["key"]: item for item in options if item["text"]}
        options = [by_key[key] for key in "ABCD" if key in by_key] if key_match else []
        correct_key = key_match.group(1) if key_match and key_match.group(1) in by_key \
            and len(options) >= 3 else None
        prompt_start = start
        subquestions = [i for i in range(start + 1, answer)
                        if re.match(r"^(?:\(\d+\)|（\d+）)\s*", rows[i]["text"])]
        if subquestions:
            prompt_start = subquestions[-1]
        elif method in {"case", "numbered_case", "exhibit"}:
            leads = [i for i in range(start + 1, answer)
                     if re.search(r"(?:\?|:|closest to|most likely|best described as)\s*$",
                                  rows[i]["text"], re.I)]
            if leads:
                prompt_start = leads[-1]
        context = "\n".join(row["text"] for row in rows[start:prompt_start])
        prompt = "\n".join(row["text"] for row in rows[prompt_start:answer])
        solution_rows = rows[answer + 1:next_start]
        if ("Fixed Income-Core" in pdf.stem and any(
                row["page"] == 13 and row["y"] > .6 for row in solution_rows)):
            solution_rows = [row for row in solution_rows
                             if row["page"] != 13 or row["y"] <= .6]
            solution = "\n".join(row["text"] for row in solution_rows)
            solution += ("\nUsing leverage: r_p = r_I + (V_B/V_E)(r_I−r_B). "
                         "Risks include forced liquidation and withdrawal of financing.\n")
            solution += "\n".join(" | ".join(cells) for cells in PAGE13_LEVERAGE_ROWS)
        elif ("Fixed Income-Pathway" in pdf.stem and any(
                row["page"] == 24 and .09 < row["y"] < .835 for row in solution_rows)):
            solution_rows = [row for row in solution_rows
                             if row["page"] != 24 or row["y"] >= .835]
            solution = "\n".join(row["text"] for row in solution_rows)
            verified_data = json.loads(VERIFIED_TABLES.read_text(encoding="utf-8"))
            for title, table_index in (("Total Return Mandates", 1),
                                       ("Enhanced Indexing Strategy", 2)):
                cells = next(item["rows"] for item in verified_data["tables"]
                             if item["file_contains"] == "Fixed Income-Pathway"
                             and item["page"] == 24 and item["table_index"] == table_index)
                solution += "\n" + title + "\n" + "\n".join(
                    " | ".join(row) for row in cells)
            solution += "\nAdvantages and Challenges of Matching an Index\n" + "\n".join(
                " | ".join(row) for row in PAGE24_MATCHING_ROWS)
        elif ("Fixed Income-Pathway" in pdf.stem and rows[answer]["page"] == 18):
            # The top half is a genuine arrow diagram, attached separately.
            # Replace the OCR fragments from its lower teaching grid with the
            # line-by-line transcription used in the LaTeX table.
            diagram_rows = [row for row in solution_rows
                            if row["page"] == 18 and row["y"] < .38]
            if diagram_rows:
                solution_rows = [row for row in solution_rows
                                 if row["page"] == 18 and row["y"] >= .38]
                solution = "\n".join(row["text"] for row in solution_rows)
                solution += "\n" + "\n".join(" | ".join(cells) for cells in PAGE18_OVERLAY_ROWS)
                solution += ("\nChoice of derivatives overlay: swap rate at or below current rate "
                             "→ receive-fixed swap; above current rate → swaption collar; "
                             "threshold set by option costs and strikes → receiver swaption.")
            else:
                solution = "\n".join(row["text"] for row in solution_rows)
        else:
            solution = "\n".join(row["text"] for row in solution_rows)
        number_match = QUESTION_NUMBER.match(rows[prompt_start]["text"])
        case_match = CASE_NUMBER.match(rows[start]["text"])
        number = (number_match.group(1) if number_match else case_match.group(1)
                  if case_match else str(index + 1))
        section_id, section_title = section_at[start]
        item_id = f"{bank_id}-q{index + 1:03d}"
        item_figures = [path for position, path in figure_positions
                        if start <= position < next_start]
        item = {
            "id": item_id, "bank_id": bank_id, "bank_title": bank_title,
            "section_id": section_id, "section_title": section_title,
            "group_title": bank_title, "context_text": context,
            "number": number, "prompt_text": prompt,
            "options": options, "correct_key": correct_key,
            "source_answer_label": answer_label,
            "solution_text": solution,
            "source_question_pdf": str(pdf.relative_to(ROOT)),
            "source_answer_pdf": str(pdf.relative_to(ROOT)),
            "source_page": rows[answer]["page"],
            "pairing_method": method,
            "figures": item_figures,
        }
        items.append(item)
        if method == "fallback" or not prompt.strip() or not solution.strip():
            review.append(item_id)
        if key_match and (correct_key is None or len(options) < 3):
            review.append(item_id)
    return items, sorted(set(review))


def build_one(pdf: Path) -> tuple[dict, list[dict]]:
    records = merged_cache(pdf)
    add_verified_ocr_lines(pdf, records)
    reader = PdfReader(pdf)
    if len(records) != len(reader.pages):
        raise ValueError(f"{pdf.name}: OCR page count does not match source")
    figures = write_figures(pdf, reader)
    OUTPUT.mkdir(parents=True, exist_ok=True)
    preamble = [r"\documentclass[UTF8,a4paper,11pt]{ctexart}",
                r"\usepackage{amsmath,amssymb,graphicx,geometry,longtable,array,xcolor}",
                r"\geometry{margin=21mm}",
                r"\setlength{\parindent}{0pt}",
                r"\setlength{\parskip}{1.5pt}",
                r"\emergencystretch=3em",
                r"\graphicspath{{extracted_files/pictures/PZ_exam/}{../pictures/PZ_exam/}}",
                r"\newcommand{\Answer}[1]{\par\smallskip\noindent\textcolor{red}{\textbf{Correct Answer: #1}}\par}",
                r"\begin{document}",
                r"\section*{" + latex_escape(pdf.stem) + "}",
                f"% OCR of {len(records)} scanned source pages; answer text follows its question in source order."]
    bodies = []
    page_stats = []
    verified_data = read_table_audits()
    verified_tables = {(item["page"], item["table_index"]): item["rows"]
                       for item in verified_data.get("tables", [])
                       if item["file_contains"] in pdf.stem}
    verified_regions: dict[int, list[dict]] = {}
    for item in verified_data.get("regions", []):
        if item["file_contains"] in pdf.stem:
            verified_regions.setdefault(item["page"], []).append(item)
    reviewed_pages = sorted({page
                             for item in verified_data.get("reviewed_pages", [])
                             if item["file_contains"] in pdf.stem
                             for page in item["pages"]})
    for record in records:
        page_tables = {index: cells for (page, index), cells in verified_tables.items()
                       if page == record["page"]}
        page_figures = [figure for figure in figures if figure["page"] == record["page"]]
        body, stats = render_page(record, page_tables, page_figures,
                                  pdf.stem, verified_regions.get(record["page"], []))
        bodies.append(body)
        page_stats.append({"page": record["page"], **stats})
    items, review_ids = structured_items(pdf, records, figures,
                                         verified_tables, verified_regions)
    for item in items:
        for field in ("context_text", "prompt_text", "solution_text"):
            item[field] = reflow_plain_prose(item[field])
        for option in item["options"]:
            option["text"] = reflow_plain_prose(option["text"])
    tex = reflow_tex_prose("\n".join([*preamble, *bodies, r"\end{document}", ""]))
    tex = restore_currency_equations(pdf, tex, items)
    output = OUTPUT / (pdf.stem + ".tex")
    if not output.exists() or output.read_text(encoding="utf-8") != tex:
        output.write_text(tex, encoding="utf-8")
    report = {"source": str(pdf.relative_to(ROOT)),
              "output": str(output.relative_to(ROOT)),
              "source_pages": len(records),
              "ocr_coverage_pages": sum(bool(page["lines"]) for page in records),
              "ocr_lines": sum(x["ocr_lines"] for x in page_stats),
              "retained_lines": sum(x["retained_lines"] for x in page_stats),
              "answers_following_questions": sum(x["answer_markers"] for x in page_stats),
              "numbered_prompts_detected": sum(x["numbered_prompts"] for x in page_stats),
              "editable_table_blocks": sum(x["editable_table_blocks"] for x in page_stats),
              "editable_table_rows": sum(x["editable_table_rows"] for x in page_stats),
              "low_confidence_lines": sum(x["low_confidence_lines"] for x in page_stats),
              "visually_verified_tables": sum(
                  x["verified_overrides_applied"] for x in page_stats),
              "manually_reviewed_source_pages": reviewed_pages,
              "table_block_note": "Automatic editable grid detections include some contents/layout blocks; visually_verified_tables counts source-checked replacements actually rendered, excluding superseded overrides.",
              "structured_items": len(items),
              "graded_items": sum(item["correct_key"] is not None for item in items),
              "empty_answer_ids": [item["id"] for item in items
                                   if not item["solution_text"].strip()],
              "incomplete_choice_ids": [item["id"] for item in items
                                        if item["correct_key"] is None
                                        and item["options"]],
              "source_inconsistencies": ([{
                  "id": "pz-2cb3121200-q034", "page": 22,
                  "note": "The printed PDF repeats option A on the continuation page, then labels the third choice B while giving Correct Answer C. The extracted labels are proofread to A/B/C in statement order; the source PDF retains the typo."
              }] if "Performance-Core" in pdf.stem else []),
              "unmatched_question_ids": [item["id"] for item in items
                                         if not item["prompt_text"].strip()
                                         or not item["solution_text"].strip()],
              "figures": figures,
              "needs_pairing_review": review_ids,
              "pages": page_stats}
    print(f"Built {output.name}: {len(records)} pages, "
          f"{report['answers_following_questions']} answer markers, "
          f"{report['editable_table_blocks']} tables", flush=True)
    return report, items


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--ocr", action="store_true", help="Generate page OCR records")
    parser.add_argument("--ocr-bw", action="store_true", help="Generate contrast-enhanced OCR")
    parser.add_argument("--ocr-zh", action="store_true", help="Generate Chinese-first OCR")
    parser.add_argument("--filter", default="", help="Only process PDF filenames containing text")
    parser.add_argument("--build", action="store_true", help="Generate paired LaTeX")
    parser.add_argument("--force-ocr", action="store_true", help="Re-OCR cached PDFs")
    args = parser.parse_args()
    if not (args.ocr or args.ocr_bw or args.ocr_zh or args.build):
        parser.error("Choose --ocr, --ocr-bw, --ocr-zh, or --build")
    selected = [pdf for pdf in sources() if args.filter in pdf.name]
    if not selected:
        raise ValueError(f"No PZ PDFs match {args.filter!r}")
    for pdf in selected:
        if args.ocr:
            ocr_one(pdf, args.force_ocr, "raw")
        if args.ocr_bw:
            ocr_one(pdf, args.force_ocr, "bw")
        if args.ocr_zh:
            ocr_one(pdf, args.force_ocr, "zh")
    if args.build:
        results = {pdf.stem: build_one(pdf) for pdf in selected}
        reports = {name: result[0] for name, result in results.items()}
        items = [item for result in results.values() for item in result[1]]
        REPORT.parent.mkdir(parents=True, exist_ok=True)
        REPORT.write_text(json.dumps(reports, ensure_ascii=False, indent=2) + "\n",
                          encoding="utf-8")
        if len(selected) == len(sources()):
            ITEMS.write_text(json.dumps(items, ensure_ascii=False, indent=2) + "\n",
                             encoding="utf-8")
        print(f"Wrote {REPORT.relative_to(ROOT)}", flush=True)
        if len(selected) == len(sources()):
            print(f"Wrote {ITEMS.relative_to(ROOT)}: {len(items)} items", flush=True)


if __name__ == "__main__":
    main()
