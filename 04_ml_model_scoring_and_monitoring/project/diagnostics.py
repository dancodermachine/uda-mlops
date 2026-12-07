"""
Model and data diagnostics.

Predictions from the deployed model, summary statistics and missing-value
percentages for the ingested data, timings of the ingestion and training
steps, and a dependency version report built with pip.
"""
import json
import pickle
import re
import subprocess
import sys
import tempfile
import time
import tomllib
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pandas as pd

import ingestion
import training
from training import FEATURES


################## Load config.json and get environment variables
PROJECT_ROOT = Path(__file__).resolve().parent

with open(PROJECT_ROOT / 'config.json', 'r') as f:
    config = json.load(f)

dataset_csv_path = PROJECT_ROOT / config['output_folder_path']
prod_deployment_path = PROJECT_ROOT / config['prod_deployment_path']

DATASET_NAME = 'finaldata.csv'
MODEL_NAME = 'trainedmodel.pkl'

# Dependencies are managed by Poetry; pyproject.toml sits one level up.
PYPROJECT_FILE = PROJECT_ROOT.parent / 'pyproject.toml'


def read_ingested_data() -> pd.DataFrame:
    """
    Load the ingested dataset.

    Returns
    -------
    pd.DataFrame
        Contents of ``output_folder_path/finaldata.csv``.

    Raises
    ------
    FileNotFoundError
        If ``finaldata.csv`` does not exist (run ingestion first).
    """
    return pd.read_csv(dataset_csv_path / DATASET_NAME)


################## Function to get model predictions
def model_predictions(dataframe: pd.DataFrame) -> list[int]:
    """
    Predict attrition for every row of a dataset with the deployed model.

    Loads trainedmodel.pkl from ``prod_deployment_path`` and predicts using
    only the training predictor columns, so ``dataframe`` may still contain
    the ``corporation`` and ``exited`` columns.

    Parameters
    ----------
    dataframe : pd.DataFrame
        Data containing at least the predictor columns
        ``lastmonth_activity``, ``lastyear_activity`` and
        ``number_of_employees``.

    Returns
    -------
    list of int
        One prediction (1 = exited, 0 = stayed) per input row, in row order.

    Raises
    ------
    FileNotFoundError
        If no model has been deployed to ``prod_deployment_path``.
    KeyError
        If ``dataframe`` lacks a predictor column.
    """
    with open(prod_deployment_path / MODEL_NAME, 'rb') as handle:
        deployed_model = pickle.load(handle)

    return deployed_model.predict(dataframe[FEATURES]).tolist()


################## Function to get summary statistics
def dataframe_summary() -> list[list[str | float]]:
    """
    Calculate summary statistics for the ingested dataset.

    Computes the mean, median and standard deviation of every numeric
    column of ``finaldata.csv`` in ``output_folder_path``.

    Returns
    -------
    list of list
        One entry per numeric column, in dataset column order, with:
        - column: Name of the column.
        - mean: Mean of the column.
        - median: Median of the column.
        - std: Sample standard deviation of the column.
    """
    numeric = read_ingested_data().select_dtypes(include='number')
    stats = numeric.agg(['mean', 'median', 'std'])

    return [[column, *stats[column].astype(float).tolist()]
            for column in numeric.columns]


################## Function to check missing data
def missing_data() -> list[float]:
    """
    Measure the share of missing values in each column of the ingested data.

    NA values are detected with pandas' ``isna`` for every column of
    ``finaldata.csv``, including non-numeric ones.

    Returns
    -------
    list of float
        Percentage (0-100) of NA values per column, one element per column
        in dataset column order.
    """
    data = read_ingested_data()
    na_percent = data.isna().mean() * 100

    return na_percent.astype(float).tolist()


################## Function to get timings
def _seconds_to_run(step: Callable[[], Any]) -> float:
    """
    Time a single call of a function.

    Parameters
    ----------
    step : callable
        Function taking no arguments to run once.

    Returns
    -------
    float
        Wall-clock seconds the call took.
    """
    start = time.perf_counter()
    step()
    return time.perf_counter() - start


def execution_time() -> list[float]:
    """
    Time the data ingestion and model training steps.

    Both steps are redirected to a temporary folder while being timed, so
    timing never overwrites the real ingested data or trained model. The
    original output paths are restored afterwards, even if a step fails.

    Returns
    -------
    list of float
        Two timings in seconds:
        - Data ingestion (``ingestion.merge_multiple_dataframe``).
        - Model training (``training.train_model``).
    """
    saved_paths = (ingestion.output_folder_path,
                   training.dataset_csv_path, training.model_path)

    with tempfile.TemporaryDirectory() as scratch:
        scratch = Path(scratch)
        ingestion.output_folder_path = scratch
        training.dataset_csv_path = scratch
        training.model_path = scratch
        try:
            timings = [_seconds_to_run(ingestion.merge_multiple_dataframe),
                       _seconds_to_run(training.train_model)]
        finally:
            (ingestion.output_folder_path,
             training.dataset_csv_path, training.model_path) = saved_paths

    return timings


