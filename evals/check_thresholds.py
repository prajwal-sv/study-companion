import json
import sys

# Load the latest scores and the minimum scores
results = json.load(open("evals/results.json"))
thresholds = json.load(open("evals/thresholds.json"))

# Compare each metric with its minimum
failed = False
for name, minimum in thresholds.items():
    score = results[name]
    if score >= minimum:
        print("PASS", name, f"{score:.0%}", "(minimum", f"{minimum:.0%})")
    else:
        print("FAIL", name, f"{score:.0%}", "(minimum", f"{minimum:.0%})")
        failed = True

# Exit with an error code so CI can fail the build
if failed:
    sys.exit(1)