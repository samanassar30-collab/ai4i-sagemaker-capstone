"""Inference client for the deployed AI4I 2020 failure classifier.

The client checks each reading before anything is sent to the cloud, turns
valid readings into the CSV format the SageMaker XGBoost container expects
(six columns in FEATURE_ORDER, no header, no label), calls the real-time
endpoint and returns a readable result with the model version.

Invalid readings are rejected locally with a clear message and the endpoint
is never called for them.
"""
from __future__ import annotations

import re
import time

from preprocess import FEATURE_ORDER, validate_record

# Physical limits: values outside these cannot be real machine readings.
# They are deliberately wide; the training range check below is stricter
# but only produces a warning.
PHYSICAL_LIMITS = {
    "Air temperature [K]": (200.0, 400.0),
    "Process temperature [K]": (200.0, 400.0),
    "Rotational speed [rpm]": (1.0, 10000.0),
    "Torque [Nm]": (0.0, 200.0),
    "Tool wear [min]": (0.0, 1000.0),
}


def check_record(record: dict, train_ranges: dict | None = None) -> tuple[list[float], list[str]]:
    """Validate one raw reading.

    Returns (feature vector in model order, warnings). Raises ValueError with a
    readable message when the reading must be rejected.
    """
    if not isinstance(record, dict):
        raise ValueError("A reading must be a dictionary of field name -> value")
    unknown = [k for k in record if k not in FEATURE_ORDER]
    if unknown:
        raise ValueError(f"Unknown field(s): {', '.join(map(str, unknown))}")
    features = validate_record(record)  # missing fields, Type, numbers, NaN/inf
    warnings = []
    for name, value in zip(FEATURE_ORDER[1:], features[1:]):
        low, high = PHYSICAL_LIMITS[name]
        if not low <= value <= high:
            raise ValueError(f"{name} = {value:g} is outside the possible range {low:g} to {high:g}")
        if train_ranges and name in train_ranges:
            lo, hi = train_ranges[name]["min"], train_ranges[name]["max"]
            if not lo <= value <= hi:
                warnings.append(f"{name} = {value:g} is outside the training range {lo:g} to {hi:g}")
    return features, warnings


def to_csv(rows) -> str:
    """Rows of numbers -> CSV text with no header (one line per row)."""
    return "\n".join(",".join(repr(float(v)) for v in row) for row in rows)


def parse_scores(body: str) -> list[float]:
    """The XGBoost container answers with scores separated by commas or new lines."""
    return [float(x) for x in re.split(r"[,\s]+", body.strip()) if x]


class FailureClient:
    def __init__(self, endpoint_name: str, runtime, threshold: float, model_version: str,
                 train_ranges: dict | None = None):
        self.endpoint_name = endpoint_name
        self.runtime = runtime  # boto3.client("sagemaker-runtime")
        self.threshold = threshold
        self.model_version = model_version
        self.train_ranges = train_ranges

    def invoke_csv(self, csv_text: str) -> tuple[list[float], float]:
        """Send CSV rows to the endpoint. Returns (scores, round-trip milliseconds)."""
        start = time.perf_counter()
        response = self.runtime.invoke_endpoint(
            EndpointName=self.endpoint_name, ContentType="text/csv", Accept="text/csv",
            Body=csv_text.encode("utf-8"))
        body = response["Body"].read().decode("utf-8")
        ms = (time.perf_counter() - start) * 1000
        return parse_scores(body), ms

    def score_rows(self, rows, batch_size: int = 250) -> list[float]:
        """Score many already-encoded rows (used for the full test set)."""
        rows = list(rows)
        scores = []
        for i in range(0, len(rows), batch_size):
            part, _ = self.invoke_csv(to_csv(rows[i:i + batch_size]))
            scores.extend(part)
        if len(scores) != len(rows):
            raise RuntimeError(f"Sent {len(rows)} rows but received {len(scores)} scores")
        return scores

    def predict(self, records: list[dict]) -> list[dict]:
        """Validate readings, send the valid ones in one request, return one result each."""
        results, valid_rows, valid_idx = [], [], []
        for i, record in enumerate(records):
            try:
                features, warnings = check_record(record, self.train_ranges)
            except ValueError as err:
                results.append({"status": "rejected", "error": str(err), "sent_to_endpoint": False})
                continue
            results.append({"status": "ok", "warnings": warnings, "sent_to_endpoint": True})
            valid_rows.append(features)
            valid_idx.append(i)
        if valid_rows:
            scores, ms = self.invoke_csv(to_csv(valid_rows))
            if len(scores) != len(valid_rows):
                raise RuntimeError(f"Sent {len(valid_rows)} rows but received {len(scores)} scores")
            for i, score in zip(valid_idx, scores):
                pred = int(score >= self.threshold)
                results[i].update({
                    "prediction": pred,
                    "meaning": "failure" if pred else "no failure",
                    "score": round(score, 6),
                    "model_version": self.model_version,
                    "request_ms": round(ms, 1),
                })
        return results
