"""Check the source-to-LaTeX mapping and image references after a rebuild."""

from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[2]
ORIGINAL = ROOT / "original_files"
EXTRACTED = ROOT / "extracted_files"


def main() -> None:
    originals = sorted(path for path in ORIGINAL.iterdir() if path.suffix.lower() in {".pdf", ".docx"})
    tex_files = sorted(EXTRACTED.glob("*.tex"))
    expected = {f"{path.stem}.tex" for path in originals}
    actual = {path.name for path in tex_files}
    if actual != expected:
        raise AssertionError(f"Missing: {expected - actual}; unexpected: {actual - expected}")

    references = []
    for tex in tex_files:
        content = tex.read_text(encoding="utf-8")
        if "processed_files/" in content or "/tmp/cfa_docx_conversion/" in content:
            raise AssertionError(f"Stale path in {tex.name}")
        body = content.split(r"\begin{document}", 1)[-1]
        for match in re.finditer(r"\\includegraphics(?:\[[^]]*\])?\{([^}]+)\}", body):
            reference = match.group(1)
            target = (tex.parent / reference).resolve()
            if not target.is_file():
                target = (EXTRACTED / "pictures" / reference).resolve()
            if not target.is_file():
                raise AssertionError(f"Broken image reference in {tex.name}: {reference}")
            references.append(target)

    pictures = {path.resolve() for path in (EXTRACTED / "pictures").iterdir() if path.is_file()}
    referenced = set(references)
    if pictures != referenced:
        raise AssertionError(f"Unreferenced images: {pictures - referenced}; outside pictures: {referenced - pictures}")
    print(f"{len(originals)} originals → {len(tex_files)} LaTeX files")
    print(f"{len(references)} image references → {len(pictures)} existing pictures")


if __name__ == "__main__":
    main()
