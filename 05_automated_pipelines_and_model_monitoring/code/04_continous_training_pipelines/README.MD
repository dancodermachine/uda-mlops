0. Set up pyproject.toml (before installing anything)
```toml
[project]
requires-python = ">=3.14,<3.16"   # prefect only supports Python <3.16

[tool.poetry]
package-mode = false               # scripts, not a package
```
1. Add the CPU-only PyTorch repository
```bash
poetry source add --priority=explicit pytorch-cpu https://download.pytorch.org/whl/cpu
```
2. Install CPU-only PyTorch
```bash
poetry add --source pytorch-cpu torch
```
3. Install all remaining dependencies
```bash
poetry add "pandas<3" "graphene>=3.3,<4" pyyaml datasets prefect mlflow transformers scikit-learn
```
4. Low-memory version (codespace): one worker and no background job runner
(saves ~1.5 GB of RAM, so training isn't killed for running out of memory):
```bash
MLFLOW_SERVER_ENABLE_JOB_EXECUTION=false poetry run mlflow server --host 127.0.0.1 --port 5000 --workers 1
```
5. Low-memory version (Codespace): single server worker
and a maximum of one concurrent flow run to reduce RAM usage.

In a codespace, the web UI runs in your browser, so it must call the API through
the forwarded address (the default, 127.0.0.1, points to your own computer):
```bash
PREFECT_SERVER_ANALYTICS_ENABLED=false \
PREFECT_SERVER_UI_API_URL="https://${CODESPACE_NAME}-4200.${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN}/api" \
poetry run prefect server start \
    --host 0.0.0.0 \
    --port 4200 \
    --workers 1
```