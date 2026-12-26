"""Train a model that predicts the rentals of one hour, and measure its error."""
import csv
import hashlib
import json
import subprocess
from pathlib import Path

import joblib
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error
from sklearn.model_selection import train_test_split

DATA = Path("data/demand.csv")
params = json.loads(Path("params.json").read_text())

with DATA.open(newline="") as file:
    rows = list(csv.DictReader(file))
X = [[int(r["hour"]), int(r["weekend"]), float(r["temperature"])] for r in rows]
y = [int(r["rentals"]) for r in rows]
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=params["test_share"], random_state=params["seed"])

model = RandomForestRegressor(
    n_estimators=params["trees"], max_depth=params["max_depth"],
    random_state=params["seed"]).fit(X_train, y_train)
baseline = DummyRegressor().fit(X_train, y_train)      # always predicts the average

commit = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True)
metrics = {
    "error": round(mean_absolute_error(y_test, model.predict(X_test)), 2),
    "baseline_error": round(mean_absolute_error(y_test, baseline.predict(X_test)), 2),
    "commit": commit.stdout.strip() or None,
    "data_sha256": hashlib.sha256(DATA.read_bytes()).hexdigest(),
    "params": params,
}
Path("model").mkdir(exist_ok=True)
joblib.dump(model, "model/model.joblib")
Path("model/metrics.json").write_text(json.dumps(metrics, indent=2) + "\n")
print(f"error {metrics['error']}, baseline {metrics['baseline_error']}")