################## Function to check dependencies
def _normalise(name: str) -> str:
    """
    Normalise a package name so differently written names compare equal.

    Parameters
    ----------
    name : str
        Package name as written anywhere (e.g., "Scikit_Learn").

    Returns
    -------
    str
        Lower-case name with runs of "-", "_" and "." replaced by a single
        "-" (e.g., "scikit-learn").
    """
    return re.sub(r'[-_.]+', '-', name).lower()


def _declared_dependencies() -> list[str]:
    """
    Read the dependency names declared in the Poetry project.

    Both the PEP 621 ``[project] dependencies`` list and the legacy
    ``[tool.poetry.dependencies]`` table are read; the ``python`` entry of
    the latter is skipped. Version constraints are stripped and each
    package appears once.

    Returns
    -------
    list of str
        Package names (e.g., ["pandas", "scikit-learn"]).

    Raises
    ------
    FileNotFoundError
        If pyproject.toml cannot be found next to the project folder.
    """
    with open(PYPROJECT_FILE, 'rb') as handle:
        pyproject = tomllib.load(handle)

    specs = list(pyproject.get('project', {}).get('dependencies', []))
    poetry_deps = (pyproject.get('tool', {}).get('poetry', {})
                   .get('dependencies', {}))
    specs += [name for name in poetry_deps if name.lower() != 'python']

    names: dict[str, str] = {}
    for spec in specs:
        name = re.match(r'[A-Za-z0-9._-]+', spec).group(0)
        names.setdefault(_normalise(name), name)
    return list(names.values())


def _pip_versions(*extra_args: str) -> dict[str, dict[str, str]]:
    """
    Query pip for package versions in the current interpreter.

    Runs ``python -m pip list --format=json`` with the interpreter executing
    this script, so the result reflects the active (Poetry) environment.
    The command is read-only; nothing is installed or upgraded.

    Parameters
    ----------
    *extra_args : str
        Additional ``pip list`` options (e.g., "--outdated").

    Returns
    -------
    dict of str to dict
        pip's JSON row for each package, keyed by normalised package name.
        Rows contain "name" and "version", plus "latest_version" when
        "--outdated" is passed.

    Raises
    ------
    subprocess.CalledProcessError
        If the pip command exits with an error.
    """
    output = subprocess.run(
        [sys.executable, '-m', 'pip', 'list', '--format=json', *extra_args],
        capture_output=True, text=True, check=True).stdout
    return {_normalise(row['name']): row for row in json.loads(output)}


def _pip_latest_version(package: str) -> str | None:
    """
    Ask pip for the newest version of a package on the package index.

    Used for packages that are not installed, which ``pip list --outdated``
    does not cover. Runs the read-only ``pip index versions`` command.

    Parameters
    ----------
    package : str
        Package name (e.g., "seaborn").

    Returns
    -------
    str or None
        Newest available version, or None if pip cannot determine it (e.g.,
        no network access or an unknown package).
    """
    result = subprocess.run(
        [sys.executable, '-m', 'pip', 'index', 'versions', package, '--json'],
        capture_output=True, text=True)
    if result.returncode != 0:
        return None
    try:
        return json.loads(result.stdout).get('latest')
    except json.JSONDecodeError:
        return None


def outdated_packages_list() -> pd.DataFrame:
    """
    Report the installed and latest versions of each project dependency.

    Dependency names come from the Poetry ``pyproject.toml``; installed and
    newest available versions come from pip. Packages that are up to date
    show the same value in both version columns.

    Returns
    -------
    pd.DataFrame
        One row per dependency with:
        - module: Package name as declared in pyproject.toml.
        - installed_version: Version installed, or "not installed".
        - latest_version: Newest version on the package index, or
          "unknown" if it cannot be determined.

    Raises
    ------
    subprocess.CalledProcessError
        If a pip command exits with an error.
    """
    installed = _pip_versions()
    outdated = _pip_versions('--outdated')

    rows = []
    for package in _declared_dependencies():
        key = _normalise(package)
        current = installed.get(key, {}).get('version')
        latest = outdated.get(key, {}).get('latest_version', current)
        if latest is None:  # not installed, so not covered by --outdated
            latest = _pip_latest_version(package)
        rows.append({'module': package,
                     'installed_version': current or 'not installed',
                     'latest_version': latest or 'unknown'})

    return pd.DataFrame(rows,
                        columns=['module', 'installed_version',
                                 'latest_version'])
