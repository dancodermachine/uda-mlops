"""
Tests and logging for the churn_library module.

Each test receives the churn_library function it checks, runs it on the
bank data and asserts that it returns or saves the expected output.
Successes and failures are written to ./logs/churn_library.log.

Run with:  python churn_script_logging_and_tests.py

Author: Dan
Date created: 2026-11-09
"""

import logging
import os
from collections.abc import Callable

import pandas as pd

import churn_library as cls

LOGS_DIR = "./logs"
LOG_FILE = os.path.join(LOGS_DIR, "churn_library.log")
DATA_PATH = "./data/bank_data.csv"

os.makedirs(LOGS_DIR, exist_ok=True)

logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    filemode="w",
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

EDA_IMAGES = [
    "churn_distribution.png",
    "customer_age_distribution.png",
    "marital_status_distribution.png",
    "total_trans_ct_distribution.png",
    "heatmap.png",
]

RESULT_IMAGES = [
    "rf_results.png",
    "logistic_results.png",
    "roc_curve_result.png",
    "feature_importances.png",
    "shap_summary.png",
]

MODEL_FILES = ["rfc_model.pkl", "logistic_model.pkl"]


def _remove_files(directory: str, file_names: list[str]) -> None:
    """
    Delete leftover files so a test can't pass on outputs from a past run.

    Parameters
    ----------
    directory : str
        Folder to clean.
    file_names : list[str]
        Names of the files to delete. Files that don't exist are skipped.
    """
    for name in file_names:
        path = os.path.join(directory, name)
        if os.path.isfile(path):
            os.remove(path)


def _assert_files_exist(directory: str, file_names: list[str]) -> None:
    """
    Assert that every file in ``file_names`` exists in ``directory``.

    Parameters
    ----------
    directory : str
        Folder to look in.
    file_names : list[str]
        Names of the files expected in the folder.

    Raises
    ------
    AssertionError
        If any of the files is missing. The message lists the missing files.
    """
    missing = [
        name for name in file_names
        if not os.path.isfile(os.path.join(directory, name))
    ]
    assert not missing, f"Missing files in {directory}: {missing}"


def test_import(import_data: Callable[[str], pd.DataFrame]) -> None:
    """
    Test that ``import_data`` loads a non-empty DataFrame.

    Parameters
    ----------
    import_data : Callable[[str], pd.DataFrame]
        Function that loads the CSV at a given path.

    Raises
    ------
    FileNotFoundError
        If the data file does not exist.
    AssertionError
        If the loaded DataFrame has no rows or no columns.
    """
    try:
        df = import_data(DATA_PATH)
        logger.info("Testing import_data: SUCCESS")

    except FileNotFoundError as err:
        logger.error("Testing import_data: FAILED - the file wasn't found")
        raise err

    try:
        assert df.shape[0] > 0
        assert df.shape[1] > 0

    except AssertionError as err:
        logger.error(
            "Testing import_data: FAILED - the file doesn't appear to have rows "
            "and columns")
        raise err


def test_eda(perform_eda: Callable[[pd.DataFrame], None]) -> None:
    """
    Test that ``perform_eda`` saves every expected EDA image.

    Old images are deleted first so the test only passes if this run
    creates them.

    Parameters
    ----------
    perform_eda : Callable[[pd.DataFrame], None]
        Function that runs EDA on a DataFrame and saves the figures.

    Raises
    ------
    Exception
        Any error raised while running EDA, or an ``AssertionError`` if an
        image is missing. The error is logged before being re-raised.
    """
    try:
        df = cls.import_data(DATA_PATH)
        _remove_files(cls.EDA_DIR, EDA_IMAGES)
        perform_eda(df)

        _assert_files_exist(cls.EDA_DIR, EDA_IMAGES)
        logger.info("Testing perform_eda: SUCCESS")

    except Exception as err:
        logger.error("Testing perform_eda: FAILED - %s", err)
        raise err


