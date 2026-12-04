import json
from pathlib import Path


# Load the questions, but keep only those whose PDF exists in evals/docs
def load_questions():
    with open("evals/dataset.json", encoding="utf-8") as f:
        questions = json.load(f)
    return [q for q in questions if Path("evals/docs", q["file"]).exists()]