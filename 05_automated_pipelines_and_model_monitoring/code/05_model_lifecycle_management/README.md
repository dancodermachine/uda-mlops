## Begin

1. Install PyTorch (CPU only)
```bash
poetry source add --priority=explicit pytorch-cpu https://download.pytorch.org/whl/cpu
```
2. Install PyTorch and Torchvision from that source:
```bash
poetry add --source pytorch-cpu torch torchvision
```
3. Install the remaining dependencies
```bash
poetry add mlflow pyyaml prefect datasets transformers pillow
```

## How training avoids running out of RAM

The codespace has 8 GB of RAM and stops a program ("Terminated") when free
memory gets low. VS Code and the servers already use about half of it, so
`demo/train.py` loads the data in a memory-friendly way.

### The problem
The original code loaded the dataset with `load_dataset(...)`, which:
- downloaded **all** 1.6 GB of food photos, plus saved a second 1.5 GB copy (filled the disk),
- then kept 500 **full-size** photos in memory before training even started.

### The tricks (in `load_data`)
1. **Pick the photos first, download only those.** The 500 random rows are chosen
   up front (using `seed` from `params.yaml`). Then only the small parts of the
   data files that contain them are read from Hugging Face, about 100 photos
   at a time. Nothing is saved to disk.
2. **Shrink each photo as soon as it's loaded.** Each photo is decoded already at
   a reduced size (`image.draft`) and resized to 224x224, the size the model
   uses. 500 small photos take tens of MB instead of GBs.
3. **Only train the last layer.** The model's backbone is frozen, so PyTorch
   doesn't keep extra training data (gradients) for most of the model.

Result: peak RAM went from over 3 GB (Terminated) to about 1.6 GB.

> Why not Hugging Face "streaming"? It was tried: its shuffle step holds 1,000
> photos in memory (~3 GB), and without shuffling it was very slow.

### Things to do before training
- **Start MLflow in low-memory mode** (one worker, no background job runner;
  saves ~1.5 GB):
  ```bash
  MLFLOW_SERVER_ENABLE_JOB_EXECUTION=false poetry run mlflow server --host 127.0.0.1 --port 5000 --workers 1
  ```
- **Run one training at a time**, and close terminals or tools you don't need.
- **If it's still tight**, restart Pylance (`Ctrl+Shift+P` → "Python: Restart
  Language Server"), which can grow to ~1 GB.
- **Check memory** with `free -h` (look at the "available" column).

### If you change `params.yaml`
- More `num_samples` = more RAM, but only a little (each photo is now small).
- A bigger `batch_size` uses more RAM while training. Lower it (e.g. 8) if you
  see "Terminated".

## MLflow & Prefect
1. Low-memory version (codespace): one worker and no background job runner
(saves ~1.5 GB of RAM, so training isn't killed for running out of memory):
```bash
MLFLOW_SERVER_ENABLE_JOB_EXECUTION=false poetry run mlflow server --host 127.0.0.1 --port 5000 --workers 1
```
2. Low-memory version (Codespace): single server worker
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