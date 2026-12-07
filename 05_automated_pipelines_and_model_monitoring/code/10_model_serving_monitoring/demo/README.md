# Model Serving Monitoring Demo (GitHub Codespaces)

This demo runs three services with Docker Compose:

| Service | Port | What it does |
|---|---|---|
| `ner-api` | 8000 | FastAPI app that finds named entities (people, organizations, places) in text with a Hugging Face model. Its metrics are available at `/metrics`. |
| `prometheus` | 9090 | Collects the API's metrics every 15 seconds |
| `grafana` | 3000 | Shows dashboards built from the metrics in Prometheus |

When the API image is built, it installs the Python packages from `requirements.txt`, including the CPU-only build of PyTorch, and downloads the Hugging Face model. Both are stored inside the image, so nothing is installed or downloaded into your Codespace itself.

Follow the steps in order. Each step tells you what you should see before you go on to the next one.

---

## Part A: Start the services (terminal 1)

### Step 1. Go to the demo folder

```bash
cd /workspaces/uda-mlops/05_automated_pipelines_and_model_monitoring/code/10_model_serving_monitoring/demo
```

### Step 2. Build and start the services

```bash
docker compose up --build
```

The first build takes a few minutes, because it installs the packages and downloads the model (about 260 MB). Later builds are fast, because Docker reuses its cache.

✅ **You should see** this line in the logs:

```
>>> Model ready.
```

Leave this terminal running. It shows the logs from all three services.

---

## Part B: Test the API (terminal 2)

Open a second terminal with the **+** button in the VS Code terminal panel.

### Step 3. Check that the API is up

```bash
curl http://localhost:8000/health
```

✅ **You should see:**

```json
{"status":"healthy","model":"elastic/distilbert-base-cased-finetuned-conll03-english"}
```

### Step 4. Make a prediction

```bash
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"text": "Barack Obama visited Microsoft in Seattle."}'
```

✅ **You should see** an `entities` list that includes `Barack Obama` labeled `PER` (person), `Microsoft` labeled `ORG` (organization) and `Seattle` labeled `LOC` (location).

### Step 5. Send a request that fails on purpose

```bash
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"text": " "}'
```

✅ **You should see:**

```json
{"detail":"Text cannot be empty"}
```

This request returns status 400, so the dashboard will have errors to show.

### Step 6. Look at the raw metrics

```bash
curl -s http://localhost:8000/metrics | grep ner_
```

✅ **You should see** lines that start with `ner_requests_total` and `ner_request_duration_seconds`. The `ner_requests_total` lines include both `status="200"` and `status="400"`.

### Step 7. Keep sending traffic in the background

Graphs only move while there is traffic, so this loop sends one good request every second and one bad request every 10 seconds:

```bash
while true; do
  curl -s -X POST http://localhost:8000/predict \
    -H "Content-Type: application/json" \
    -d '{"text": "Apple is in Cupertino."}' > /dev/null
  if [ $((RANDOM % 10)) -eq 0 ]; then
    curl -s -X POST http://localhost:8000/predict \
      -H "Content-Type: application/json" \
      -d '{"text": " "}' > /dev/null
  fi
  sleep 1
done
```

Leave it running. Press `Ctrl+C` in this terminal when you want it to stop.

---

## Part C: Check Prometheus (browser)

### Step 8. Open Prometheus

In VS Code, open the **Ports** tab, which is next to the **Terminal** tab. Find port **9090** and click its globe icon.

### Step 9. Check that Prometheus is collecting metrics from the API

Go to **Status → Targets**.

