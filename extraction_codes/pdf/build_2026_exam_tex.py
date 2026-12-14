"""Build paired, editable LaTeX from the 2026 exam page OCR cache.

The four mock answer PDFs reproduce each question before its worked answer, so
they are the canonical interleaved source. The matching question-only PDFs are
used to check question numbering and provenance. The six PP files contain
questions and worked answers together.

Run after `ocr_2026_exam.py`:

    python3 extraction_codes/pdf/build_2026_exam_tex.py
"""

from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
import re
from statistics import median


ROOT = Path(__file__).resolve().parents[2]
OCR = ROOT / "extraction_codes" / "pdf" / "ocr_data" / "2026_mock_exam"
OUT = ROOT / "extracted_files" / "2026_mock_exam"
QA = ROOT / "extraction_codes" / "qa" / "2026_mock_exam_report.json"
ITEMS = ROOT / "extraction_codes" / "qa" / "2026_mock_items.json"
TABLE_OVERRIDES = json.loads((Path(__file__).with_name("2026_table_overrides.json")).read_text(encoding="utf-8"))
for review_name in ("2026_table_review_agent2.json", "2026_table_review_root.json"):
    review_path = ROOT / "extraction_codes" / "qa" / review_name
    if not review_path.exists():
        continue
    for reviewed_page in json.loads(review_path.read_text(encoding="utf-8")):
        bank = reviewed_page["bank_id"]
        key = (bank.replace("2026_mock_", "mock_a_", 1)
               if bank.startswith("2026_mock_") else
               bank.replace("2026_pp_", "pp_", 1))
        for verified in reviewed_page.get("verified_tables", []):
            table = {"key": key, "page": reviewed_page["page"],
                     "top": min(1.0, verified["top"] + .012),
                     "bottom": max(0.0, verified["bottom"] - .012),
                     "cells": verified["cells"]}
            # Some source questions wrap around their text-only tables.
            if bank == "2026_pp_01" and reviewed_page["page"] == 48:
                table["bottom"] = .370
                table["after_text"] = "Which portfolio is most likely"
            elif bank == "2026_pp_06" and reviewed_page["page"] == 70:
                table["after_text"] = "If the"
            elif bank == "2026_pp_06" and reviewed_page["page"] == 86:
                table["after_text"] = "The credit spreads"
            if not any(existing["key"] == key and existing["page"] == table["page"]
                       and abs(existing["top"] - table["top"]) < .025
                       for existing in TABLE_OVERRIDES):
                TABLE_OVERRIDES.append(table)

PAIRS = {
    **{f"2026_mock_{code}": (f"mock_a_{code}", f"mock_q_{code}")
       for code in ("pp11", "pp12", "pp21", "pp22")},
    **{f"2026_pp_{number:02d}": (f"pp_{number:02d}", None)
       for number in range(1, 7)},
}

# The pale question numerals in these scanned answer PDFs were absent or
# misread even with bilingual OCR. Their positions were checked in the renders.
MANUAL_ANSWER_MARKERS = {
    "mock_a_pp21": [(1, .660, 1)],
    "mock_a_pp22": [(4, .600, 3)],
}
MANUAL_NUMBER_CORRECTIONS = {("mock_a_pp22", 13, "1①"): "11"}
MANUAL_TEXT_CORRECTIONS = {
    ("mock_a_pp11", 2, "10years"): "10 years",
    # Answer PDF page 3: the source prints 5y and the multiplication sign.
    ("mock_a_pp11", 3, "BPV Sy CDS = 8.375 / 4.889 × $20,000,000 = $34,260,585"):
        "BPV 5y CDS = 8.375 / 4.889 × $20,000,000 = $34,260,585",
    ("mock_a_pp11", 3, "Credit spread = POD X LGD = POD X （1 - RR）= 292.96 bps 0.56 = 164.06 bps = 1.64%"):
        "Credit spread = POD × LGD = POD × (1 − RR) = 292.96 bps × 0.56 = 164.06 bps = 1.64%",
    ("mock_a_pp11", 7, "Exhibit1"): "Exhibit 1",
    ("mock_a_pp11", 19, "|Exercise"): "Exercise",
    ("pp_06", 84, "ating category with the lowest expected excess return over the coming year："):
        "rating category with the lowest expected excess return over the coming year:",
    # The pale B was absent at a page break, verified against the answer PDF.
    ("mock_a_pp11", 5, "conditional VaR based on Monte Carlo analysis."):
        "B conditional VaR based on Monte Carlo analysis.",
    # The answer letter and word were merged by OCR; source page 84 reads B.Correct.
    ("pp_06", 84, "Bscofect because the EBIT DA/Interest Expense （or coverage） ratiois a volatle measure for fims with high"):
        "B.Correct because the EBITDA/Interest Expense (or coverage) ratio is a volatile measure for firms with high",
    ("pp_06", 64, "using： %APvFull"): "using: %ΔPV Full",
    ("pp_06", 64, "x -（ModDur × AYield）+ ［1/2 × Convexity x （AVield） ］.where ModDur and Convexity reflect"):
        "≈ −(ModDur × ΔYield) + [1/2 × Convexity × (ΔYield)²], where ModDur and Convexity reflect",
    ("pp_06", 64, "（0.006）了= -3.167%. This is the smallest fall among the three portfolios indicating that this portfolio"):
        "(0.006)²] = −3.167%. This is the smallest fall among the three portfolios indicating that this portfolio",
    ("pp_06", 64, "using： %APV Full 2 -（ModDur x AVield） + ［1/2 x Convexity x （AYield）~1, where ModDur and Convexity"):
        "using: %ΔPV Full ≈ −(ModDur × ΔYield) + [1/2 × Convexity × (ΔYield)²], where ModDur and Convexity",
    ("pp_06", 64, "+10.5 × （4.7 + 120.5）/2 × （0.006）-=-3.534%. Thisis not the smaillest fallamong the three portfolios"):
        "+ [0.5 × (4.7 + 120.5)/2 × (0.006)²] = −3.534%. This is not the smallest fall among the three portfolios",
    ("pp_06", 64, "using： %APV Full z -（ModDur x AYield） + ［1/2 x Convexity x （AYield）^1, where ModDur and Convexity"):
        "using: %ΔPV Full ≈ −(ModDur × ΔYield) + [1/2 × Convexity × (ΔYield)²], where ModDur and Convexity",
    ("pp_06", 64, "（0.006）］ + 10.5 x （4.7 + 33.4 + 120.5）/3 × （0.006） =-3.412%. This is not the smallest fall among the three"):
        "(0.006)] + [0.5 × (4.7 + 33.4 + 120.5)/3 × (0.006)²] = −3.412%. This is not the smallest fall among the three",
    ("pp_06", 106, "A portfolio manager executes a buy order at an average price of $50. 70. The arrival price at the time the"):
        "A portfolio manager executes a buy order at an average price of $50.70. The arrival price at the time the",
    ("pp_06", 106, "+1 × （50.70 - 50） / 50.70 × 104-12 ×1 ×（4,950-4,900） / 4,900 × 10* = 15.618 2 15.6 bps"):
        "+1 × (50.70 − 50) / 50.70 × 104 − 1.2 × 1 × (4,950 − 4,900) / 4,900 × 10⁴ = 15.618 ≈ 15.6 bps",
    ("pp_06", 106, "B.Correct because Market-adjustea cost （bps） = Arrival cost （bps） - B x Index cost （bps）， where Arrival cost"):
        "B.Correct because market-adjusted cost (bps) = arrival cost (bps) − β × index cost (bps), where arrival cost",
    ("pp_06", 106, "（bps） is Side x （P - PO） / PO x 104 and Index cost （bps） is Side x （Index VWAP - Index arrival price） / Index"):
        "(bps) is Side × (P − P₀) / P₀ × 10⁴ and Index cost (bps) is Side × (Index VWAP − Index arrival price) / Index",
    ("pp_06", 106, "arrival price x 104. Side is +1 for Buy， -1 for Sell orders. Using the provided inputs, market-adjusted cost iS："):
        "arrival price × 10⁴. Side is +1 for Buy, −1 for Sell orders. Using the provided inputs, market-adjusted cost is:",
    ("pp_06", 106, "+1 × （50.70 - 50） / 50 × 104"):
        "+1 × (50.70 − 50) / 50 × 10⁴ − 1.2 × 1 × (4,950 − 4,900) / 4,900 × 10⁴",
    ("pp_06", 106, "'- 1.2× 1x （4,950 - 4,900） / 4,900 × 104"):
        "",
    ("pp_06", 106, "= 17.551 217.6 bps"): "= 17.551 ≈ 17.6 bps",
    ("pp_06", 106, "+1 × （50.70 - 50）/50 x 104- 1.2×1×（4,950- 4,900）/ 4,950 x 104 = 18.7879 x 18.8 bps"):
        "+1 × (50.70 − 50) / 50 × 104 − 1.2 × 1 × (4,950 − 4,900) / 4,950 × 104 = 18.7879 ≈ 18.8 bps",
    # Both pale option letters were checked in the scanned answer PDFs.
    ("mock_a_pp21", 7, "8 equal to its target."): "B equal to its target.",
    ("pp_06", 36, "A6."): "A 6.",
    ("mock_a_pp22", 18, "Client 2 also holds an investment in a Canadian equity funa. The investment is currently va ued at 7 milion"):
        "Client 2 also holds an investment in a Canadian equity fund. The investment is currently valued at 7 million",
}

