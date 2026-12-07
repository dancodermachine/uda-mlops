## Run in a GitHub Codespace

The API in the container loads the `beans-disease-classifier` model **from
your MLflow server**, at `http://host.docker.internal:5000` (set in the
`Dockerfile`).

### 0. Set up lesson 06's environment (first time only)

The MLflow server and `evaluate.py` run in the codespace (outside Docker), so
they need their own Poetry environment. From this `exercise/` folder:

```bash
poetry init -n --python ">=3.14.2,<4.0"
```

Then add these lines to the new `pyproject.toml`:

```toml
[tool.poetry]
package-mode = false   # scripts, not a package
```

And install (CPU-only torch first, so it doesn't download GBs of GPU libraries):

```bash
poetry source add --priority=explicit pytorch-cpu https://download.pytorch.org/whl/cpu
poetry add --source pytorch-cpu torch torchvision   # MLflow needs torchvision to log image models
poetry add mlflow "graphene>=3.3,<4" "pandas<3" transformers datasets pillow pyyaml
```

Run everything below from this `exercise/` folder.

### 1. Start the MLflow server (terminal 1)

```bash
MLFLOW_SERVER_ENABLE_JOB_EXECUTION=false \
poetry run mlflow server \
    --host 0.0.0.0 \
    --port 5000 \
    --workers 1 \
    --allowed-hosts "host.docker.internal:5000,localhost:5000,127.0.0.1:5000,${CODESPACE_NAME}-5000.${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN}"
```

| Part | Why |
|---|---|
| `MLFLOW_SERVER_ENABLE_JOB_EXECUTION=false` | Low-memory mode: skips MLflow's background job runner (~1.5 GB of RAM) |
| `--host 0.0.0.0` | Accept connections from outside the codespace's own address, so the **container** can reach the server (`127.0.0.1` would only allow the codespace itself) |
| `--workers 1` | One worker process instead of four, to save RAM |
| `--allowed-hosts ...` | MLflow rejects requests addressed to unknown host names. Allows the container (`host.docker.internal`), the codespace (`localhost`, `127.0.0.1`) and your browser (the Codespaces forwarded address) |

The server stores its data (`mlflow.db`, `mlartifacts/`) in the folder you
start it from, so always start it from here.

### 2. Register the model (terminal 2, first time only)

```bash
poetry run python evaluate.py
```

This evaluates the model, registers it as `beans-disease-classifier` and sets
the `@production` alias (if accuracy > 90%). The API loads that version.

### 3. Build and run the API container (terminal 2)

```bash
docker build -t beans-api .
docker run -p 8001:8000 --add-host=host.docker.internal:host-gateway beans-api
```

| Part | Why |
|---|---|
| `-p 8001:8000` | The API listens on 8000 inside the container; reach it on port 8001 of the codespace |
| `--add-host=host.docker.internal:host-gateway` | On Linux (Codespaces), `host.docker.internal` doesn't exist by default. This makes it point to the codespace, where the MLflow server runs |

### 4. Test it (terminal 3)

Use the interactive docs in your browser: open port **8001** from the
**Ports** tab and add `/docs` to the address. Or use curl:

```bash
curl -X POST http://localhost:8001/predict -F "file=@test-image.jpg"
```

### Clean up

Stop the container and the server with `Ctrl+C`, then free the disk space:

```bash
docker rm $(docker ps -aq --filter ancestor=beans-api)   # stopped containers
docker rmi beans-api                                     # the image
docker builder prune -f                                  # the build cache
```
