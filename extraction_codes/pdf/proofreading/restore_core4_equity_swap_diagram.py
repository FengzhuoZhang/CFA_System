"""Retain the equity-swap cash-flow diagram on Core 4 source page 31.

The original image contains a circle and opposing arrows as well as text.
The text has already been transcribed into editable LaTeX; this pass restores
the actual diagram beneath that transcription. It is idempotent and runs after
the Core 4 image extraction and proofreading passes.
"""

from pathlib import Path
import shutil


ROOT = Path(__file__).resolve().parents[3]
SOURCE = Path("/tmp/c4_images/c4_p031_i2.png")
PICTURE = ROOT / "extracted_files/pictures/c4_p031_i2.png"
TARGET = ROOT / "extracted_files/Core 4 Derivatives and Risk Management 笔记.tex"
ANCHOR = r"\noindent 互换现金流示意：支付5\%，收取股票收益。\par" + "\n"
FIGURE = (r"\begin{center}\includegraphics[width=\linewidth,height=.28\textheight,"
          r"keepaspectratio]{c4_p031_i2.png}\end{center}" + "\n")


def main() -> None:
    if not SOURCE.exists():
        raise FileNotFoundError(f"Extract Core 4 images first: {SOURCE}")
    PICTURE.parent.mkdir(parents=True, exist_ok=True)
    if not PICTURE.exists() or PICTURE.read_bytes() != SOURCE.read_bytes():
        shutil.copyfile(SOURCE, PICTURE)
    content = TARGET.read_text(encoding="utf-8")
    if FIGURE in content:
        return
    if content.count(ANCHOR) != 1:
        raise RuntimeError("Core 4 equity-swap paragraph missing or duplicated")
    TARGET.write_text(content.replace(ANCHOR, ANCHOR + FIGURE, 1), encoding="utf-8")


if __name__ == "__main__":
    main()
