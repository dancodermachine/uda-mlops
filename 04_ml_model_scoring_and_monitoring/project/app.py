"""
Diagnostics API (FastAPI).

Endpoints
---------
POST /prediction    predictions of the deployed model for a CSV file
GET  /scoring       F1 score of the deployed model on the test data
GET  /summarystats  mean / median / std of each numeric ingested column
GET  /diagnostics   step timings, missing-data percentages, dependency table

Run from the project folder with:
    uvicorn app:app --host 0.0.0.0 --port 8000
"""
import json
from pathlib import Path
from typing import Any

import pandas as pd
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

import diagnostics
from scoring import load_model, score_model


###################### Set up variables for use in our script
PROJECT_ROOT = Path(__file__).resolve().parent

with open(PROJECT_ROOT / 'config.json', 'r') as f:
    config = json.load(f)

test_data_path = PROJECT_ROOT / config['test_data_path']
prod_deployment_path = PROJECT_ROOT / config['prod_deployment_path']

TEST_FILE = 'testdata.csv'

app = FastAPI(title='Attrition risk model diagnostics')


class DatasetLocation(BaseModel):
    """
    Request body of the /prediction endpoint.

    Attributes
    ----------
    filepath : str
        Location of the CSV dataset to predict on, absolute or relative to
        the project folder (e.g., "testdata/testdata.csv").
    """
    filepath: str


def resolve_dataset(location: str) -> Path:
    """
    Turn a user-supplied dataset location into an existing file path.

    Parameters
    ----------
    location : str
        Absolute path, or path relative to the project folder.

    Returns
    -------
    Path
        Absolute path of the dataset file.

    Raises
    ------
    HTTPException
        With status 404 if no file exists at ``location``.
    """
    path = Path(location)
    if not path.is_absolute():
        path = PROJECT_ROOT / path
    if not path.is_file():
        raise HTTPException(status_code=404,
                            detail=f'Dataset not found: {location}')
    return path


####################### Prediction Endpoint
@app.post('/prediction')
def prediction_endpoint(request: DatasetLocation) -> dict[str, Any]:
    """
    Predict every row of the requested dataset with the deployed model.

    Parameters
    ----------
    request : DatasetLocation
        JSON body holding the ``filepath`` of the CSV to predict on.

    Returns
    -------
    dict
        Response with:
        - filepath: The dataset location that was requested.
        - predictions: One prediction (1 = exited, 0 = stayed) per row.

    Raises
    ------
    HTTPException
        With status 404 if the dataset file does not exist.
    """
    dataset = pd.read_csv(resolve_dataset(request.filepath))
    return {'filepath': request.filepath,
            'predictions': diagnostics.model_predictions(dataset)}


####################### Scoring Endpoint
@app.get('/scoring')
def scoring_endpoint() -> dict[str, float]:
    """
    Score the deployed model on the test data.

    Loads trainedmodel.pkl from ``prod_deployment_path`` and evaluates it on
    ``test_data_path/testdata.csv``. No score path is passed to
    ``score_model``, so the deployed latestscore.txt baseline is untouched.

    Returns
    -------
    dict
        Response with:
        - f1_score: F1 score of the deployed model on the test data.
    """
    deployed_model = load_model(prod_deployment_path)
    test_df = pd.read_csv(test_data_path / TEST_FILE)
    return {'f1_score': score_model(deployed_model, test_df)}


####################### Summary Statistics Endpoint
@app.get('/summarystats')
def summarystats_endpoint() -> dict[str, list[list[str | float]]]:
    """
    Return summary statistics of the ingested data.

    Returns
    -------
    dict
        Response with:
        - summary_statistics: ``[column, mean, median, std]`` for each
          numeric column of the ingested dataset.
    """
    return {'summary_statistics': diagnostics.dataframe_summary()}


####################### Diagnostics Endpoint
@app.get('/diagnostics')
def diagnostics_endpoint() -> dict[str, Any]:
    """
    Return timing, missing-data and dependency diagnostics.

    Timing re-runs ingestion and training in a temporary folder, so the
    deployed model and the ingested data are not replaced.

    Returns
    -------
    dict
        Response with:
        - execution_time_seconds: Seconds taken by ``ingestion`` and
          ``training``.
        - missing_data_percent: Percentage of NA values per column.
        - dependencies: One record per package with ``module``,
          ``installed_version`` and ``latest_version``.
    """
    ingestion_s, training_s = diagnostics.execution_time()
    dependencies = diagnostics.outdated_packages_list()
    return {
        'execution_time_seconds': {'ingestion': ingestion_s,
                                   'training': training_s},
        'missing_data_percent': diagnostics.missing_data(),
        'dependencies': dependencies.to_dict(orient='records'),
    }


if __name__ == '__main__':
    import uvicorn

    uvicorn.run(app, host='0.0.0.0', port=8000)
