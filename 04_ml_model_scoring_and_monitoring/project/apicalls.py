"""
Call every endpoint of the running diagnostics API (app.py) and save the
combined responses to ``output_model_path/apireturns.txt``.

Start the API first, from the project folder:
    uvicorn app:app --host 0.0.0.0 --port 8000
then run:
    python apicalls.py
Set the API_URL environment variable to target a different host.
"""
import json
import os
from pathlib import Path
from typing import Any

import requests


# Specify a URL that resolves to your workspace
URL = os.environ.get('API_URL', 'http://127.0.0.1:8000').rstrip('/')

PROJECT_ROOT = Path(__file__).resolve().parent

with open(PROJECT_ROOT / 'config.json', 'r') as f:
    config = json.load(f)

model_path = PROJECT_ROOT / config['output_model_path']

RETURNS_NAME = 'apireturns.txt'
PREDICTION_INPUT = 'testdata/testdata.csv'
TIMEOUT_S = 300  # /diagnostics re-runs ingestion and training


def call(method: str, endpoint: str, **kwargs: Any) -> Any:
    """
    Send one request to the API and return its JSON body.

    Parameters
    ----------
    method : str
        HTTP method (e.g., "GET" or "POST").
    endpoint : str
        Endpoint path starting with "/" (e.g., "/scoring").
    **kwargs : Any
        Extra arguments forwarded to ``requests.request`` (e.g., ``json``).

    Returns
    -------
    Any
        The decoded JSON response.

    Raises
    ------
    RuntimeError
        If the API replies with a status code other than 200.
    requests.ConnectionError
        If the API cannot be reached at ``URL``.
    """
    response = requests.request(method, f'{URL}{endpoint}',
                                timeout=TIMEOUT_S, **kwargs)
    if response.status_code != 200:
        raise RuntimeError(f'{method} {endpoint} returned '
                           f'{response.status_code}: {response.text}')
    return response.json()


def collect_responses() -> dict[str, Any]:
    """
    Query the four API endpoints and gather their outputs.

    The prediction endpoint is called with ``testdata/testdata.csv``; the
    other endpoints take no input.

    Returns
    -------
    dict
        JSON responses keyed by endpoint: "/prediction", "/scoring",
        "/summarystats" and "/diagnostics".

    Raises
    ------
    RuntimeError
        If any endpoint replies with a status code other than 200.
    requests.ConnectionError
        If the API cannot be reached at ``URL``.
    """
    # Call each API endpoint and store the responses
    return {
        '/prediction': call('POST', '/prediction',
                            json={'filepath': PREDICTION_INPUT}),
        '/scoring': call('GET', '/scoring'),
        '/summarystats': call('GET', '/summarystats'),
        '/diagnostics': call('GET', '/diagnostics'),
    }


def save_responses(responses: dict[str, Any],
                   destination: Path | str | None = None) -> Path:
    """
    Write the combined API responses to a text file as readable JSON.

    Parameters
    ----------
    responses : dict
        Responses keyed by endpoint, as returned by ``collect_responses``.
    destination : Path or str, optional
        File to write to. Defaults to ``output_model_path/apireturns.txt``.

    Returns
    -------
    Path
        Location of the written file.
    """
    destination = Path(destination or model_path / RETURNS_NAME)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(responses, indent=2) + '\n')
    return destination


if __name__ == '__main__':
    # Combine all API responses and write them to the workspace
    saved_to = save_responses(collect_responses())
    print(f'API responses written to {saved_to}')
