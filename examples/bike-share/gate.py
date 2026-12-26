"""Fail the pipeline if the new model is not good enough."""
import json
import sys
from pathlib import Path

metrics = json.loads(Path("model/metrics.json").read_text())
limit = metrics["params"]["max_error"]
print(f"error {metrics['error']}, limit {limit}, baseline {metrics['baseline_error']}")
if metrics["error"] > limit or metrics["error"] >= metrics["baseline_error"]:
    sys.exit("The model is not good enough.")
print("The model passes.")
