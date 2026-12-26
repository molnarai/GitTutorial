"""Write data/demand.csv: invented rentals per hour. Run once; the file is in Git."""
import csv
import math
import random

rng = random.Random(8160)
with open("data/demand.csv", "w", newline="") as file:
    out = csv.writer(file, lineterminator="\n")
    out.writerow(["hour", "weekend", "temperature", "rentals"])
    for _ in range(800):
        hour, weekend = rng.randint(6, 21), int(rng.random() < 2 / 7)
        temperature = round(rng.gauss(18, 8), 1)
        rush = 25 * math.exp(-min(abs(hour - 8), abs(hour - 17)) ** 2 / 4)
        midday = 22 * math.exp(-((hour - 14) ** 2) / 18)
        base = (midday if weekend else rush) + 8
        warm = max(0.2, 1 - abs(temperature - 23) / 30)
        out.writerow([hour, weekend, temperature, max(0, round(base * warm + rng.gauss(0, 3)))])
