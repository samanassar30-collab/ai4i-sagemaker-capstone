# AI4I 2020 failure classifier on Amazon SageMaker

Prototype for a workshop technician: enter six machine readings, receive a predicted
`Machine failure` class (1 = failure, 0 = no failure) and the model version.
Built for the IT7207 Cloud ML Fundamentals capstone. 

## Dataset
UCI AI4I 2020 Predictive Maintenance Dataset (S. Matzka, 2020), DOI
[10.24432/C5HS5C](https://doi.org/10.24432/C5HS5C), licence CC BY 4.0. Included as
`data/raw/ai4i2020.csv`; SHA-256 in [docs/data_dictionary.md](docs/data_dictionary.md).

## Repository layout
| Path | Contents |
|---|---|
| `src/preprocess.py` | Shared feature schema, encoding and input validation |
| `notebooks/01_data_prep_and_baseline.ipynb` | Inspection, plots, seeded 70/15/15 split, preprocessing, majority baseline |
| `notebooks/02_model_selection.ipynb` | XGBoost vs baseline, one controlled change, selection on validation |
| `notebooks/03_aws_session1_training.ipynb` | AWS session 1: S3 upload, SageMaker training job, model package (see `docs/aws_session1_runbook.md`) |
| `notebooks/04_aws_session2_deployment.ipynb` | AWS session 2: real-time endpoint, client tests, full test set, consistency, latency, recreate, cleanup (see `docs/aws_session2_runbook.md`) |
| `src/inference_client.py` | Inference client: input validation, CSV encoding, endpoint call, readable result |
| `artifacts/model/` | Deployable package from session 1: `model.tar.gz`, `manifest.json` (SHA-256, schema, threshold, versions) |
| `artifacts/training_job_summary.json` | SageMaker training job evidence (masked) |
| `artifacts/deployment/` | Session 2 evidence: client tests, cloud test predictions and metrics, latency, deployment summary |
| `tests/test_client_validation.py` | Invalid-input tests for the client (no AWS needed); results in `artifacts/client_validation_tests_local.csv` |
| `examples/example_readings.json` | One example raw reading in the format the client accepts |
| `data/splits/`, `data/sagemaker/` | Reproducible splits and SageMaker-format CSVs |
| `artifacts/` | `preprocess.json`, `selected_model_config.json`, validation results |
| `figures/` | Plots used in the report |

## Results so far (validation set)
| Model | Accuracy | Precision (1) | Recall (1) | F1 (1) |
|---|---|---|---|---|
| Majority baseline | 0.966 | 0 | 0 | 0 |
| XGBoost, selected | 0.985 | 0.833 | 0.686 | 0.753 |
| XGBoost + scale_pos_weight 28.5 | 0.977 | 0.638 | 0.725 | 0.679 |

## Setup (local)
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt jupyter
cd notebooks && jupyter nbconvert --to notebook --execute --inplace 01_data_prep_and_baseline.ipynb 02_model_selection.ipynb
```
Python 3.13 locally; xgboost 1.7.6 matches the SageMaker built-in XGBoost 1.7-1 container.

SageMaker training job `ai4i-xgb-2026-12-21-10-59-16-826` (ml.m5.large, 145 billable s,
validation aucpr 0.808) reproduces the selected model exactly on validation (F1 0.7527).

## Deployed model (AWS session 2, 21 Dec 2026)
Real-time endpoint `ai4i-xgb-v1-endpoint` (XGBoost 1.7-1, one ml.m5.large), evidence in
`artifacts/deployment/`.

| Held-out test set (1,500 rows, 51 failures) | Accuracy | Precision (1) | Recall (1) | F1 (1) | PR-AUC |
|---|---|---|---|---|---|
| Majority baseline | 0.966 | 0 | 0 | 0 | – |
| Deployed XGBoost (through the endpoint) | 0.983 | 0.842 | 0.627 | 0.719 | 0.834 |

- Client tests: 6/6 valid readings answered, 4/4 invalid readings rejected before the endpoint.
- Extra invalid-input tests, run locally on 28 Dec without an endpoint: 7/7 rejected, including infinity and NaN
  (`python tests/test_client_validation.py`).
- Consistency: 1500/1500 cloud predictions equal the same model run locally (max score difference 0).
- Latency from the notebook: single reading p50 11.8 ms, p95 15.5 ms; 250-row request p50 16.4 ms.
- Endpoint reached InService in 226 s; deleted in 15 s and recreated in 226 s with identical answers.
- Cleanup: endpoint and endpoint configuration deleted and confirmed "not found", S3 files deleted.
  The sandbox role may not call `DeleteModel`, so the model entry (no running instance, no charge)
  was left for End Lab, which deletes the sandbox.

## Acknowledgements
Account IDs and the sandbox role name in the saved notebook outputs are replaced with placeholders.
Workflow informed by the AWS Academy Cloud ML Module 3 labs.
Generative AI (Claude, Anthropic) was used to help plan the project, write and check the code and notebooks,
and analyse the results. The report gives the details, including the approval status.