# High-confidence Vision confusions observed repeatedly in source English.
# The replacements are word-boundary limited so names, tickers, formulas, and
# longer words are left alone. A small set of representative source pages was
# visually checked before applying the recurring patterns across the cache.
COMMON_OCR_WORDS = {
    "dps": "bps", "oy": "by", "ouy": "buy", "ot": "of",
    "tor": "for", "theretore": "therefore", "yleld": "yield",
    "ylelds": "yields", "expectea": "expected", "basea": "based",
    "smal": "small", "stil": "still", "wil": "will", "ong": "long",
    "portfollo": "portfolio", "porttollo": "portfolio",
    "unheaged": "unhedged", "volatiity": "volatility",
    "likelinood": "likelihood", "cllent": "client", "dlient": "client",
    "anallyst": "analyst", "adjustea": "adjusted", "definea": "defined",
    "ratea": "rated", "strategles": "strategies", "beliets": "beliefs",
    "pald": "paid", "proporton": "proportion", "tlow": "flow",
    "identitying": "identifying", "ofter": "offer", "tund": "fund",
    "nedge": "hedge", "surrent": "current", "atter": "after",
    "maintaning": "maintaining", "policles": "policies",
    "funa": "fund", "milion": "million", "barbel": "barbell",
}
OCR_WORD_PATTERN = re.compile(
    r"\b(?:" + "|".join(re.escape(word) for word in COMMON_OCR_WORDS) + r")\b",
    re.I,
)


def correct_ocr_text(value: str) -> str:
    """Apply only reviewed, recurring OCR corrections to a single source line."""
    # Initial capital I is often read as lowercase l or omitted in the
    # A/B/C Correct/Incorrect explanation labels. Normalize these first so
    # answer-phase detection and the website key parser see the source label.
    value = re.sub(
        r"^([ABC])\s*[.:!]?\s*(lIncorrect|[Il]?ncorrect|Correct)\b",
        lambda match: f"{match.group(1)}."
        + ("Correct" if match.group(2).lower() == "correct" else "Incorrect"),
        value, flags=re.I,
    )
    value = re.sub(r"^[Il]?ncorrect\b", "Incorrect", value, flags=re.I)

    def replace(match: re.Match[str]) -> str:
        original = match.group()
        if original.lower() == "glps":
            return "GIPS"
        target = COMMON_OCR_WORDS[original.lower()]
        return target.capitalize() if original[0].isupper() and target != "bps" else target

    value = OCR_WORD_PATTERN.sub(replace, value)
    value = re.sub(r"\bGlPS\b|\bGlPs\b|\bGIPs\b", "GIPS", value)
    return value

PREAMBLE = r"""\documentclass[UTF8,a4paper,10pt]{ctexart}
\usepackage{amsmath,amssymb,graphicx,geometry,array,tabularx,longtable}
\geometry{margin=21mm}
\setlength{\parindent}{0pt}
\setlength{\parskip}{1pt}
\emergencystretch=3em
\begin{document}
"""


@dataclass
class Row:
    page: int
    y: float
    x: float
    parts: list[dict]

    @property
    def text(self) -> str:
        ordered = sorted(self.parts, key=lambda part: part["x"])
        result = ""
        for part in ordered:
            word = part["text"].strip()
            if not word:
                continue
            if not result:
                result = word
            elif result.endswith(("'", "’")) and word[:1].lower() == "s":
                result += word
            else:
                result += " " + word
        return result


def read_pages(key: str) -> list[dict]:
    path = OCR / f"{key}.jsonl"
    if not path.exists():
        raise FileNotFoundError(f"Missing {path}; run ocr_2026_exam.py first")
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


