Low-memory version (codespace): one worker and no background job runner
(saves ~1.5 GB of RAM, so training isn't killed for running out of memory):
```bash
MLFLOW_SERVER_ENABLE_JOB_EXECUTION=false poetry run mlflow server --host 127.0.0.1 --port 5000 --workers 1
```