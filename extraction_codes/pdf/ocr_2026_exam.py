"""Render and OCR every scanned 2026 exam PDF into page-level JSONL records.

Run from the project root with the bundled Python after macOS Vision permission
has been granted. The companion Swift program does bilingual OCR; this wrapper
keeps source PDF paths and page numbers rather than temporary image names.

    python3 extraction_codes/pdf/ocr_2026_exam.py [--only KEY] [--force]
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile


ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "original_files" / "2026_mock_exam"
OUTPUT = ROOT / "extraction_codes" / "pdf" / "ocr_data" / "2026_mock_exam"
SWIFT = Path(__file__).with_name("ocr_2026_vision.swift")
POPPLER = Path("/Users/fengzz/.cache/codex-runtimes/codex-primary-runtime/dependencies/native/poppler/poppler/bin")

FILES = {
    **{f"mock_q_{code}": SOURCE / "付费mock" / "mock题" / f"{number}-2026mock_pm_{code}题.pdf"
       for number, code in ((1, "pp11"), (2, "pp12"), (3, "pp21"), (4, "pp22"))},
    **{f"mock_a_{code}": SOURCE / "付费mock" / "mock答案" / f"2026mock_pm_{code}.pdf"
       for code in ("pp11", "pp12", "pp21", "pp22")},
    **{f"pp_{number:02d}": next((SOURCE / "付费pp").glob(f"{number}*pp.pdf"))
       for number in range(1, 7)},
}


def page_count(pdf: Path) -> int:
    result = subprocess.run([str(POPPLER / "pdfinfo"), str(pdf)],
                            text=True, capture_output=True, check=True)
    match = re.search(r"^Pages:\s+(\d+)$", result.stdout, re.M)
    if not match:
        raise ValueError(f"No page count in pdfinfo output for {pdf}")
    return int(match.group(1))


def compile_ocr(executable: Path, work: Path) -> None:
    cache = work / "swift-cache"
    cache.mkdir()
    environment = dict(os.environ, CLANG_MODULE_CACHE_PATH=str(cache),
                       SWIFT_MODULECACHE_PATH=str(cache))
    subprocess.run(["swiftc", str(SWIFT), "-o", str(executable)],
                   env=environment, check=True)


def extract_one(key: str, pdf: Path, executable: Path, work: Path) -> None:
    count = page_count(pdf)
    prefix = work / key
    subprocess.run([str(POPPLER / "pdftoppm"), "-scale-to", "1800", "-png",
                    str(pdf), str(prefix)], check=True, stderr=subprocess.DEVNULL)
    images = sorted(work.glob(f"{key}-*.png"),
                    key=lambda path: int(path.stem.rsplit("-", 1)[1]))
    if len(images) != count:
        raise ValueError(f"{key}: rendered {len(images)} images, expected {count}")
    result = subprocess.run([str(executable), *(str(path) for path in images)],
                            text=True, capture_output=True, check=True)
    records = [json.loads(line) for line in result.stdout.splitlines() if line.strip()]
    if len(records) != count:
        raise ValueError(f"{key}: OCR returned {len(records)} pages, expected {count}")
    output = OUTPUT / f"{key}.jsonl"
    relative = str(pdf.relative_to(ROOT))
    with output.open("w", encoding="utf-8") as stream:
        for page, record in enumerate(records, 1):
            record.pop("file", None)
            record.update({"source_pdf": relative, "page": page})
            stream.write(json.dumps(record, ensure_ascii=False) + "\n")
    total_lines = sum(len(record["lines"]) for record in records)
    low_confidence = sum(line["confidence"] < .5 for record in records
                         for line in record["lines"])
    print(f"{key}: {count} pages, {total_lines} lines, {low_confidence} low-confidence lines", flush=True)
    for image in images:
        image.unlink()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--only", choices=FILES)
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()
    OUTPUT.mkdir(parents=True, exist_ok=True)
    selected = {args.only: FILES[args.only]} if args.only else FILES
    with tempfile.TemporaryDirectory(prefix="cfa2026_ocr_", dir="/private/tmp") as temporary:
        work = Path(temporary)
        executable = work / "vision-ocr"
        compile_ocr(executable, work)
        for key, pdf in selected.items():
            output = OUTPUT / f"{key}.jsonl"
            if output.exists() and not args.force:
                records = sum(1 for _ in output.open(encoding="utf-8"))
                if records == page_count(pdf):
                    print(f"{key}: existing {records} page OCR records", flush=True)
                    continue
            extract_one(key, pdf, executable, work)


if __name__ == "__main__":
    main()