def rows(pages: list[dict], key: str | None = None) -> list[Row]:
    result = []
    for record in pages:
        current: list[Row] = []
        for original in sorted(record["lines"], key=lambda line: (-line["y"], line["x"])):
            item = dict(original)
            item["text"] = MANUAL_NUMBER_CORRECTIONS.get(
                (key, record["page"], item["text"].strip()), item["text"])
            item["text"] = MANUAL_TEXT_CORRECTIONS.get(
                (key, record["page"], item["text"].strip()), item["text"])
            item["text"] = correct_ocr_text(item["text"])
            if current and abs(current[-1].y - item["y"]) <= .0065:
                current[-1].parts.append(item)
            else:
                current.append(Row(record["page"], item["y"], item["x"], [item]))
        for page, y, number in MANUAL_ANSWER_MARKERS.get(key, []):
            if page == record["page"]:
                current.append(Row(page, y, .093, [{"text": str(number), "x": .093,
                                                    "y": y, "confidence": 1.0}]))
        current.sort(key=lambda row: -row.y)
        result.extend(current)
    return result


def escape(text: str) -> str:
    special = {"\\": r"\textbackslash{}", "&": r"\&", "%": r"\%",
               "$": r"\$", "#": r"\#", "_": r"\_", "{": r"\{",
               "}": r"\}", "~": r"\textasciitilde{}", "^": r"\textasciicircum{}",
               "¹": r"\textsuperscript{1}", "²": r"\textsuperscript{2}",
               "³": r"\textsuperscript{3}", "⁴": r"\textsuperscript{4}",
               "₀": r"\textsubscript{0}"}
    return "".join(special.get(char, char) for char in text)


PROSE_LINE = re.compile(r"^\\noindent (.*)\\par$")
ANSWER_OPTION_START = re.compile(
    r"^(?:\\textbf\{[ABC]\.\}|[ABC][.):]\s*(?:Correct|Incorrect)?\b)", re.I,
)
NEW_PROSE_START = re.compile(
    r"^(?:\\textbf\{[ABC]\.\}|[ABC][.):]\s*(?:Correct|Incorrect)?\b|"
    r"Correct Answer\s*[:：]|Step\s*\d+\b\s*:?|Part\s+[A-Z]\b|"
    r"(?:Strategy|Policy|Action|Item|Characteristic)\s+\d+\s*:|"
    r"Statement\s+\d+\s*(?::|\s+[A-Z])|"
    r"Baker's expected utility for Allocation [ABC]\s*[:：]|"
    r"(?-i:Determine|Calculate|Explain|Identify|Discuss|Recommend)\b|"
    r"(?-i:Verdi notes|Given the three constraints)\b|"
    r"The value added by the plan's decision\b|"
    r"[•◦▪●]\s|\(?\d+(?:\.\d+)*[.)]\s|Question\s+\d+\b)", re.I,
)
STANDALONE_START = re.compile(
    r"^(?:Exhibit\s*\d+\s*$|Client\s+[12]\s*$|Statement\s+\d+\s*$|"
    r"TOPIC:|TOTAL POINT VALUE)", re.I,
)
SOURCE_TABLE_ROW = re.compile(
    r"^(?:Current CDS Effective|CDS Spread Spread Duration|"
    r"Current Composition Expected Composition|Product [（(]% of Total|"
    r"Product Revenue[）)] Product Revenue[）)]|"
    r"\d+ years \d+ bps [\d.]+|Fund 1 Fund 2|"
    r"12-month total return\b|Cash holdings\b|Expense ratio\b|"
    r"(?:Whole and term life insurance|Universal life insurance|"
    r"Variable life insurance|Fixed annuities|Variable annuities)\b|"
    r"Total 100% 100%$|"
    r"\$[\d,.]+\s+[\d.]+\s+\d+%\s+\$[\d,.]+|"
    r"Base fee\s+\d+\\?%$|Sharing\s+\d+\\?%$|"
    r"\d{1,3},\d{3}\s+shares\s+@\s+EUR\s+[\d.]+$)", re.I,
)
INLINE_BLOCK_START = re.compile(
    r"\s+(?=(?:(?:Strategy|Policy|Action|Item|Characteristic)\s+\d+\s*:|"
    r"Statement\s+\d+\s*(?::|\s+[A-Z])|"
    r"Baker's expected utility for Allocation [ABC]\s*[:：]|"
    r"Effective spread of Trade\s+\d+\s*=|Step\s+\d+\b|"
    r"Base fee\s+\d+\\?%|Sharing\s+\d+\\?%|"
    r"The value added by the plan's decision|"
    r"\d{1,3},\d{3}\s+shares\s+@\s+EUR\s+[\d.]+))",
    re.I,
)
LABEL_FORMULA_START = re.compile(r"(?<=[:：])\s+(?=(?:Um|1)\s*=)")
ABBREVIATION_END = re.compile(
    r"(?:\bInc|\bLtd|\bCorp|\bCo|\bMr|\bMrs|\bMs|\bDr|"
    r"\bProf|\bvs|\be\.g|\bi\.e|\bU\.S)\.$", re.I,
)
FORMULA_PROSE_START = re.compile(r"\s+(?=[A-Z][a-z]+\b)")
FORCE_FORMULA_PROSE_START = re.compile(
    r"^(?:With|The|Therefore|At|This|Hence|Thus|Consequently|Because|"
    r"Since|Given|After|Before|For|If|Using|As|However|It|We|Portfolio|Return|"
    r"Alternatively|Solving|Method|Strategy|Step|Effective|Combined|Both|"
    r"Fully|Weighted|Total|There|Second|Active|Breadth|Baker)\b"
)


def sentence_complete(value: str) -> bool:
    """A printed period/question mark ends a logical prose line."""
    value = value.rstrip().rstrip('"\'’”）)]')
    return bool(re.search(r"[.!?。！？]$", value) and
                not ABBREVIATION_END.search(value))


def source_line_kind(value: str) -> str:
    """Classify a line as a new sentence block, table/formula, or continuation."""
    value = value.strip()
    if not value:
        return "standalone"
    if NEW_PROSE_START.match(value):
        return "start"
    if (" | " in value or value.startswith("| ") or value.endswith(" |")) and not re.search(
        r"\bStandard\s+\|\s*[（(]", value, re.I
    ):
        return "standalone"
    if STANDALONE_START.match(value) or SOURCE_TABLE_ROW.match(value):
        return "standalone"
    if "=" in value and re.match(r"^[^=,:]{1,55}\s*=", value):
        return "formula"
    return "continuation"


