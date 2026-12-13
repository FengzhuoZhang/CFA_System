"""Generate the Pathway PDF page-by-page proofreading ledger.

Run audit_pathway.py first; then:
    python extraction_codes/qa/make_pathway_report.py /tmp/pathway_audit.json
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'extraction_codes/qa/pathway_pdf.md'

NOTES = {
    1: 'Restored complete style descriptions and visible Chinese annotations.',
    12: 'Restored the subjective/objective comparison wording.',
    15: 'Restored valuation table annotations and selection reasoning.',
    20: 'Restored factor-return regression equations.',
    27: 'Restored IC and rank-IC comparison wording.',
    29: 'Restored forward and historical style-score category rows and source table wording.',
    30: 'Restored regression equations and HBSA/RBSA table; one source line cropped.',
    31: 'Restored active-return equations and factor definitions.',
    33: 'Removed duplicate raw OCR; restored active-share totals.',
    34: 'Restored two active-risk equations.',
    38: 'Restored variance formulas, attribution table, and factor-model example.',
    39: 'Restored relative-risk formulas and attribution table.',
    43: 'Corrected top-down/bottom-up table orientation.',
    44: 'Restored absolute and relative framework wording.',
    48: 'Restored the complete case-question wording.',
    51: 'Restored the liability table wording.',
    53: 'Restored the immunization comparison wording.',
    55: 'Restored convexity formulas; second numerator cropped in source.',
    60: 'Restored single-liability immunization conditions.',
    64: 'Restored multiple- and single-liability comparison wording.',
    65: 'Restored futures BPV formulas.',
    66: 'Restored futures hedge example and swap BPV formula.',
    69: 'Restored swap-hedge arithmetic and scenario payout table.',
    71: 'Restored BPV hedge relation.',
    84: 'Restored bond roll-down example and corrected £ currency.',
    92: 'Restored Australian government-bond table and portfolio duration/convexity calculations.',
    93: 'Corrected screenshot OCR spelling.',
    94: 'Corrected clipped screenshot word.',
    98: 'Restored introductory context and OCR spelling.',
    99: 'Corrected option text OCR.',
    100: 'Restored foreign-currency return equations.',
    101: 'Restored swap-carry table wording.',
    102: 'Restored Treasury bond table and option label.',
    103: 'Restored source table labels and return context.',
    104: 'Restored barbell/bullet return equations.',
    107: 'Corrected spread-measure label.',
    109: 'Restored spread example and interpolation calculations.',
    111: 'Restored ASW/I-spread interpolation and Z-spread equation.',
    113: 'Restored OAS full-value arithmetic and omitted spread-measure matrix columns.',
    115: 'Restored FRN QM/DM table.',
    116: 'Restored aligned FRN spread-measure table.',
    118: 'Corrected answer-label OCR.',
    121: 'Restored gilt and corporate-bond price/return arithmetic.',
    125: 'Restored industrial-bond table and excess-return calculations.',
    127: 'Restored expected-excess-return formula, including holding time.',
    133: 'Restored CDS spread-curve hedge and returns.',
    134: 'Restored CDS option labels and Chinese annotation.',
    137: 'Restored credit roll-down tables and calculations.',
    138: 'Restored CDS roll-down equations; source arithmetic inconsistency retained.',
    140: 'Restored expected-excess-return formula for both scenarios.',
    141: 'Restored CDX strategy return calculations.',
    143: 'Corrected OCR spelling.',
    146: 'Restored multiple-choice option and answer labels.',
    149: 'Corrected answer-label OCR.',
    150: 'Restored VaR equation; source volatility-unit inconsistency flagged.',
    156: 'Restored TWAP explanation.',
    162: 'Restored Chinese handwritten algorithm annotations.',
    164: 'Corrected OCR spelling in implementation-shortfall example.',
    165: 'Corrected OCR heading.',
    167: 'Restored market-adjusted trading-cost equations.',
}


def main():
    audit = json.loads(Path(sys.argv[1]).read_text(encoding='utf-8'))
    if len(audit) != 172 or any(row['native_diff'] for row in audit):
        raise RuntimeError('Native-line audit must cover 172 pages with no differences')
    lines = [
        '# Pathway–Portfolio Management PDF: line-by-line proofreading',
        '',
        'Source: `original_files/Pathway-Portfolio Management 笔记.pdf` (172 pages).',
        '',
        'Output: `extracted_files/Pathway-Portfolio Management 笔记.tex`.',
        '',
        'Method: compare every PDF text-layer line, in page order, with its LaTeX line after the same Unicode/TeX escaping; map every embedded PDF image to its LaTeX block by page position; visually read all text-bearing screenshots against the source images; retain only images with a real chart or diagram. An independent macOS Vision OCR pass was used to triage discrepancies, followed by visual correction. The separate `pathway_retained_graphics.md` records the 43 retained figures.',
        '',
        f'Native text: **{sum(row["source_lines"] for row in audit):,} lines**, all matched exactly on their corresponding source page. Embedded images: **{sum(len(row["images"]) + len(row.get("merged_images", [])) for row in audit)}**, including **43 retained figures**. One duplicate raw OCR block on page 33 was removed because its complete table is already transcribed in the adjacent corrected block.',
        '',
        '## Page-by-page coverage',
        '',
        '| Source page | Native lines | Text screenshot blocks | Retained figures | Proofreading result |',
        '|---:|---:|---|---|---|',
    ]
    for row in audit:
        page = row['page']
        text_blocks = [block for block in row['images'] if block['kind'] != 'figure']
        figures = [block for block in row['images'] if block['kind'] == 'figure']
        embedded = ', '.join(f'`{b["file"]}` ({len(b["first_lines"])} OCR lines)' for b in text_blocks)
        if row.get('merged_images'):
            embedded += (', ' if embedded else '') + ', '.join(
                f'`{name}` (merged transcription)' for name in row['merged_images'])
        graphics = ', '.join(f'`{b["file"]}`' for b in figures)
        result = NOTES.get(page, 'Native lines matched; screenshot/figure visually checked.' if embedded or graphics else 'Native lines matched.')
        lines.append(f'| {page} | {row["source_lines"]} | {embedded or "—"} | {graphics or "—"} | {result} |')
    lines += [
        '',
        '## Source limitations and unresolved readings',
        '',
        '- Page 30, `pw_p030_i2.png`: the HBSA drawback line ends at “and style attributes of each”; the source screenshot cuts off the remainder. The LaTeX marks this as cropped and does not invent the missing noun.',
        '- Page 55, `pw_p055_i2.png`: the second convexity numerator extends beyond the screenshot’s right edge. The LaTeX marks the missing term as cropped.',
        '- Page 104, `pw_p104_i1.png`: the source return formulas print `(1 + 2.5%)`, while page 103 states AUD appreciation of 0.25% and the source’s results (4.4513% and 4.7332%) use 0.25%. The LaTeX preserves the printed equation.',
        '- Page 138, `pw_p138_i3.png`: the source states `(0.947797 − 0.934) × €10,000,000 = €128,940`, although the displayed inputs calculate to €137,970. The LaTeX preserves the source figure.',
        '- Page 150, `pw_p150_i1.png`: the source says daily yield volatility is 150 bps, but calculates VaR with 0.015%; the source-unit mismatch is flagged in the LaTeX.',
        '',
        'No other source text line was unreadable in the page and screenshot review. Small chart labels that are part of retained visuals are assessed in `pathway_retained_graphics.md`.',
        '',
        '## Reproducibility and validation',
        '',
        'The scoped correction scripts are in `extraction_codes/pdf/proofreading/`; `extraction_codes/rebuild.py` runs them in order after the initial extraction. The page audit is `audit_pathway.py`; its inventory and both OCR data sets are saved in `extraction_codes/pdf/ocr_data/`.',
        '',
        'XeLaTeX compiled the corrected note successfully with `xelatex -interaction=nonstopmode -halt-on-error -output-directory=/tmp/cfa_pathway_lineproof_build "extracted_files/Pathway-Portfolio Management 笔记.tex"`. Build artifacts were kept outside `extracted_files`.',
        '',
    ]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text('\n'.join(lines), encoding='utf-8')
    print(OUT, len(audit), 'pages', len(lines), 'lines')


if __name__ == '__main__':
    main()
