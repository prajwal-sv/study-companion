from pathlib import Path

from pypdf import PdfReader

Path("evals/text").mkdir(exist_ok=True)

for path in sorted(Path("evals/docs").glob("*.pdf")):
    reader = PdfReader(path)
    lines = []
    for number, page in enumerate(reader.pages, start=1):
        lines.append(f"===== PAGE {number} =====")
        lines.append((page.extract_text() or "").strip())
    Path("evals/text", path.stem + ".txt").write_text("\n".join(lines), encoding="utf-8")
    print("wrote", path.stem + ".txt")