def join_fragment(left: str, right: str) -> str:
    """Join OCR baselines without changing their words or punctuation."""
    return left.rstrip() + ("" if left.rstrip().endswith("-") else " ") + right.lstrip()


def formula_result_complete(value: str, next_text: str = "") -> bool:
    """A numeric result can stand alone before the next prose sentence."""
    if not FORCE_FORMULA_PROSE_START.match(next_text):
        for opening, closing in (("(", ")"), ("（", "）"), ("[", "]"), ("［", "］")):
            if value.count(opening) > value.count(closing):
                return False
    value = value.rstrip().rstrip(".。，,;；")
    has_numeric_result = bool(re.search(r"(?:\d|\\?%|bps|）|\))$", value, re.I))
    return has_numeric_result and ("=" in value or bool(FORCE_FORMULA_PROSE_START.match(next_text)))


def split_formula_prose_line(value: str) -> list[str]:
    """Separate a displayed result from prose OCR placed on its baseline."""
    pieces: list[str] = []
    start = 0
    boundaries = sorted({match.start(): match.end()
                         for pattern in (FORMULA_PROSE_START, INLINE_BLOCK_START,
                                         LABEL_FORMULA_START)
                         for match in pattern.finditer(value)}.items())
    for position, end in boundaries:
        before = value[start:position].rstrip()
        following = value[end:]
        if (INLINE_BLOCK_START.match(value, position) or
            LABEL_FORMULA_START.match(value, position) or
            formula_result_complete(before, following)):
            pieces.append(before)
            start = end
    pieces.append(value[start:].strip())
    return [piece for piece in pieces if piece]


def reflow_plain(value: str) -> str:
    """One physical line per complete sentence or distinct source row in JSON."""
    output: list[str] = []
    pending = ""

    def flush() -> None:
        nonlocal pending
        if pending:
            output.append(pending)
            pending = ""

    for raw in value.splitlines():
        for line in split_formula_prose_line(raw.strip()) if raw.strip() else [""]:
            if not line:
                flush()
                if output and output[-1]:
                    output.append("")
                continue
            kind = source_line_kind(line)
            if kind == "standalone":
                flush()
                output.append(line)
            elif kind == "start":
                flush()
                pending = line
            elif kind == "formula":
                if pending and formula_result_complete(pending, line):
                    flush()
                    pending = line
                elif (pending and not sentence_complete(pending) and
                    not pending.endswith((":", "：")) and
                    source_line_kind(pending) != "formula" and
                    (pending.endswith(("=", "+", "−", "-", "×", "/")) or
                     ANSWER_OPTION_START.match(pending))):
                    pending = join_fragment(pending, line)
                else:
                    flush()
                    pending = line
            elif not pending:
                pending = line
            elif sentence_complete(pending):
                flush()
                pending = line
            elif formula_result_complete(pending, line) and FORMULA_PROSE_START.match(" " + line):
                flush()
                pending = line
            else:
                pending = join_fragment(pending, line)
    flush()
    return "\n".join(output).strip()


def reflow_tex_prose(value: str) -> str:
    """Remove baseline-level TeX paragraphs, including across PDF page comments."""
    output: list[str] = []
    pending = ""
    deferred: list[str] = []

    def flush() -> None:
        nonlocal pending
        if pending:
            output.append(r"\noindent " + pending + r"\par")
            pending = ""
        if deferred:
            output.extend(deferred)
            deferred.clear()

    for line in value.splitlines():
        match = PROSE_LINE.fullmatch(line)
        if match:
            for body in split_formula_prose_line(match.group(1).strip()):
                kind = source_line_kind(body)
                if kind == "standalone":
                    flush()
                    output.append(r"\noindent " + body + r"\par")
                elif kind == "start":
                    flush()
                    pending = body
                elif kind == "formula":
                    if pending and formula_result_complete(pending, body):
                        flush()
                        pending = body
                    elif (pending and not sentence_complete(pending) and
                        not pending.endswith((":", "：")) and
                        source_line_kind(pending) != "formula" and
                        (pending.endswith(("=", "+", "−", "-", "×", "/")) or
                         ANSWER_OPTION_START.match(pending))):
                        pending = join_fragment(pending, body)
                    else:
                        flush()
                        pending = body
                elif not pending:
                    flush()
                    pending = body
                elif sentence_complete(pending):
                    flush()
                    pending = body
                elif formula_result_complete(pending, body) and FORMULA_PROSE_START.match(" " + body):
                    flush()
                    pending = body
                else:
                    pending = join_fragment(pending, body)
        elif pending and (not line.strip() or line.startswith("% Source PDF page")):
            deferred.append(line)
        else:
            flush()
            output.append(line)
    flush()
    return "\n".join(output) + "\n"


def module_title(text: str) -> bool:
    return bool(re.search(r"\b(?:Part|Module)\s+\d+\s*:", text, re.I))


def marker_number(row: Row) -> int | None:
    if len(row.parts) != 1 or not .082 <= row.x <= .11:
        return None
    value = row.text.strip()
    if not re.fullmatch(r"\d{1,3}", value):
        return None
    return int(value)


def explanation_line(text: str) -> bool:
    return bool(re.match(r"^[ABC]\s*[.:]\s*(?:Correct|Incorrect)\b", text, re.I))


def is_table_row(row: Row) -> bool:
    if len(row.parts) < 2:
        return False
    parts = sorted(row.parts, key=lambda part: part["x"])
    if parts[-1]["x"] - parts[0]["x"] < .07:
        return False
    if len(parts[0]["text"]) > 85:
        return False
    return True


def table_tex(table: list[Row]) -> str:
    count = min(7, max(len(row.parts) for row in table))
    columns = "*{" + str(count) + r"}{>{\raggedright\arraybackslash}X}"
    result = [r"\begin{center}\footnotesize", r"\begin{tabularx}{\linewidth}{" + columns + "}"]
    full_rows = [sorted(row.parts, key=lambda part: part["x"])[:count]
                 for row in table if len(row.parts) >= count]
    anchors = [median(parts[index]["x"] for parts in full_rows)
               for index in range(count)]
    for row in table:
        cells = [""] * count
        next_index = 0
        for part in sorted(row.parts, key=lambda item: item["x"]):
            choices = range(next_index, count)
            if not choices:
                cells[-1] += " " + escape(part["text"].strip())
                continue
            index = min(choices, key=lambda column: abs(part["x"] - anchors[column]))
            cells[index] = escape(part["text"].strip())
            next_index = index + 1
        result.append(" & ".join(cells) + r"\\")
    result += [r"\end{tabularx}", r"\end{center}"]
    return "\n".join(result)


