"""
Automated monitoring pipeline.

1. Look for CSV files in input_folder_path that the deployed model has not
   seen (i.e. not listed in prod_deployment_path/ingestedfiles.txt).
   No new files -> stop here.
2. Ingest the data and score the DEPLOYED model on it. A score lower than
   the deployed baseline (prod_deployment_path/latestscore.txt) means drift.
3. On drift only: retrain, score the new model on the test data (saving
   output_model_path/latestscore.txt) and redeploy.
4. Report on the currently deployed model: confusionmatrix2.png and
   apireturns2.txt in output_model_path. The API (app.py) must be running.

Run from the project folder:  python fullprocess.py
"""
import ast
import json
import sys
from pathlib import Path

import pandas as pd
import requests

import apicalls
import deployment
import ingestion
import reporting
import scoring
import training


PROJECT_ROOT = Path(__file__).resolve().parent

with open(PROJECT_ROOT / 'config.json', 'r') as f:
    config = json.load(f)

input_folder_path = PROJECT_ROOT / config['input_folder_path']
test_data_path = PROJECT_ROOT / config['test_data_path']
model_path = PROJECT_ROOT / config['output_model_path']
prod_deployment_path = PROJECT_ROOT / config['prod_deployment_path']

CONFUSION_PLOT = 'confusionmatrix2.png'
API_RETURNS = 'apireturns2.txt'


def log(stage: str, message: str) -> None:
    """
    Print a progress message tagged with the pipeline stage.

    Output is flushed immediately so it appears in cron logs in order.

    Parameters
    ----------
    stage : str
        Short stage label (e.g., "ingest", "drift", "deploy", "report").
    message : str
        Text to print.
    """
    print(f'[{stage}] {message}', flush=True)


################## Check and read new data
def deployed_file_record() -> set[str]:
    """
    Read the names of the files the deployed model was built from.

    Returns
    -------
    set of str
        File names listed in ``prod_deployment_path/ingestedfiles.txt``;
        empty if the record does not exist yet.
    """
    record = prod_deployment_path / ingestion.RECORD_NAME
    if not record.is_file():
        return set()
    return set(ast.literal_eval(record.read_text().strip() or '[]'))


def find_new_files() -> list[str]:
    """
    Find input CSV files that the deployed model has not seen.

    Returns
    -------
    list of str
        Sorted names of CSV files in ``input_folder_path`` that are missing
        from the deployed ingestion record.
    """
    available = {p.name for p in ingestion.find_csv_files(input_folder_path)}
    return sorted(available - deployed_file_record())


################## Checking for model drift
def deployed_baseline_score() -> float:
    """
    Read the F1 score recorded alongside the deployed model.

    Returns
    -------
    float
        Value stored in ``prod_deployment_path/latestscore.txt``.

    Raises
    ------
    FileNotFoundError
        If no score has been deployed yet.
    """
    return float((prod_deployment_path / scoring.SCORE_NAME).read_text())


def check_drift(ingested_df: pd.DataFrame) -> tuple[float, float]:
    """
    Score the deployed model on newly ingested data.

    No score path is given to ``score_model``, so the deployed baseline file
    is not modified.

    Parameters
    ----------
    ingested_df : pd.DataFrame
        The freshly ingested dataset, including the ``exited`` column.

    Returns
    -------
    tuple of (float, float)
        - The deployed model's F1 score on ``ingested_df``.
        - The deployed baseline F1 score. Drift has occurred when the first
          value is lower than the second.
    """
    deployed_model = scoring.load_model(prod_deployment_path)
    new_score = scoring.score_model(deployed_model, ingested_df)
    return new_score, deployed_baseline_score()


################## Re-deployment
def retrain_and_redeploy() -> float:
    """
    Train a replacement model, evaluate it and deploy it.

    Trains on the latest ingested data, scores the new model from
    ``output_model_path`` on ``test_data_path/testdata.csv`` (saving
    ``output_model_path/latestscore.txt``) and copies the model, its score
    and the current ingestion record to ``prod_deployment_path``.

    Returns
    -------
    float
        F1 score of the newly deployed model on the test data.
    """
    training.train_model()
    fresh_model = scoring.load_model(model_path)
    test_df = pd.read_csv(test_data_path / scoring.TEST_FILE)
    test_score = scoring.score_model(fresh_model, test_df,
                                     model_path / scoring.SCORE_NAME)
    deployment.store_model_into_pickle()
    return test_score


################## Diagnostics and reporting
def produce_reports() -> None:
    """
    Create the second-run reports for the currently deployed model.

    Saves ``confusionmatrix2.png`` and ``apireturns2.txt`` to
    ``output_model_path``, leaving the first-run files untouched. The API
    from app.py must be running to produce the API output.

    Raises
    ------
    SystemExit
        If the API cannot be reached, with instructions to start it.
    """
    plot = reporting.score_model(model_path / CONFUSION_PLOT)
    log('report', f'confusion matrix saved to {plot}')

    try:
        responses = apicalls.collect_responses()
    except requests.ConnectionError:
        sys.exit(f'Cannot reach the API at {apicalls.URL}. Start it with '
                 '"uvicorn app:app --host 0.0.0.0 --port 8000" and re-run.')
    saved = apicalls.save_responses(responses, model_path / API_RETURNS)
    log('report', f'API responses saved to {saved}')


def run_pipeline() -> None:
    """
    Run the full monitoring pipeline once.

    Stops early when there is no new data. Otherwise ingests it, checks the
    deployed model for drift, retrains and redeploys only if drift occurred,
    and finally produces the reports in both the drift and no-drift cases.
    """
    new_files = find_new_files()
    if not new_files:
        log('ingest', f'no new files in {input_folder_path}; nothing to do.')
        return
    log('ingest', f'new files found: {new_files}')

    ingested_df, ingested_names = ingestion.merge_multiple_dataframe()
    log('ingest', f'{len(ingested_names)} file(s), {len(ingested_df)} rows')

    new_score, baseline = check_drift(ingested_df)
    log('drift', f'deployed model F1 on new data = {new_score:.4f}, '
                 f'baseline = {baseline:.4f}')

    if new_score < baseline:
        log('drift', 'score dropped -> retraining and redeploying')
        test_score = retrain_and_redeploy()
        log('deploy', f'new model deployed, test F1 = {test_score:.4f}')
    else:
        log('drift', 'no drift -> keeping the deployed model and baseline')

    produce_reports()


if __name__ == '__main__':
    run_pipeline()
