"""Render the page regions listed in the 2026 scanned-table audit inventory.

Run with the extraction environment's Python, for example:

    python extraction_codes/qa/render_2026_table_crops.py 2026_pp_01 4 7

The temporary JPEG crops are written to /tmp/cfa_2026_table_audit. Page
numbers are one-based, matching the source PDF and audit JSON.
"""

from __future__ import annotations

import json
from pathlib import Path
import shutil
import subprocess
import sys

from PIL import Image


ROOT = Path(__file__).resolve().parents[2]
INVENTORY = ROOT / "extraction_codes" / "qa" / "2026_mock_table_audit.json"
OUTPUT = Path("/tmp/cfa_2026_table_audit")
POPPLER = shutil.which("pdftoppm") or str(
    Path.home() / ".cache/codex-runtimes/codex-primary-runtime/dependencies/native/poppler/poppler/bin/pdftoppm"
)


def render(record: dict) -> Path:
    OUTPUT.mkdir(parents=True, exist_ok=True)
    prefix = OUTPUT / f"{record['bank_id']}-p{record['page']:03d}"
    full = prefix.with_name(prefix.name + "-full.jpg")
    crop = prefix.with_suffix(".jpg")
    if not full.exists():
        subprocess.run([
            POPPLER, "-f", str(record["page"]), "-l", str(record["page"]),
            "-r", "180", "-jpeg", "-jpegopt", "quality=88", "-singlefile",
            str(ROOT / record["source_pdf"]), str(prefix.with_name(prefix.name + "-full")),
        ], check=True, stdout=subprocess.DEVNULL)
    with Image.open(full) as image:
        width, height = image.size
        ys = [float(row["y"]) for row in record["candidate_rows"]]
        if not ys:
            bounds = (0, 0, width, height)
        else:
            top = max(0, round((1 - max(ys)) * height) - 125)
            bottom = min(height, round((1 - min(ys)) * height) + 220)
            if bottom - top < 430:
                extra = (430 - (bottom - top)) // 2
                top, bottom = max(0, top - extra), min(height, bottom + extra)
            bounds = (0, top, width, bottom)
        image.crop(bounds).save(crop, quality=90)
    return crop


def main() -> None:
    bank = sys.argv[1]
    pages = {int(page) for page in sys.argv[2:]}
    records = json.loads(INVENTORY.read_text(encoding="utf-8"))
    for record in records:
        if record["bank_id"] != bank or (pages and record["page"] not in pages):
            continue
        path = render(record)
        rows = [row["cells"] for row in record["candidate_rows"]]
        print(f"{bank} page {record['page']} -> {path} | OCR rows: {rows}")


if __name__ == "__main__":
    main()
