"""Invalid-input tests for the inference client. No AWS access needed.

The client checks readings before it calls the endpoint, so these tests use a
stand-in for the AWS runtime that fails if anything is sent to it.
Run from the repository root:  python tests/test_client_validation.py
"""
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from inference_client import FailureClient

EXAMPLE = json.loads((ROOT / "examples" / "example_readings.json").read_text())["valid"]
OUT_FILE = ROOT / "artifacts" / "client_validation_tests_local.csv"


class NoCallRuntime:
    def invoke_endpoint(self, **kwargs):
        raise AssertionError("an invalid reading was sent to the endpoint")


# (name, reading, text expected in the error message)
CASES = [
    ("missing field", {k: v for k, v in EXAMPLE.items() if k != "Torque [Nm]"}, "Missing field"),
    ("unsupported Type", {**EXAMPLE, "Type": "X"}, "Unsupported Type"),
    ("non-numeric value", {**EXAMPLE, "Rotational speed [rpm]": "fast"}, "must be a number"),
    ("infinity", {**EXAMPLE, "Torque [Nm]": float("inf")}, "must be a finite number"),
    ("infinity as text", {**EXAMPLE, "Torque [Nm]": "inf"}, "must be a finite number"),
    ("NaN", {**EXAMPLE, "Torque [Nm]": float("nan")}, "must be a finite number"),
    ("negative tool wear", {**EXAMPLE, "Tool wear [min]": -5}, "outside the possible range"),
]


def run_cases():
    client = FailureClient("not-used", NoCallRuntime(), threshold=0.5, model_version="ai4i-xgb-v1")
    results = client.predict([reading for _, reading, _ in CASES])
    return [{"case": name, "expected": "rejected", "actual": r["status"],
             "sent_to_endpoint": r["sent_to_endpoint"], "message": r["error"]}
            for (name, _, _), r in zip(CASES, results)]


def test_invalid_readings_are_rejected_before_the_endpoint():
    for (name, _, message), row in zip(CASES, run_cases()):
        assert row["actual"] == "rejected", name
        assert not row["sent_to_endpoint"], name
        assert message in row["message"], name


if __name__ == "__main__":
    test_invalid_readings_are_rejected_before_the_endpoint()
    rows = run_cases()
    with OUT_FILE.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    for row in rows:
        print(f"{row['case']:20s} {row['actual']}  {row['message']}")
    print(f"{len(rows)}/{len(rows)} invalid readings rejected, none sent to the endpoint")
