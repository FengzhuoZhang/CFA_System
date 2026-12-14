"""Compile the extracted 2026 mock exam LaTeX files to PDF.

Run from the project root with ``python3 extraction_codes/pdf/compile_2026_mock_pdfs.py``.
Intermediate TeX files are kept in a temporary directory. Each final PDF is
written beside its corresponding LaTeX source in ``extracted_files``.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile


ROOT = Path(__file__).resolve().parents[2]
EXAMS = ROOT / "extracted_files" / "2026_mock_exam"
REPORT = ROOT / "extraction_codes" / "qa" / "2026_pdf_compile_report.json"
LEGACY_STEMS = (
    "2026_mock_pp11", "2026_mock_pp12", "2026_mock_pp21", "2026_mock_pp22",
    *(f"2026_pp_{number:02d}" for number in range(1, 7)),
)


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    sources = sorted(EXAMS.glob("*.tex"))
    if len(sources) != 10:
        raise ValueError(f"Expected 10 2026 exam LaTeX files, found {len(sources)}")
    records = []
    with tempfile.TemporaryDirectory(prefix="cfa_2026_pdf_") as temp:
        build = Path(temp)
        for tex in sources:
            result = subprocess.run(
                ["xelatex", "-interaction=nonstopmode", "-halt-on-error",
                 "-file-line-error", "-output-directory", str(build), str(tex)],
                cwd=EXAMS, text=True, capture_output=True,
            )
            pdf = build / f"{tex.stem}.pdf"
            if result.returncode or not pdf.is_file():
                raise RuntimeError(
                    f"XeLaTeX failed for {tex.name}:\n"
                    + (result.stdout + result.stderr)[-4000:]
                )
            info = subprocess.run(["pdfinfo", str(pdf)], text=True,
                                  capture_output=True, check=True)
            match = re.search(r"(?m)^Pages:\s*(\d+)\s*$", info.stdout)
            if not match or int(match.group(1)) < 1:
                raise ValueError(f"No readable pages in {pdf.name}")
            target = tex.with_suffix(".pdf")
            temporary_target = target.with_suffix(".pdf.tmp")
            shutil.copyfile(pdf, temporary_target)
            temporary_target.replace(target)
            records.append({
                "tex": str(tex.relative_to(ROOT)),
                "pdf": str(target.relative_to(ROOT)),
                "pages": int(match.group(1)),
                "tex_sha256": digest(tex),
                "pdf_sha256": digest(target),
            })
            print(f"{tex.name}: {match.group(1)} pages")
    REPORT.write_text(json.dumps(records, ensure_ascii=False, indent=2) + "\n",
                      encoding="utf-8")
    expected_names = {Path(record["pdf"]).name for record in records}
    for legacy_stem in LEGACY_STEMS:
        legacy_pdf = EXAMS / f"{legacy_stem}.pdf"
        if legacy_pdf.name not in expected_names and legacy_pdf.exists():
            legacy_pdf.unlink()
    print(f"Compiled {len(records)} PDFs; report: {REPORT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
