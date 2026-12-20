"""Shared preprocessing for the AI4I 2020 capstone.

The same functions are used for training data, validation/test data and the
inference client, so features are always built in the same order and way.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import pandas as pd

# Raw input fields in the order the model expects them, with units.
RAW_FEATURES = [
    ("Type", "category L/M/H"),
    ("Air temperature [K]", "kelvin"),
    ("Process temperature [K]", "kelvin"),
    ("Rotational speed [rpm]", "rpm"),
    ("Torque [Nm]", "newton metres"),
    ("Tool wear [min]", "minutes"),
]
FEATURE_ORDER = [name for name, _ in RAW_FEATURES]
NUMERIC_FEATURES = FEATURE_ORDER[1:]
TARGET = "Machine failure"
ID_COLUMN = "UDI"
DROP_COLUMNS = ["UDI", "Product ID", "TWF", "HDF", "PWF", "OSF", "RNF"]

# Type is the product quality variant (low / medium / high), so an ordinal
# code keeps the order and stays a single column. This mapping is fixed,
# not learned from data.
TYPE_MAP = {"L": 0, "M": 1, "H": 2}


def load_raw(path: str | Path) -> pd.DataFrame:
    """Read ai4i2020.csv. The file starts with a UTF-8 byte order mark."""
    return pd.read_csv(path, encoding="utf-8-sig")


def transform(df: pd.DataFrame) -> pd.DataFrame:
    """Turn raw input columns into model features in FEATURE_ORDER."""
    out = df[FEATURE_ORDER].copy()
    out["Type"] = out["Type"].map(TYPE_MAP)
    if out["Type"].isna().any():
        raise ValueError("Unsupported Type value; expected one of L, M, H")
    return out.astype(float)


def validate_record(record: dict) -> list[float]:
    """Check one raw reading and return its feature vector in model order.

    Raises ValueError with a readable message for a missing field, an
    unsupported Type, a non-numeric value or a non-finite value.
    """
    missing = [f for f in FEATURE_ORDER if f not in record or record[f] in (None, "")]
    if missing:
        raise ValueError(f"Missing field(s): {', '.join(missing)}")
    type_value = str(record["Type"]).strip().upper()
    if type_value not in TYPE_MAP:
        raise ValueError(f"Unsupported Type {record['Type']!r}; expected L, M or H")
    values = [float(TYPE_MAP[type_value])]
    for name in NUMERIC_FEATURES:
        raw = record[name]
        if isinstance(raw, bool):
            raise ValueError(f"{name} must be a number, got {raw!r}")
        try:
            value = float(raw)
        except (TypeError, ValueError):
            raise ValueError(f"{name} must be a number, got {raw!r}") from None
        if not math.isfinite(value):
            raise ValueError(f"{name} must be a finite number, got {raw!r}")
        values.append(value)
    return values


def save_settings(settings: dict, path: str | Path) -> None:
    Path(path).write_text(json.dumps(settings, indent=2))


def load_settings(path: str | Path) -> dict:
    return json.loads(Path(path).read_text())
