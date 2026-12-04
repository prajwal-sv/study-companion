import json
import math

from backend.core.llm_gateway.embeddings import embed_texts
from backend.features.library.service import chunk_pages, read_pdf
from evals.load_questions import load_questions

# Chunk sizes (in words) to compare, and how many chunks to look at per question
SIZES = [150, 300]
K = 4

# Load the questions and the names of the PDFs they use
questions = load_questions()
files = {q["file"] for q in questions}

# Turn the questions into vectors once (they do not depend on chunk size)
question_vectors = embed_texts([q["question"] for q in questions])


# Cosine similarity: a bigger number means more similar
def similarity(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    return dot / (math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(y * y for y in b)))


results = {}
for size in SIZES:
    # Cut every eval PDF into chunks of this size, remembering file and page
    chunks = []
    for name in files:
        pages = read_pdf("evals/docs/" + name)
        for c in chunk_pages(pages, size=size, overlap=size // 6):
            chunks.append({"file": name, "page": c["page"], "text": c["text"]})
    vectors = embed_texts([c["text"] for c in chunks])

    # For each question, find the K most similar chunks and check for a hit
    hits = 0
    for i in range(len(questions)):
        scores = []
        for j in range(len(chunks)):
            scores.append((similarity(question_vectors[i], vectors[j]), j))
        scores.sort(reverse=True)
        hit = False
        for score, j in scores[:K]:
            if chunks[j]["file"] == questions[i]["file"] and chunks[j]["page"] == questions[i]["page"]:
                hit = True
        if hit:
            hits += 1

    rate = hits / len(questions)
    results[str(size)] = rate
    print(f"Chunk size {size}: {hits}/{len(questions)} = {rate:.0%} ({len(chunks)} chunks)")

# Save the comparison for the README
json.dump(results, open("evals/chunk_comparison.json", "w"), indent=2)