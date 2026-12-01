# The business logic lives here; routes call these functions
from pypdf import PdfReader 

from pypdf import PdfReader


# Read a PDF and return a list like [{"page": 1, "text": "..."}, ...]
def read_pdf(path):
    reader = PdfReader(path)
    pages = []
    for number, page in enumerate(reader.pages, start=1):
        text = (page.extract_text() or "").strip()
        # Skip pages with no text (for example scanned images)
        if text:
            pages.append({"page": number, "text": text})
    return pages