# AWS session 2 runbook: deploy, test, recreate, clean up

Aim: finish in one sandbox session (about 45–60 minutes). No retraining: the session 1 model
(`artifacts/model/model.tar.gz`) is deployed as it is.

## Before starting
- [ ] Download this repo as a ZIP from GitHub (Code → Download ZIP). It must include
      `artifacts/model/` and `src/inference_client.py`.
- [ ] Check the remaining sandbox budget on the AWS Academy page. *(screenshot)*

## In the sandbox
1. Start Lab → wait for "ready" → AWS → SageMaker AI → Notebooks → `MyNotebook` → Open JupyterLab.
2. Upload the repo ZIP and unzip it (first code cell, remove the `#`).
3. Open `notebooks/04_aws_session2_deployment.ipynb` with kernel `conda_python3`.
4. Run the package cell (section 0). If it installs anything: Kernel → Restart, then carry on
   from the next cell. (Same as session 1: it installs scikit-learn and xgboost 1.7.6.)
5. Run the remaining cells top to bottom. Two cells wait 5–8 minutes each while the endpoint
   starts (section 4 and section 9). That is normal.

## Screenshots for evidence (private, for the Moodle ZIP)
- [ ] Section 1: environment check (versions, region, masked role, bucket)
- [ ] Section 3: model upload output, plus the S3 console showing `ai4i-capstone/deploy/model.tar.gz`
- [ ] Section 4: endpoint InService output, plus the console page SageMaker AI → Inference →
      Endpoints → `ai4i-xgb-v1-endpoint` (status InService, instance type)
- [ ] Section 5: the valid-tests table and the rejected-tests table
- [ ] Section 6: test-set metrics table
- [ ] Section 7: consistency check (1500 of 1500 agree)
- [ ] Section 8: latency table
- [ ] Section 9: "Endpoint deleted ... not found" output, the Endpoints console page without the
      endpoint, then the recreated endpoint InService and "Same predictions ... True"
- [ ] Section 10: cleanup output (all three "not found"), plus the console pages Endpoints,
      Endpoint configurations and Models showing no `ai4i-xgb-v1-...` entries
- [ ] Section 11: the export line, and `session2_export.zip` in your Downloads folder
- [ ] End Lab confirmation ("DELETE has been initiated")

## Before End Lab
- [ ] Download `session2_export.zip` and the notebook with its outputs (File → Download).
- [ ] Upload both to the project thread so they can be committed.

## If something fails
- **Anything goes wrong or time runs short:** run the **Emergency cleanup** cell at the bottom
  of the notebook, screenshot its output, then End Lab. A running endpoint costs money every
  hour, so never leave the lab with one up.
- Endpoint fails to start (status Failed): screenshot the error, run Emergency cleanup, then
  set `os.environ["SM_ENDPOINT_INSTANCE_TYPE"] = "ml.m4.xlarge"` (or a type your tutor allows)
  before the section 1 cell and run again from section 1.
- `AccessDenied` on a `list_...` call: expected in this sandbox. The notebook checks each
  resource by name instead.
- Kernel restarted halfway: run section 1 and section 2 again, then continue where you were.
- Save the error output as a screenshot either way; it is useful evidence.
