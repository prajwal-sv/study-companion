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



# Cut each page into overlapping pieces of about 300 words
def chunk_pages(pages, size=300, overlap=50):
    chunks = []
    for p in pages:
        words = p["text"].split()
        start = 0
        while start < len(words):
            piece = words[start:start + size]
            chunks.append({"page": p["page"], "text": " ".join(piece)})
            # Stop once this piece reached the end of the page
            if start + size >= len(words):
                break
            start += size - overlap
    return chunks