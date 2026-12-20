# AWS session 1 runbook: training job

Aim: finish in one sandbox session (about 30–45 minutes).

## Before starting
- [ ] Download this repo as a ZIP from GitHub (Code → Download ZIP).
- [ ] Check the remaining sandbox budget on the AWS Academy page. *(screenshot)*

## In the sandbox
1. Start Lab → wait for "ready" → AWS → SageMaker AI → Notebooks → `MyNotebook` → Open JupyterLab.
2. Upload the repo ZIP, open a terminal or cell and unzip it.
3. Open `notebooks/03_aws_session1_training.ipynb` with kernel `conda_python3`.
4. Run cell 0. If it installs packages, restart the kernel.
5. Run the remaining cells top to bottom.

## Screenshots for evidence (private, for the Moodle ZIP)
- [ ] Environment check output (versions, region, masked role, bucket)
- [ ] S3 upload output and the S3 console showing the `ai4i-capstone/data/` objects
- [ ] Training log end (`validation-aucpr` lines) and the Completed status
- [ ] Training job page in the SageMaker console (status, instance type, duration)
- [ ] Model download + validation check table
- [ ] Resource check (no endpoints / jobs running)
- [ ] The downloaded `session1_export.zip` in your Downloads folder
- [ ] End Lab confirmation ("DELETE has been initiated")

## Before End Lab
- [ ] Download `session1_export.zip` and the notebook with its outputs.
- [ ] Upload `session1_export.zip` to the project thread so it can be committed.

## If something fails
- Instance type refused: set `os.environ["SM_INSTANCE_TYPE"] = "ml.m4.xlarge"` (or the type your tutor permits) before cell 1, then rerun from cell 1.
- Bucket access denied: set `os.environ["SM_BUCKET"]` to the bucket your tutor gives you.
- Save the error output as a screenshot either way; it is useful evidence.