def manual_table_at(key: str, page: int, y: float) -> dict | None:
    return next((table for table in TABLE_OVERRIDES
                 if table["key"] == key and table["page"] == page
                 and table["bottom"] <= y <= table["top"]), None)


def manual_table_tex(cells: list[list[str]]) -> str:
    count = max(map(len, cells))
    size = r"\scriptsize" if count >= 5 else r"\footnotesize"
    if count == 2:
        columns = r">{\raggedright\arraybackslash}X >{\raggedright\arraybackslash}p{.20\linewidth}"
    else:
        columns = "*{" + str(count) + r"}{>{\raggedright\arraybackslash}X}"
    lines = [r"\begin{center}" + size,
             r"\begin{tabularx}{\linewidth}{" + columns + "}"]
    for row in cells:
        lines.append(" & ".join(escape(value) for value in row) + r"\\")
    lines.extend([r"\end{tabularx}", r"\end{center}"])
    return "\n".join(lines)


def source_option_body(value: str, key: str) -> str:
    """Remove a recognized source option glyph before emitting a clear A/B/C label."""
    value = value.strip()
    if value.upper() == key:
        return ""
    match = re.match(r"^([ABCabcАВ])(?:[.:]|\s)(.*)$", value)
    if match:
        observed = match.group(1).upper().translate(str.maketrans({"А": "A", "В": "B"}))
        if observed == key:
            return match.group(2).strip()
    return value


def source_numbers(source: list[dict], key: str | None = None) -> list[int]:
    return sorted({number for row in rows(source, key)
                   if (number := marker_number(row)) is not None and number <= 100})


def option_split(lines: list[str], meta: list[dict] | None = None) -> tuple[list[str], list[dict], list[int]]:
    def label(line: str) -> tuple[str, str] | None:
        value = line.strip()
        if value in {"A", "B", "C", "a", "b", "c", "А", "В"}:
            return value.upper().translate(str.maketrans({"А": "A", "В": "B"})), ""
        match = re.match(r"^([ABCabcАВ])(?:[.:]|\s)(.*)$", value)
        if not match:
            return None
        key = match.group(1).upper().translate(str.maketrans({"А": "A", "В": "B"}))
        # A question beginning "A portfolio ..." is prose, not option A.
        if value.rstrip().endswith(("?", "？", ":", "：")):
            return None
        return key, match.group(2).strip()

    def geometric() -> tuple[list[str], list[dict], list[int]] | None:
        if not meta or len(meta) != len(lines):
            return None
        prompt_end = [index for index, line in enumerate(lines)
                      if line.rstrip().endswith(("?", "？", ":", "："))
                      and meta[index]["x"] < .097]
        if not prompt_end:
            return None
        start = prompt_end[-1] + 1
        tail = meta[start:]
        if not 3 <= len(tail) <= 12:
            return None
        gaps = []
        for index in range(1, len(tail)):
            prev, current = tail[index - 1], tail[index]
            gap = prev["y"] - current["y"] if prev["page"] == current["page"] else .08
            explicit = label(lines[start + index])
            if explicit and explicit[0] in "BC":
                gap += .035
            gaps.append((gap, index))
        if len(gaps) < 2:
            return None
        boundaries = sorted(index for _, index in sorted(gaps, reverse=True)[:2])
        spans = [0, *boundaries, len(tail)]
        options = []
        for key, left, right in zip("ABC", spans, spans[1:]):
            pieces = lines[start + left:start + right]
            if not pieces:
                return None
            first = label(pieces[0])
            if first and first[0] == key:
                pieces[0] = first[1]
            elif key == "B" and pieces[0].strip() in {"5", "8"}:
                pieces = pieces[1:]
            value = " ".join(piece.strip() for piece in pieces if piece.strip())
            if not value:
                return None
            options.append({"key": key, "text": value})
        return lines[:start], options, [start + left for left in spans[:-1]]

    tail_start = max(0, len(lines) - 18)
    labeled = [(tail_start + index, *parsed)
               for index, line in enumerate(lines[tail_start:])
               if (parsed := label(line))]
    for a_pos, a_key, _ in reversed(labeled):
        if a_key != "A":
            continue
        b = next(((index, value) for index, key, value in labeled
                  if index > a_pos and key == "B"), None)
        c = next(((index, value) for index, key, value in labeled
                  if b and index > b[0] and key == "C"), None)
        if not b or not c or c[0] < len(lines) - 7:
            continue
        starts = [(a_pos, "A"), (b[0], "B"), (c[0], "C")]
        options = []
        for position, (start, key) in enumerate(starts):
            end = starts[position + 1][0] if position < 2 else len(lines)
            parsed = label(lines[start])
            value = " ".join([parsed[1], *lines[start + 1:end]]).strip()
            options.append({"key": key, "text": value})
        if all(option["text"] for option in options) and a_pos > 0:
            return lines[:a_pos], options, [position for position, _ in starts]

    tail = lines[max(0, len(lines) - 9):]
    offsets = [max(0, len(lines) - 9) + index for index, line in enumerate(tail)
               if (parsed := label(line)) and parsed[0] == "A"]
    start = offsets[-1] if offsets else None
    if start is None:
        prompts = [index for index, line in enumerate(lines)
                   if line.rstrip().endswith(("?", "？", ":", "："))]
        start = prompts[-1] + 1 if prompts else None
    if start is None or not 3 <= len(lines) - start <= 6:
        return geometric() or (lines, [], [])
    candidate = []
    positions = []
    for offset, line in enumerate(lines[start:]):
        parsed = label(line)
        if parsed and not parsed[1] and candidate:
            candidate.append([parsed[0], ""])
            positions.append(start + offset)
        elif parsed and parsed[1]:
            candidate.append([parsed[0], parsed[1]])
            positions.append(start + offset)
        elif candidate and not candidate[-1][1]:
            candidate[-1][1] = line.strip()
        else:
            candidate.append(["", line.strip()])
            positions.append(start + offset)
    if len(candidate) != 3:
        return geometric() or (lines, [], [])
    options = [{"key": key, "text": value} for key, (_, value) in zip("ABC", candidate)]
    if any(not option["text"] for option in options):
        return geometric() or (lines, [], [])
    return lines[:start], options, positions


