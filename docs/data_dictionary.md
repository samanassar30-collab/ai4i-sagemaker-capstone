# Data dictionary

Source: UCI AI4I 2020 Predictive Maintenance Dataset, DOI 10.24432/C5HS5C, CC BY 4.0.
File `data/raw/ai4i2020.csv`, SHA-256 `dc6630cd9b1f0f853922fad78a1b6436570d3f1ec863f1dd5c4340ac56bc8a8e`, 10,000 rows (file starts with a UTF-8 BOM).

| Column | Unit / values | Role |
|---|---|---|
| UDI | integer 1–10000 | Record index only (used to match predictions); not a model input |
| Product ID | text, e.g. M14860 | Identifier; dropped |
| Type | L, M, H (product quality low/medium/high) | Input 1, encoded L=0, M=1, H=2 |
| Air temperature [K] | kelvin | Input 2 |
| Process temperature [K] | kelvin | Input 3 |
| Rotational speed [rpm] | revolutions per minute | Input 4 |
| Torque [Nm] | newton metres | Input 5 |
| Tool wear [min] | minutes | Input 6 |
| Machine failure | 0 = no failure, 1 = failure for this record | Target |
| TWF, HDF, PWF, OSF, RNF | 0/1 failure-mode flags | Dropped (would leak the target) |

Model input order is the Input 1–6 order above, with no scaling. See `artifacts/preprocess.json`.
