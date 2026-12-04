import json
from pathlib import Path

# Load the latest scores and the minimum scores
results = json.load(open("evals/results.json"))
thresholds = json.load(open("evals/thresholds.json"))

# Build the markdown table
lines = ["| Metric | Score | Minimum |", "|---|---|---|"]
for name, minimum in thresholds.items():
    lines.append(f"| {name} | {results[name]:.0%} | {minimum:.0%} |")

# Add the chunk-size comparison table if the file exists
comparison = Path("evals/chunk_comparison.json")
if comparison.exists():
    lines += ["", "### Chunk size comparison", "", "| Chunk size (words) | Hit rate |", "|---|---|"]
    for size, rate in json.load(open(comparison)).items():
        lines.append(f"| {size} | {rate:.0%} |")
block = "<!-- EVAL-START -->\n## Eval results\n\n" + "\n".join(lines) + "\n<!-- EVAL-END -->"

# Read the README (or start a new one)
path = Path("README.md")
text = path.read_text(encoding="utf-8") if path.exists() else "# AI Study Companion\n"

# Replace the old block if it exists, otherwise add it at the end
if "<!-- EVAL-START -->" in text and "<!-- EVAL-END -->" in text:
    before = text.split("<!-- EVAL-START -->")[0]
    after = text.split("<!-- EVAL-END -->")[1]
    text = before + block + after
else:
    text = text.rstrip() + "\n\n" + block + "\n"

# Save the README
path.write_text(text, encoding="utf-8")
print("README.md updated")