def split_context(lines: list[str], options: list[dict], has_shared_case: bool) -> tuple[str, str]:
    if not has_shared_case or len(lines) < 3:
        return "", "\n".join(lines).strip()
    instruction = re.compile(r"^(?:Determine|Calculate|Explain|Justify|Identify|State|Describe|Recommend|Select|Evaluate|The .+? is closest to|Which |What )\b", re.I)
    starts = [index for index, line in enumerate(lines) if instruction.search(line)]
    if starts:
        start = starts[-1]
        if (len(starts) > 1 and re.match(r"^Justify\b", lines[start], re.I)
                and starts[-2] >= len(lines) - 7):
            start = starts[-2]
        if start and start >= len(lines) - 5:
            return "\n".join(lines[:start]).strip(), "\n".join(lines[start:]).strip()
    if options:
        trailing = [index for index, line in enumerate(lines)
                    if line.endswith((":", "：", "?", "？"))]
        if trailing and trailing[-1] >= len(lines) - 3:
            start = trailing[-1]
            return "\n".join(lines[:start]).strip(), "\n".join(lines[start:]).strip()
    return "", "\n".join(lines).strip()


def structured_items(name: str, answer_key: str, answer_pages: list[dict],
                     question_pages: list[dict] | None) -> tuple[list[dict], dict]:
    bank_id = name
    bank_title = ("2026 Mock " + name.removeprefix("2026_mock_").upper()
                  if question_pages else
                  "2026 Practice Pack " + name.removeprefix("2026_pp_"))
    section_title = name.replace("_", " ").upper()
    section_index = 0
    group_index = 0
    group_title = ""
    shared_context = ""
    question_number = 0
    current = None
    skip_printed_number = False
    items = []
    source_answer = answer_pages[0]["source_pdf"]
    source_question = question_pages[0]["source_pdf"] if question_pages else source_answer
    anomalies = []
    reclassified_written = []

    def current_section() -> tuple[str, str]:
        if question_pages and group_index:
            return (f"{name}-set-{group_index}",
                    f"Question Set {group_index}: {group_title.removeprefix('TOPIC:').strip()}")
        return f"{name}-section-{section_index or 1}", section_title

    def finish() -> None:
        nonlocal current, shared_context
        if current is None:
            return
        question_lines = current.pop("_question_lines")
        question_meta = current.pop("_question_meta")
        answer_lines = current.pop("_answer_lines")
        prompt_lines, options, option_starts = option_split(question_lines, question_meta)
        first_in_group = bool(group_title) and current["number"] == current["_group_start"]
        context, prompt = split_context(prompt_lines, options, first_in_group)
        if context:
            shared_context = context
        current.pop("_group_start")
        current["context_text"] = shared_context if group_title else ""
        current["prompt_text"] = prompt
        current["prompt_text"] = (current["prompt_text"]
                                  .replace("oftotal return", "of total return")
                                  .replace("If the\nmanager", "If the manager")
                                  .replace("The credit spreads\nare", "The credit spreads are"))
        if current["id"] == "2026_pp_06-s6-q12":
            current["prompt_text"] = (
                "At a training workshop, the following comments are made in relation to key financial ratios:\n"
                "Trainee 1: The Debt/Capital (or leverage) ratio is more relevant for analyzing high-yield issuers than investment-grade issuers.\n"
                "Trainee 2: The EBITDA/Interest Expense (or coverage) ratio is not suitable for analyzing firms with high cash flow variability.\n"
                "Trainee 3: The EBITDA/Total Assets (or leverage) ratio takes account of working capital changes.\n"
                "Which trainee's statement is most accurate?"
            )
        if current["id"] == "2026_pp_06-s6-q13":
            current["prompt_text"] = (
                "An investor has formed expectations for the following bond rating categories and intends to underweight the rating category with the lowest expected excess return over the coming year:\n"
                "Rating category | Current OAS | Expected change in OAS | Expected loss (POD × LGD) | Effective spread duration\n"
                "A | 0.80% | -0.20% | 0.05% | 6.0\n"
                "Baa | 1.25% | -0.50% | 0.50% | 5.5\n"
                "Ba | 2.40% | -0.38% | 0.80% | 4.5\n"
                "Assuming no change in spread duration over the coming year, which rating category should the investor underweight?"
            )
        current["options"] = options
        current["solution_text"] = "\n".join(answer_lines).strip()
        current["figures"] = []
        keys = set()
        for line in answer_lines:
            match = re.match(r"^([ABC])\s*[.,:]\s*Correct\b", line, re.I)
            if match:
                keys.add(match.group(1).upper())
        if question_pages and not keys and options:
            # Constructed-response subparts can resemble three choices in OCR.
            # Preserve the entire instruction as a free-response prompt.
            options = []
            context, prompt = split_context(question_lines, [], first_in_group)
            if context:
                shared_context = context
            current["context_text"] = shared_context if group_title else ""
            current["prompt_text"] = prompt
            current["options"] = []
            reclassified_written.append({"id": current["id"],
                                         "answer_pdf_page": current["source_answer_page"],
                                         "reason": "source requires written explanation/calculation and gives no A/B/C key"})
            option_starts = []
        current["_option_locations"] = [
            {**question_meta[start], "key": option["key"], "text": option["text"]}
            for start, option in zip(option_starts, options)
        ]
        if options and len(current["_option_locations"]) != 3:
            anomalies.append(f"{current['id']}: could not locate all three source option rows")
        current["correct_key"] = next(iter(keys)) if len(keys) == 1 and len(options) == 3 else None
        if not current["solution_text"]:
            anomalies.append(f"{current['id']}: no solution text")
        if not current["prompt_text"]:
            anomalies.append(f"{current['id']}: blank question prompt at answer PDF page {current['source_answer_page']}")
        if keys and len(options) != 3:
            anomalies.append(f"{current['id']}: explicit answer key but {len(options)} parsed options at answer PDF page {current['source_answer_page']}")
        if len(options) == 3 and current["correct_key"] is None:
            anomalies.append(f"{current['id']}: no unambiguous source correct key")
        for field in ("context_text", "prompt_text", "solution_text"):
            current[field] = reflow_plain(current[field])
        for option in current["options"]:
            option["text"] = reflow_plain(option["text"])
        items.append(current)
        current = None

    seen_manual_tables = set()
    for row in rows(answer_pages, answer_key):
        manual = manual_table_at(answer_key, row.page, row.y)
        if manual:
            marker = (row.page, manual["top"])
            if marker in seen_manual_tables:
                continue
            seen_manual_tables.add(marker)
            text = "\n".join(" | ".join(cells) for cells in manual["cells"])
            if manual.get("after_text"):
                text += "\n" + manual["after_text"]
        else:
            text = row.text.strip()
        if module_title(text):
            finish()
            section_index += 1
            section_title = text
            question_number = 0
            group_title = ""
            shared_context = ""
            continue
        if text in {"案例分析题", "单项选择题", "写作题"}:
            if question_pages is None:
                finish()
                question_number += 1
                skip_printed_number = True
                section_id, item_section_title = current_section()
                current = {
                    "id": f"{name}-s{section_index or 1}-q{question_number}",
                    "bank_id": bank_id, "bank_title": bank_title,
                    "section_id": section_id, "section_title": item_section_title,
                    "group_title": "",
                    "number": question_number,
                    "source_question_pdf": source_question,
                    "source_answer_pdf": source_answer,
                    "source_answer_page": row.page,
                    "_question_lines": [], "_question_meta": [], "_answer_lines": [],
                    "_group_start": question_number,
                }
            continue
        number = marker_number(row)
        if number is not None and skip_printed_number and number == question_number:
            skip_printed_number = False
            continue
        if number is not None and number == question_number + 1:
            finish()
            question_number = number
            section_id, item_section_title = current_section()
            current = {
                "id": f"{name}-s{section_index or 1}-q{number}",
                "bank_id": bank_id, "bank_title": bank_title,
                "section_id": section_id, "section_title": item_section_title,
                "group_title": group_title,
                "number": number,
                "source_question_pdf": source_question,
                "source_answer_pdf": source_answer,
                "source_answer_page": row.page,
                "_question_lines": [], "_question_meta": [], "_answer_lines": [],
                "_group_start": number if not group_title else current_group_start,
            }
            continue
        if current is None:
            continue
        if text.startswith("TOPIC:"):
            group_index += 1
            group_title = text
            shared_context = ""
            current_group_start = question_number
            current["group_title"] = group_title
            current["section_id"], current["section_title"] = current_section()
            current["_group_start"] = question_number
            continue
        if text.startswith("答案解析"):
            current["_answer_lines"] = []
            current["_phase"] = "answer"
            continue
        if explanation_line(text) and current.get("_phase") != "answer":
            current["_phase"] = "answer"
        if text.startswith(("Practice Pack Level", "2026 Portfolio Management Mock Exam", "TOTAL POINT VALUE")):
            continue
        if text:
            key = "_answer_lines" if current.get("_phase") == "answer" else "_question_lines"
            current[key].append(text)
            if key == "_question_lines":
                current["_question_meta"].append({"page": row.page, "y": row.y, "x": row.x})
    finish()
    for item in items:
        item.pop("_phase", None)
    return items, {"structured_items": len(items), "structured_anomalies": anomalies,
                   "reclassified_written_response": reclassified_written,
                   "graded_items": sum(item["correct_key"] is not None for item in items)}