def test_encoder_helper(
    encoder_helper: Callable[[pd.DataFrame, list[str], str], pd.DataFrame],
) -> None:
    """
    Test that ``encoder_helper`` adds complete encoded columns.

    Checks that one ``<column>_<response>`` column is added per category,
    that the encoded columns have no nulls, and that no rows are lost.

    Parameters
    ----------
    encoder_helper : Callable[[pd.DataFrame, list[str], str], pd.DataFrame]
        Function that encodes the categorical columns of a DataFrame.

    Raises
    ------
    Exception
        Any error raised while encoding, or an ``AssertionError`` if a check
        fails. The error is logged before being re-raised.
    """
    try:
        df = cls.import_data(DATA_PATH)

        assert cls.RESPONSE in df.columns, "response column is missing"

        encoded_df = encoder_helper(df, cls.CAT_COLUMNS, cls.RESPONSE)

        expected_cols = [f"{col}_{cls.RESPONSE}" for col in cls.CAT_COLUMNS]
        missing = [col for col in expected_cols
                   if col not in encoded_df.columns]
        assert not missing, f"encoded columns missing: {missing}"
        assert encoded_df[expected_cols].notnull().all().all(), \
            "encoded columns contain null values"
        assert len(encoded_df) == len(df), "row count changed"

        logger.info("Testing encoder_helper: SUCCESS")

    except Exception as err:
        logger.error("Testing encoder_helper: FAILED - %s", err)
        raise err


def test_perform_feature_engineering(
    perform_feature_engineering: Callable[
        [pd.DataFrame, str],
        tuple[pd.DataFrame, pd.DataFrame, pd.Series, pd.Series],
    ],
) -> None:
    """
    Test that ``perform_feature_engineering`` returns a valid split.

    Checks that the splits are non-empty, that features and responses have
    matching lengths, that no rows are lost, that train and test share the
    same columns, and that the response column is not among the features.

    Parameters
    ----------
    perform_feature_engineering : Callable
        Function with signature ``(pd.DataFrame, str)`` that splits encoded
        data into ``(x_train, x_test, y_train, y_test)``.

    Raises
    ------
    Exception
        Any error raised while splitting, or an ``AssertionError`` if a
        check fails. The error is logged before being re-raised.
    """
    try:
        df = cls.import_data(DATA_PATH)
        df = cls.encoder_helper(df, cls.CAT_COLUMNS, cls.RESPONSE)

        x_train, x_test, y_train, y_test = perform_feature_engineering(
            df, cls.RESPONSE)

        assert len(x_train) > 0 and len(x_test) > 0, "empty X split"
        assert len(x_train) == len(y_train), "x_train/y_train size mismatch"
        assert len(x_test) == len(y_test), "x_test/y_test size mismatch"
        assert len(x_train) + len(x_test) == len(df), "rows lost in split"
        assert list(x_train.columns) == list(x_test.columns), \
            "train and test columns differ"
        assert cls.RESPONSE not in x_train.columns, \
            "response column leaked into features"

        logger.info("Testing perform_feature_engineering: SUCCESS")

    except Exception as err:
        logger.error("Testing perform_feature_engineering: FAILED - %s", err)
        raise err


def test_train_models(
    train_models: Callable[
        [pd.DataFrame, pd.DataFrame, pd.Series, pd.Series], None
    ],
) -> None:
    """
    Test that ``train_models`` saves every expected model and result image.

    Old models and images are deleted first so the test only passes if this
    run creates them.

    Parameters
    ----------
    train_models : Callable
        Function that trains the models from
        ``(x_train, x_test, y_train, y_test)`` and saves the outputs.

    Raises
    ------
    Exception
        Any error raised while training, or an ``AssertionError`` if a model
        or image is missing. The error is logged before being re-raised.
    """
    try:
        df = cls.import_data(DATA_PATH)
        df = cls.encoder_helper(df, cls.CAT_COLUMNS, cls.RESPONSE)
        x_train, x_test, y_train, y_test = cls.perform_feature_engineering(
            df, cls.RESPONSE)

        _remove_files(cls.MODELS_DIR, MODEL_FILES)
        _remove_files(cls.RESULTS_DIR, RESULT_IMAGES)
        train_models(x_train, x_test, y_train, y_test)

        _assert_files_exist(cls.MODELS_DIR, MODEL_FILES)
        _assert_files_exist(cls.RESULTS_DIR, RESULT_IMAGES)

        logger.info("Testing train_models: SUCCESS")

    except Exception as err:
        logger.error("Testing train_models: FAILED - %s", err)
        raise err


if __name__ == "__main__":
    test_import(cls.import_data)
    test_eda(cls.perform_eda)
    test_encoder_helper(cls.encoder_helper)
    test_perform_feature_engineering(cls.perform_feature_engineering)
    test_train_models(cls.train_models)

    print("Tests completed. Check logs for details.")