✅ **You should see** the `ner-api` target with the state **UP**. If it says **DOWN**, see [Troubleshooting](#troubleshooting).

### Step 10. Run a query

Go to **Query**, paste the query below and click **Execute**:

```
ner_requests_total
```

✅ **You should see** one row for each combination of endpoint and status, with counts that keep going up.

---

## Part D: Build a Grafana dashboard (browser)

### Step 11. Open Grafana and log in

In the **Ports** tab, click the globe icon next to port **3000**. Log in with:

- Username: `admin`
- Password: `admin`

When Grafana asks you to change the password, click **Skip**.

### Step 12. Connect Grafana to Prometheus

1. Go to **Connections → Data sources → Add data source**.
2. Choose **Prometheus**.
3. In **Connection → Prometheus server URL**, enter `http://prometheus:9090`.
4. Scroll down and click **Save & test**.

✅ **You should see** a message saying the connection was successful.

### Step 13. Create a dashboard

1. Go to **Dashboards → New → New dashboard → Add visualization**.
2. Choose the **Prometheus** data source.
3. Click **Code**, on the right side of the query editor.
4. Paste the first query below, then click **Run queries**.
5. Type the panel's name in **Title**, in the options on the right, then click **Back to dashboard**.
6. To add the next panel, click **Add → Visualization**, then repeat steps 2–5 with the next query.

**Panel 1: Requests per second**

```
rate(ner_requests_total[1m])
```

**Panel 2: 95th percentile latency** (95% of requests are faster than this)

```
histogram_quantile(0.95, rate(ner_request_duration_seconds_bucket[1m]))
```

**Panel 3: Error rate** (the share of requests that fail)

```
sum(rate(ner_requests_total{status=~"4..|5.."}[1m])) / sum(rate(ner_requests_total[1m]))
```

✅ **You should see** each graph fill in within about 30 seconds. With the loop from Step 7, the error rate should be about 0.1, meaning about 10% of requests fail.

### Step 14. Save the dashboard

Click **Save dashboard**, give it a name and click **Save**.

---

## Part E: Stop everything

### Step 15. Stop the traffic loop

Press `Ctrl+C` in terminal 2.

### Step 16. Stop the services

Press `Ctrl+C` in terminal 1, then run this from the `demo` folder:

```bash
docker compose down
```

This stops and removes the three containers and their network. The images stay, so the next `docker compose up --build` starts quickly.

Your Grafana dashboard is deleted when the containers are removed, because this demo doesn't save Grafana's data anywhere else.

### Step 17 (optional). Delete everything the demo left behind

Do this when you're done with the demo and want to free disk space. Run it from the `demo` folder:

```bash
docker compose down --rmi all --volumes
docker builder prune -f
```

| Command | What it deletes |
|---|---|
| `docker compose down` | The three containers and the `monitoring` network |
| `--rmi all` | The images used by the demo: `demo-ner-api`, which contains PyTorch and the model, plus `prom/prometheus` and `grafana/grafana` |
| `--volumes` | The data volume Prometheus creates to store the metrics it collects. Without this flag, a new unnamed volume is left behind every time you start the demo. |
| `docker builder prune -f` | Docker's build cache, the saved steps that make rebuilds fast |

`docker builder prune -f` deletes the build cache for every project in this Codespace, not just this demo. Other lessons' images will take longer to build the next time.

If you want to keep the Prometheus and Grafana images, use `--rmi local` instead of `--rmi all`. It deletes only `demo-ner-api`, the image this demo builds itself.

✅ **Check that everything is gone:**

```bash
docker ps -a        # no demo-* containers
docker images       # no demo-ner-api, prom/prometheus or grafana/grafana
docker volume ls    # no volumes left over from the demo
docker system df    # how much space Docker still uses
```

The next time you run `docker compose up --build`, Docker downloads and builds everything again, including the model, so the first start takes a few minutes.

---

## Troubleshooting

- **The API exits with an error saying it can't find the model files:** the model download during the build didn't finish. Rebuild without the cache, then start again:
  ```bash
  docker compose build --no-cache ner-api
  docker compose up
  ```
- **The Prometheus target `ner-api` is DOWN:** Prometheus reaches the API through `host.docker.internal:8000`, which doesn't always work in Codespaces. Open `prometheus.yml` and change the target to `ner-api:8000`. That works because both containers are on the same Docker network. Then run `docker compose down` and `docker compose up --build`.
- **Grafana's Save & test fails:** check that the URL is exactly `http://prometheus:9090`. `localhost` doesn't work there, because it points to the Grafana container itself.
- **The graphs are empty:** check that the loop from Step 7 is still running. Then wait 30 seconds, because Prometheus collects metrics only every 15 seconds.
- **Port 8000, 9090 or 3000 is already in use:** another lesson's services are probably still running. Run `docker compose down` in that lesson's folder.

## Graphana Dashboard

![Graphana Dashboard](graphana_dashboard.png)