def build_one(name: str, answer_key: str, question_key: str | None) -> dict:
    answer_pages = read_pages(answer_key)
    answer_rows = rows(answer_pages, answer_key)
    question_pages = read_pages(question_key) if question_key else None
    items, structure_report = structured_items(name, answer_key, answer_pages, question_pages)
    option_markers = {
        (location["page"], round(location["y"], 7)): location["key"]
        for item in items for location in item["_option_locations"]
    }
    observed_source_numbers = source_numbers(question_pages, question_key) if question_pages else []
    source_count = len(observed_source_numbers) if question_pages else None
    source_max = max(observed_source_numbers, default=0) if question_pages else None

    source_pdf = question_pages[0]["source_pdf"] if question_pages else answer_pages[0]["source_pdf"]
    source_stem = Path(source_pdf).stem
    title = source_stem
    out = [PREAMBLE, rf"\section*{{{escape(title)}}}",
           f"% Answer source: {answer_pages[0]['source_pdf']}"]
    if question_pages:
        out.append(f"% Question source: {question_pages[0]['source_pdf']}")
    report = {
        "answer_source": answer_pages[0]["source_pdf"],
        "question_source": question_pages[0]["source_pdf"] if question_pages else answer_pages[0]["source_pdf"],
        "answer_pages": len(answer_pages),
        "question_pages": len(question_pages) if question_pages else len(answer_pages),
        "source_question_markers": source_count,
        "source_question_max": source_max,
        "source_question_missing_ocr_markers": sorted(set(range(1, (source_max or 0) + 1))
                                                      - set(observed_source_numbers)),
        "ocr_lines": sum(len(page["lines"]) for page in answer_pages),
        "low_confidence_lines": sum(line["confidence"] < .5 for page in answer_pages for line in page["lines"]),
        "answer_page_ocr": [
            {"page": page["page"], "lines": len(page["lines"]),
             "low_confidence_lines": sum(line["confidence"] < .5 for line in page["lines"])}
            for page in answer_pages],
        "question_page_ocr": [
            {"page": page["page"], "lines": len(page["lines"]),
             "low_confidence_lines": sum(line["confidence"] < .5 for line in page["lines"])}
            for page in question_pages] if question_pages else [],
        "question_numbers": [],
        "answer_labels": 0,
        "table_rows": 0,
        "explicit_option_labels": 0,
        "unpaired_questions": [],
    }
    if name == "2026_pp_06":
        report["source_discrepancies"] = [
            {"page": 106, "item_id": "2026_pp_06-s7-q15",
             "note": "The scanned source prints 10⁴ in the correct B calculation, but the C calculation appears as 104 without a superscript; the latter is retained as printed."}
        ]
    last_page = 0
    current_question = 0
    current_module = 0
    has_answer = False
    category = ""
    skip_printed_number = False
    seen_manual_tables = set()
    i = 0
    while i < len(answer_rows):
        row = answer_rows[i]
        text = row.text.strip()
        if row.page != last_page:
            out.append(f"\n% Source PDF page {row.page}\n")
            last_page = row.page
        manual = manual_table_at(answer_key, row.page, row.y)
        if manual:
            marker = (row.page, manual["top"])
            if marker not in seen_manual_tables:
                out.append(manual_table_tex(manual["cells"]))
                if manual.get("after_text"):
                    out.append(r"\noindent " + escape(manual["after_text"]) + r"\par")
                report["table_rows"] += len(manual["cells"])
                seen_manual_tables.add(marker)
            i += 1
            continue
        option_key = option_markers.get((row.page, round(row.y, 7)))
        if option_key and not has_answer:
            body = source_option_body(text, option_key)
            out.append(r"\noindent \textbf{" + option_key + ".} " + escape(body) + r"\par")
            report["explicit_option_labels"] += 1
            i += 1
            continue
        if module_title(text):
            if current_question and not has_answer:
                report["unpaired_questions"].append([current_module, current_question])
            current_module += 1
            current_question = 0
            has_answer = False
            out.append(r"\section*{" + escape(text) + "}")
            i += 1
            continue
        if text in {"案例分析题", "单项选择题", "写作题"}:
            if text != category:
                category = text
                out.append(r"\subsection*{" + escape(text) + "}")
            if question_key is None:
                if current_question and not has_answer:
                    report["unpaired_questions"].append([current_module, current_question])
                current_question += 1
                has_answer = False
                skip_printed_number = True
                report["question_numbers"].append([current_module, current_question, row.page])
                out.append(r"\subsection*{Question " + str(current_question) + "}")
            i += 1
            continue
        number = marker_number(row)
        if number is not None and skip_printed_number and number == current_question:
            skip_printed_number = False
            i += 1
            continue
        if number is not None and (number == current_question + 1 or
                                   (current_question == 0 and number == 1)):
            if current_question and not has_answer:
                report["unpaired_questions"].append([current_module, current_question])
            current_question = number
            has_answer = False
            report["question_numbers"].append([current_module, number, row.page])
            out.append(r"\subsection*{Question " + str(number) + "}")
            i += 1
            continue
        if text.startswith("答案解析"):
            has_answer = True
            report["answer_labels"] += 1
            out.append(r"\par\medskip\noindent\textbf{答案解析 / Answer and explanation}\par")
            i += 1
            continue
        if explanation_line(text) and not has_answer:
            has_answer = True
            report["answer_labels"] += 1
            out.append(r"\par\medskip\noindent\textbf{答案解析 / Answer and explanation}\par")
        if text.startswith(("Practice Pack Level", "2026 Portfolio Management Mock Exam")):
            i += 1
            continue
        if text.startswith(("TOPIC:", "TOTAL POINT VALUE")):
            out.append(r"\textbf{" + escape(text) + r"}\par")
            i += 1
            continue
        if answer_key == "pp_06" and row.page == 83 and .48 < row.y < .50:
            out.append(r"\begin{center}\small\begin{tabularx}{\linewidth}{>{\bfseries}l X}")
            out.append(r"Trainee 1 & The Debt/Capital (or leverage) ratio is more relevant for analyzing high-yield issuers than investment-grade issuers.\\")
            out.append(r"Trainee 2 & The EBITDA/Interest Expense (or coverage) ratio is not suitable for analyzing firms with high cash flow variability.\\")
            out.append(r"Trainee 3 & The EBITDA/Total Assets (or leverage) ratio takes account of working capital changes.\\")
            out.append(r"\end{tabularx}\end{center}")
            out.append(r"\noindent Which trainee's statement is most accurate?\par")
            i += 1
            while i < len(answer_rows) and answer_rows[i].page == 83 and .32 < answer_rows[i].y < .50:
                i += 1
            continue
        if answer_key == "pp_06" and row.page == 84 and .425 < row.y < .435:
            out.append(r"\begin{center}\footnotesize\begin{tabularx}{\linewidth}{l*{4}{>{\raggedright\arraybackslash}X}}")
            out.append(r"Rating category & Current OAS & Expected $\Delta$OAS & Expected loss (POD $\times$ LGD) & Effective spread duration\\")
            out.append(r"A & 0.80\% & -0.20\% & 0.05\% & 6.0\\")
            out.append(r"Baa & 1.25\% & -0.50\% & 0.50\% & 5.5\\")
            out.append(r"Ba & 2.40\% & -0.38\% & 0.80\% & 4.5\\")
            out.append(r"\end{tabularx}\end{center}")
            out.append(r"\noindent Assuming no change in spread duration over the coming year, which rating category should the investor underweight?\par")
            i += 1
            while i < len(answer_rows) and answer_rows[i].page == 84 and .20 < answer_rows[i].y < .435:
                i += 1
            continue
        if re.match(r"^Exhibit\s*\d+\s*(?:$|[:—-])", text, re.I):
            out.append(r"\medskip\textbf{" + escape(text) + r"}\par")
            i += 1
            continue
        if is_table_row(row):
            table = [row]
            j = i + 1
            while j < len(answer_rows):
                following = answer_rows[j]
                if following.page != row.page or not is_table_row(following):
                    break
                if table[-1].y - following.y > .052:
                    break
                table.append(following)
                j += 1
            if len(table) >= 2:
                out.append(table_tex(table))
                report["table_rows"] += len(table)
                i = j
                continue
        if text:
            out.append(r"\noindent " + escape(text) + r"\par")
        i += 1
    if current_question and not has_answer:
        report["unpaired_questions"].append([current_module, current_question])
    expected_manual = {(table["page"], table["top"])
                       for table in TABLE_OVERRIDES if table["key"] == answer_key}
    report["manual_tables_applied"] = len(seen_manual_tables)
    report["manual_tables_missing"] = [
        {"page": page, "top": top} for page, top in sorted(expected_manual - seen_manual_tables)]
    out.append(r"\end{document}")
    OUT.mkdir(parents=True, exist_ok=True)
    target = OUT / f"{source_stem}.tex"
    target.write_text(reflow_tex_prose("\n".join(out) + "\n"), encoding="utf-8")
    report["output"] = str(target.relative_to(ROOT))
    report["source_filename_stem"] = source_stem
    report.update(structure_report)
    report["sections"] = [
        {"section_id": section_id, "section_title": section_title,
         "question_count": sum(item["section_id"] == section_id for item in items)}
        for section_id, section_title in dict.fromkeys(
            (item["section_id"], item["section_title"]) for item in items)]
    report["detected_questions"] = len(report["question_numbers"])
    report["paired_answers"] = report["answer_labels"]
    print(name, report["detected_questions"], "questions;",
          report["paired_answers"], "answer labels;",
          len(report["unpaired_questions"]), "unpaired")
    for item in items:
        item.pop("_option_locations", None)
    return report, items


def main() -> None:
    reports = {}
    all_items = []
    for name, (answer_key, question_key) in PAIRS.items():
        if not (OCR / f"{answer_key}.jsonl").exists():
            continue
        reports[name], items = build_one(name, answer_key, question_key)
        all_items.extend(items)
    QA.parent.mkdir(parents=True, exist_ok=True)
    QA.write_text(json.dumps(reports, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    ITEMS.write_text(json.dumps(all_items, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    expected_names = {Path(report["output"]).name for report in reports.values()}
    if len(expected_names) != len(PAIRS):
        raise ValueError("Could not assign a unique source-based filename to every 2026 exam")
    for legacy_name in PAIRS:
        legacy = OUT / f"{legacy_name}.tex"
        if legacy.name not in expected_names and legacy.exists():
            legacy.unlink()
    print("Wrote", QA.relative_to(ROOT))


if __name__ == "__main__":
    main()
