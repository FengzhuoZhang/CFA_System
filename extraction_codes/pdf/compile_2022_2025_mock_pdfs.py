"""Compile every paired 2022–2025 mock LaTeX file to a neighboring PDF.

XeLaTeX runs twice so the table of contents has page numbers. Auxiliary files
stay in temporary directories; the source TeX files are read only.
"""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
import shutil
import subprocess
import tempfile


ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "extracted_files" / "2022_2025_mock_exam"


def compile_one(tex: Path) -> tuple[str, int]:
    with tempfile.TemporaryDirectory(prefix="cfa-mock-pdf-") as tmp:
        output = Path(tmp)
        command = [
            "xelatex", "-interaction=nonstopmode", "-halt-on-error",
            f"-output-directory={output}", str(tex),
        ]
        for pass_number in (1, 2):
            result = subprocess.run(
                command, cwd=SOURCE, capture_output=True, text=True,
            )
            if result.returncode:
                log = (output / f"{tex.stem}.log")
                detail = log.read_text(errors="replace")[-3000:] if log.exists() else result.stdout[-3000:]
                raise RuntimeError(f"{tex.name}: XeLaTeX pass {pass_number} failed\n{detail}")
        pdf = output / f"{tex.stem}.pdf"
        if not pdf.is_file() or pdf.stat().st_size == 0:
            raise RuntimeError(f"{tex.name}: no PDF produced")
        destination = tex.with_suffix(".pdf")
        shutil.copy2(pdf, destination)
        return destination.name, destination.stat().st_size


def main() -> None:
    tex_files = sorted(SOURCE.glob("*.tex"))
    if len(tex_files) != 24:
        raise RuntimeError(f"Expected 24 paired sources; found {len(tex_files)}")
    with ThreadPoolExecutor(max_workers=4) as pool:
        futures = {pool.submit(compile_one, tex): tex for tex in tex_files}
        for future in as_completed(futures):
            name, size = future.result()
            print(f"{name}: {size:,} bytes", flush=True)
    print(f"Compiled {len(tex_files)} PDFs in {SOURCE.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
