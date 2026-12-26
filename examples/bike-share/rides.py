"""Summary of bike rides."""
import csv
import sys


def average_minutes(rides):
    """Average duration of the rides in minutes."""
    return sum(ride["minutes"] for ride in rides) / len(rides)


def read_rides(path):
    with open(path, newline="") as file:
        return [{"station": row["station"], "minutes": float(row["minutes"])}
                for row in csv.DictReader(file)]


if __name__ == "__main__":
    rides = read_rides(sys.argv[1])
    print(f"{len(rides)} rides, {average_minutes(rides):.1f} minutes on average")
