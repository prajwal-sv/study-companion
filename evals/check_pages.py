import json

from pypdf import PdfReader

# Load the questions and open the Random Forest PDF
questions = json.load(open("evals/dataset.json", encoding="utf-8"))
reader = PdfReader("evals/docs/Random_Forest_Lesson.pdf")

# For each question, print the first 300 characters of the page it points to
for q in questions:
    text = reader.pages[q["page"] - 1].extract_text() or ""
    print("QUESTION:", q["question"])
    print("PAGE", q["page"], ":", " ".join(text.split())[:300])
    print()