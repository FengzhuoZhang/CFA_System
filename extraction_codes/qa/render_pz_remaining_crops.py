"""Render source table regions for the remaining PZ line-by-line audit.

Intermediate JPEGs are written under /tmp; only transcription records are
kept in the project. Each crop uses the embedded scanned page image.
"""

from __future__ import annotations

from io import BytesIO
import json
from pathlib import Path

from PIL import Image
from pypdf import PdfReader

from extraction_codes.pdf.extract_pz_exams import line_rows, merged_cache, table_at


ROOT = Path(__file__).resolve().parents[2]
INVENTORY = ROOT / "extraction_codes/qa/pz_remaining_table_candidates.json"
DESTINATION = Path("/tmp/cfa_pz_remaining_audit")


def main() -> None:
    records = json.loads(INVENTORY.read_text(encoding="utf-8"))
    for pdf_name in sorted({entry["source_pdf"] for entry in records}):
        pdf = ROOT / pdf_name
        page_entries = {entry["page"]: entry for entry in records
                        if entry["source_pdf"] == pdf_name}
        if not any(entry["bank_title"] in {
            "Asset allocation", "Alternative-Core", "CME-Core"
        } for entry in page_entries.values()):
            continue
        cache = merged_cache(pdf)
        reader = PdfReader(pdf)
        for page_number, entry in page_entries.items():
            rows = line_rows(cache[page_number - 1])
            spans = []
            index = 0
            while index < len(rows):
                end = table_at(rows, index)
                if end > index:
                    spans.append(rows[index:end])
                    index = end
                else:
                    index += 1
            if any(block["table_index"] > len(spans) for block in entry["blocks"]):
                raise ValueError(f"Table index out of range {pdf.name} page {page_number}")
            image = max(reader.pages[page_number - 1].images,
                        key=lambda value: len(value.data))
            scan = Image.open(BytesIO(image.data)).convert("RGB")
            width, height = scan.size
            for block in entry["blocks"]:
                span = spans[block["table_index"] - 1]
                lines = [line for row in span for line in row]
                top = min(1 - line["y"] - line["h"] for line in lines)
                bottom = max(1 - line["y"] for line in lines)
                # OCR may miss complete rows, so keep a generous source band
                # around the detected run for the visual comparison.
                pad = 450
                box = (max(0, round(width * .08)),
                       max(0, round(top * height) - pad),
                       min(width, round(width * .94)),
                       min(height, round(bottom * height) + pad))
                crop = scan.crop(box)
                name = f"{entry['bank_title'].replace(' ', '_')}-p{page_number:03d}-t{block['table_index']}.jpg"
                DESTINATION.mkdir(parents=True, exist_ok=True)
                crop.save(DESTINATION / name, quality=90)
                print(f"{name}: {crop.width}x{crop.height}")


if __name__ == "__main__":
    main()
