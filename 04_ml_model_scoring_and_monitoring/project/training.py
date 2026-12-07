"""
Model training step.

Loads the ingested dataset (``finaldata.csv``), fits the attrition-risk
logistic regression model and saves it as ``trainedmodel.pkl``.
"""
import json
import pickle
from pathlib import Path

import pandas as pd
from sklearn.linear_model import LogisticRegression


################### Load config.json and get path variables
PROJECT_ROOT = Path(__file__).resolve().parent

with open(PROJECT_ROOT / 'config.json', 'r') as f:
    config = json.load(f)

dataset_csv_path = PROJECT_ROOT / config['output_folder_path']
model_path = PROJECT_ROOT / config['output_model_path']

DATASET_NAME = 'finaldata.csv'
MODEL_NAME = 'trainedmodel.pkl'

FEATURES = ['lastmonth_activity', 'lastyear_activity', 'number_of_employees']
TARGET = 'exited'


def split_features_target(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.Series]:
    """
    Separate the predictor columns from the target column.

    The ``corporation`` identifier is left out because it is not used as a
    predictor; any other extra columns are ignored as well.

    Parameters
    ----------
    df : pd.DataFrame
        Dataset containing at least the columns in ``FEATURES`` and
        ``TARGET``.

    Returns
    -------
    tuple of (pd.DataFrame, pd.Series)
        - X: the predictor columns ``lastmonth_activity``,
          ``lastyear_activity`` and ``number_of_employees``.
        - y: the ``exited`` target column (1 = exited, 0 = stayed).

    Raises
    ------
    KeyError
        If any of the required columns is missing from ``df``.
    """
    return df[FEATURES], df[TARGET]


def build_model() -> LogisticRegression:
    """
    Create the untrained attrition-risk classifier.

    Uses the logistic regression configuration supplied in the project
    starter file, so results are comparable across runs. The starter's
    ``penalty='l2'`` is expressed as ``l1_ratio=0``, because scikit-learn
    1.8 deprecated ``penalty``; the fitted model is the same.

    Returns
    -------
    LogisticRegression
        An unfitted scikit-learn logistic regression model.
    """
    return LogisticRegression(C=1.0, class_weight=None, dual=False,
                              fit_intercept=True, intercept_scaling=1,
                              l1_ratio=0, max_iter=100, n_jobs=None,
                              random_state=0,
                              solver='liblinear', tol=0.0001, verbose=0,
                              warm_start=False)


################# Function for training the model
def train_model() -> Path:
    """
    Train the model on the ingested data and save it to disk.

    Reads ``finaldata.csv`` from ``output_folder_path``, fits the logistic
    regression on the predictor columns and pickles the fitted model to
    ``output_model_path/trainedmodel.pkl``, creating the folder if needed.

    Returns
    -------
    Path
        Location of the saved ``trainedmodel.pkl`` file.

    Raises
    ------
    FileNotFoundError
        If ``finaldata.csv`` does not exist (run ingestion first).
    """
    data = pd.read_csv(dataset_csv_path / DATASET_NAME)
    X, y = split_features_target(data)

    model = build_model()
    model.fit(X, y)

    model_path.mkdir(parents=True, exist_ok=True)
    model_file = model_path / MODEL_NAME
    with open(model_file, 'wb') as out:
        pickle.dump(model, out)

    return model_file


if __name__ == '__main__':
    print(f"Trained model saved to {train_model()}")
