"""Compile the current PZ exam LaTeX files into matching PDF filenames.

Run from the project root after ``extract_pz_exams.py --build``.  Build logs and
auxiliary files stay in a temporary directory; only finished PDFs are copied
beside their TeX sources.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile


ROOT = Path(__file__).resolve().parents[2]
FOLDER = ROOT / "extracted_files" / "PZ_exam"
REPORT = ROOT / "extraction_codes" / "qa" / "pz_exam_pdf_compile_report.json"


def compile_one(source: Path, index: int, temporary: Path) -> dict:
    job = f"pz_{index:02d}"
    build = temporary / job
    build.mkdir()
    command = ["xelatex", "-interaction=nonstopmode", "-halt-on-error",
               "-file-line-error", "-output-directory", str(build),
               "-jobname", job, str(source)]
    for pass_number in (1, 2):
        run = subprocess.run(command, cwd=ROOT, text=True,
                             stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        if run.returncode:
            raise RuntimeError(f"{source.name} pass {pass_number} failed:\n"
                               + run.stdout[-3500:])
    built = build / (job + ".pdf")
    if not built.is_file() or built.stat().st_size < 1000:
        raise RuntimeError(f"Missing or empty compiled PDF for {source.name}")
    destination = source.with_suffix(".pdf")
    shutil.copy2(built, destination)
    info = subprocess.run(["pdfinfo", str(destination)], capture_output=True,
                          text=True, check=True).stdout
    match = re.search(r"^Pages:\s*(\d+)", info, re.M)
    if match is None or int(match.group(1)) <= 0:
        raise RuntimeError(f"Invalid page count in {destination.name}")
    return {"tex": str(source.relative_to(ROOT)),
            "pdf": str(destination.relative_to(ROOT)),
            "pages": int(match.group(1)), "bytes": destination.stat().st_size}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--filter", default="", help="Compile matching source stems only")
    args = parser.parse_args()
    sources = sorted(source for source in FOLDER.glob("*.tex")
                     if args.filter in source.name)
    if not sources:
        raise ValueError(f"No PZ TeX files matched {args.filter!r}")
    if not args.filter and len(sources) != 14:
        raise ValueError(f"Expected 14 PZ TeX files, found {len(sources)}")
    with tempfile.TemporaryDirectory(prefix="cfa_pz_pdf_") as directory:
        report = [compile_one(source, index, Path(directory))
                  for index, source in enumerate(sources, 1)]
    for entry in report:
        print(f"{Path(entry['pdf']).name}: {entry['pages']} pages")
    if args.filter and REPORT.exists():
        previous = {entry["tex"]: entry for entry in json.loads(REPORT.read_text())}
        previous.update({entry["tex"]: entry for entry in report})
        report = [previous[key] for key in sorted(previous)]
    if not args.filter or REPORT.exists():
        REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n",
                          encoding="utf-8")
        print(f"Wrote {REPORT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
