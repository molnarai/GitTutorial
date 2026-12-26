"""Combine the results of all simulation runs into one table."""
import json
from collections import defaultdict
from pathlib import Path

shares = defaultdict(list)
for path in sorted(Path("results").glob("*.json")):
    run = json.loads(path.read_text())
    shares[run["bikes"]].append(100 * run["lost"] / run["customers"])

print("| Bikes | Runs | Lost customers | Lowest | Highest |")
print("|------:|-----:|---------------:|-------:|--------:|")
for bikes, s in sorted(shares.items()):
    print(f"| {bikes} | {len(s)} | {sum(s) / len(s):.1f}% | {min(s):.1f}% | {max(s):.1f}% |")
