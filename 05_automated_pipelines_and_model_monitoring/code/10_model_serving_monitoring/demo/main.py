"""
NER API instrumented with Prometheus metrics.

Metrics exposed at /metrics:
  - ner_requests_total            : request count (labelled by status)
  - ner_request_duration_seconds  : request latency histogram
  - error rate derived from the above in Grafana
"""

import time
from collections.abc import Awaitable, Callable
from typing import Any

from fastapi import FastAPI, HTTPException, Request, Response
from prometheus_client import Counter, Histogram, CONTENT_TYPE_LATEST, generate_latest
from pydantic import BaseModel
from transformers import pipeline

REQUEST_COUNT = Counter(
    "ner_requests_total",
    "Total number of requests",
    ["method", "endpoint", "status"],
)

REQUEST_LATENCY = Histogram(
    "ner_request_duration_seconds",
    "Request latency in seconds",
    ["endpoint"],
)

MODEL_NAME = "elastic/distilbert-base-cased-finetuned-conll03-english"

print(">>> Loading model...", flush=True)
classifier = pipeline("ner", model=MODEL_NAME, aggregation_strategy="simple")
print(">>> Model ready.", flush=True)

app = FastAPI(title="NER API with Prometheus")


@app.get("/metrics")
def metrics() -> Response:
    """
    Expose all collected metrics in the Prometheus text format.

    Returns
    -------
    Response
        Plain-text response with the current value of every registered
        metric, scraped periodically by Prometheus.
    """
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)


@app.middleware("http")
async def track_metrics(
    request: Request,
    call_next: Callable[[Request], Awaitable[Response]],
) -> Response:
    """
    Record the count and latency of every HTTP request.

    Parameters
    ----------
    request : Request
        Incoming HTTP request.
    call_next : Callable[[Request], Awaitable[Response]]
        Function that passes the request on to the matching endpoint and
        returns its response.

    Returns
    -------
    Response
        The endpoint's response, returned unchanged after the metrics
        are updated.
    """
    start = time.time()
    response = await call_next(request)
    duration = time.time() - start

    REQUEST_COUNT.labels(
        method=request.method,
        endpoint=request.url.path,
        status=response.status_code,
    ).inc()
    REQUEST_LATENCY.labels(endpoint=request.url.path).observe(duration)

    return response


class TextRequest(BaseModel):
    """
    Request body for the /predict endpoint.

    Attributes
    ----------
    text : str
        Text to extract named entities from.
    """

    text: str


@app.get("/health")
def health() -> dict[str, str]:
    """
    Report that the service is up and which model it serves.

    Returns
    -------
    dict[str, str]
        Service status (``"healthy"``) and the name of the loaded model.
    """
    return {"status": "healthy", "model": MODEL_NAME}


@app.post("/predict")
def predict(request: TextRequest) -> dict[str, list[dict[str, Any]]]:
    """
    Extract named entities from the input text.

    Parameters
    ----------
    request : TextRequest
        Request body containing the text to analyse.

    Returns
    -------
    dict[str, list[dict[str, Any]]]
        Dictionary with an ``"entities"`` list. Each entity has its
        ``word``, ``entity_group`` (e.g. PER, ORG, LOC), confidence
        ``score`` and the ``start``/``end`` character positions in the text.

    Raises
    ------
    HTTPException
        With status 400 if the text is empty or only whitespace.
    """
    if not request.text.strip():
        raise HTTPException(status_code=400, detail="Text cannot be empty")

    entities = classifier(request.text)
    return {
        "entities": [
            {
                "word": e["word"],
                "entity_group": e["entity_group"],
                "score": float(e["score"]),
                "start": e["start"],
                "end": e["end"],
            }
            for e in entities
        ]
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
