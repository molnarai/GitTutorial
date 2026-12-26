"""Simulate one bike station and count the customers who find no bike."""
import argparse
import json
import random
from pathlib import Path


def simulate(bikes, days, seed):
    rng = random.Random(seed)
    customers = lost = 0
    for _ in range(days):
        available, returns = bikes, []
        for minute in range(16 * 60):
            available += returns.count(minute)
            if rng.random() < 0.25:                      # a customer arrives
                customers += 1
                if available:
                    available -= 1
                    returns.append(minute + rng.randint(10, 60))
                else:
                    lost += 1
    return {"bikes": bikes, "days": days, "seed": seed,
            "customers": customers, "lost": lost}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--bikes", type=int, required=True)
    parser.add_argument("--days", type=int, default=100)
    parser.add_argument("--seed", type=int, default=1)
    args = parser.parse_args()

    result = simulate(args.bikes, args.days, args.seed)
    path = Path(f"results/bikes{args.bikes}-seed{args.seed}.json")
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(result) + "\n")
    print(result)
