## Setup (Poetry, CPU only, no GPU)

Run these from this lesson folder (`07_automated_model_quality_testing/`).
One environment is shared by `demo/` and `exercise/`.

### 1. System library for OpenCV (first time per codespace)

Deepchecks' vision checks use OpenCV, which needs a Linux graphics library
the codespace doesn't have (`ImportError: libGL.so.1` without it):

```bash
sudo apt-get update && sudo apt-get install -y libgl1 libglib2.0-0
```

### 2. Create the Poetry project

```bash
poetry init -n --python ">=3.14.2,<3.16"
```

Then add these lines to the new `pyproject.toml`:

```toml
[tool.poetry]
package-mode = false   # scripts, not a package
```

`>=3.14.2` skips Python 3.14.1 (not supported by torchvision) and `<3.16` is
required by Prefect.

### 3. Install CPU-only PyTorch

```bash
poetry source add --priority=explicit pytorch-cpu https://download.pytorch.org/whl/cpu
poetry add --source pytorch-cpu torch torchvision
```

Installing torch from the CPU-only source avoids several GB of GPU libraries.

### 4. Install everything else

```bash
poetry add "deepchecks[vision]" mlflow prefect transformers datasets pyyaml pillow \
    "scikit-learn>=1.7,<1.8" "setuptools<81" "pandas<3" "graphene>=3.3,<4" "regex<2026.11.30"
```

| Pin | Why |
|---|---|
| `scikit-learn>=1.7,<1.8` | Deepchecks 0.19.1 uses the `max_error` scorer, removed in scikit-learn 1.8 |
| `setuptools<81` | Deepchecks imports `pkg_resources`, removed in setuptools 81 |
| `pandas<3` | MLflow and scikit-learn don't support pandas 3 yet |
| `graphene>=3.3,<4` | Without it Poetry may pick graphene 2, which breaks the MLflow web UI |
| `regex<2026.11.30` | regex 2026.11.30 has no Python 3.14 build yet (can be removed once it does) |

### 5. NumPy 2 compatibility for deepchecks

Deepchecks 0.19.1 still uses NumPy names removed in NumPy 2.0 (`np.Inf`,
`np.NaN`, ...), and NumPy 1.x doesn't exist for Python 3.14. Each script that
uses deepchecks needs a small `numpy_compat.py` (restores those names),
imported **before** deepchecks:

```python
import numpy_compat  # noqa: F401  (must come before deepchecks)
from deepchecks.tabular import Dataset, Suite
```

### 6. Run

```bash
cd demo
poetry run python main.py
```

For the exercise, start the MLflow server first (low-memory mode), from
`exercise/`:

```bash
MLFLOW_SERVER_ENABLE_JOB_EXECUTION=false poetry run mlflow server --host 127.0.0.1 --port 5000 --workers 1
```

### 7. Run the exercise with Prefect

The exercise's `flow.py` runs train → validate → promote as a Prefect flow.
You need three terminals, all in `exercise/`.

**Terminal 1: MLflow server** (command above).

**Terminal 2: Prefect server**

```bash
PREFECT_SERVER_ANALYTICS_ENABLED=false \
PREFECT_SERVER_UI_API_URL="https://${CODESPACE_NAME}-4200.${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN}/api" \
poetry run prefect server start --host 0.0.0.0 --port 4200 --workers 1
```

| Part | Why |
|---|---|
| `PREFECT_SERVER_ANALYTICS_ENABLED=false` | Don't send usage statistics |
| `PREFECT_SERVER_UI_API_URL=...` | The web UI runs in **your browser**, so it must call the API through the Codespaces forwarded address. The default (`127.0.0.1`) points to your own computer and shows "Unable to connect" |
| `--host 0.0.0.0 --port 4200` | Listen on port 4200 so Codespaces can forward it |
| `--workers 1` | One worker process, to save RAM |

**Terminal 3: run the flow**

Tell Prefect where the server is (once per codespace; saved in your Prefect
profile):

```bash
poetry run prefect config set PREFECT_API_URL=http://127.0.0.1:4200/api
```

Without this, `flow.py` starts its own **temporary** server ("Starting
temporary server on ...") and the run won't show up in your Prefect UI.

Then run the flow:

```bash
poetry run python flow.py
```

**See the run:** open port **4200** from the **Ports** tab (in a normal
browser tab, not the VS Code preview) and go to **Runs**. Each task (Train,
Validate, Promote to Production) shows its logs and status. The registered
model and its `@dev` / `@production` aliases are in the MLflow UI (port 5000).

> The links Prefect prints (`http://0.0.0.0:4200`) only work inside the
> codespace; from your browser use the Ports tab.
