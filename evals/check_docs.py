# Print page count and text length for every PDF in evals/docs
from pathlib import Path

from pypdf import PdfReader

for path in sorted(Path("evals/docs").glob("*.pdf")):
    reader = PdfReader(path)
    chars = [len(page.extract_text() or "") for page in reader.pages]
    empty = chars.count(0)
    print(path.name, "-", len(chars), "pages,", sum(chars), "characters,", empty, "empty pages")