"""
Model scoring step.

Computes the F1 score of a trained model on a dataset. When run as a script
it scores the model in ``output_model_path`` against
``test_data_path/testdata.csv`` and records the result in
``output_model_path/latestscore.txt``.
"""
import json
import pickle
from pathlib import Path

import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score

from training import split_features_target


################# Load config.json and get path variables
PROJECT_ROOT = Path(__file__).resolve().parent

with open(PROJECT_ROOT / 'config.json', 'r') as f:
    config = json.load(f)

dataset_csv_path = PROJECT_ROOT / config['output_folder_path']
test_data_path = PROJECT_ROOT / config['test_data_path']
model_path = PROJECT_ROOT / config['output_model_path']

TEST_FILE = 'testdata.csv'
MODEL_NAME = 'trainedmodel.pkl'
SCORE_NAME = 'latestscore.txt'


def load_model(folder: Path | str) -> LogisticRegression:
    """
    Load a pickled model from a folder.

    Parameters
    ----------
    folder : Path or str
        Directory containing ``trainedmodel.pkl`` (e.g.,
        ``output_model_path`` or ``prod_deployment_path``).

    Returns
    -------
    LogisticRegression
        The fitted model stored in the folder.

    Raises
    ------
    FileNotFoundError
        If ``trainedmodel.pkl`` does not exist in ``folder``.
    """
    with open(Path(folder) / MODEL_NAME, 'rb') as handle:
        return pickle.load(handle)


################# Function for model scoring
def score_model(model: LogisticRegression, dataframe: pd.DataFrame,
                score_path: Path | str | None = None) -> float:
    """
    Calculate the F1 score of a model on a dataset.

    Predicts the ``exited`` column from the predictor columns of
    ``dataframe`` and compares the predictions with the actual values. The
    score is written to disk only when ``score_path`` is given, so API calls
    and drift checks can score a model without overwriting the saved
    baseline.

    Parameters
    ----------
    model : LogisticRegression
        A fitted classifier exposing ``predict``.
    dataframe : pd.DataFrame
        Data containing the predictor columns and the ``exited`` target.
    score_path : Path or str, optional
        File to write the score to (e.g.,
        ``output_model_path/latestscore.txt``). Defaults to None, meaning
        nothing is written.

    Returns
    -------
    float
        F1 score of the model's predictions, between 0 and 1.

    Raises
    ------
    KeyError
        If ``dataframe`` lacks a predictor or target column.
    """
    X, y_true = split_features_target(dataframe)
    y_pred = model.predict(X)
    score = float(f1_score(y_true, y_pred))

    if score_path is not None:
        score_path = Path(score_path)
        score_path.parent.mkdir(parents=True, exist_ok=True)
        score_path.write_text(str(score))

    return score


if __name__ == '__main__':
    trained_model = load_model(model_path)
    test_df = pd.read_csv(test_data_path / TEST_FILE)
    f1 = score_model(trained_model, test_df, model_path / SCORE_NAME)
    print(f"F1 score on {TEST_FILE}: {f1} (saved to {model_path / SCORE_NAME})")
