"""
Library of functions to predict customer churn.

Loads the bank customer data, runs exploratory data analysis, encodes
categorical features, trains a random forest and a logistic regression
model, and saves the resulting plots, reports and models to disk.

Author: Dan
Date created: 2026-11-09
"""

import os

import joblib
import matplotlib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
import shap
from sklearn.base import BaseEstimator
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import RocCurveDisplay, classification_report
from sklearn.model_selection import RandomizedSearchCV, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

# Save plots to files without opening a window (no display needed).
os.environ["QT_QPA_PLATFORM"] = "offscreen"
matplotlib.use("Agg")
sns.set()

EDA_DIR = "./images/eda"
RESULTS_DIR = "./images/results"
MODELS_DIR = "./models"
DATA_PATH = "./data/bank_data.csv"

RESPONSE = "Churn"

CAT_COLUMNS = [
    "Gender",
    "Education_Level",
    "Marital_Status",
    "Income_Category",
    "Card_Category",
]

QUANT_COLUMNS = [
    "Customer_Age",
    "Dependent_count",
    "Months_on_book",
    "Total_Relationship_Count",
    "Months_Inactive_12_mon",
    "Contacts_Count_12_mon",
    "Credit_Limit",
    "Total_Revolving_Bal",
    "Avg_Open_To_Buy",
    "Total_Amt_Chng_Q4_Q1",
    "Total_Trans_Amt",
    "Total_Trans_Ct",
    "Total_Ct_Chng_Q4_Q1",
    "Avg_Utilization_Ratio",
]

RF_PARAM_DIST = {
    "n_estimators": [200, 300],
    "max_features": ["sqrt"],
    "max_depth": [5, 8, 10],
    "min_samples_split": [5, 10],
    "min_samples_leaf": [2, 4],
    "criterion": ["gini"],
}


def create_output_directories() -> None:
    """
    Create the output directories used by the project.

    Creates ``EDA_DIR``, ``RESULTS_DIR`` and ``MODELS_DIR`` if they do not
    already exist. Existing directories are left untouched.
    """
    os.makedirs(EDA_DIR, exist_ok=True)
    os.makedirs(RESULTS_DIR, exist_ok=True)
    os.makedirs(MODELS_DIR, exist_ok=True)


def import_data(pth: str) -> pd.DataFrame:
    """
    Load the bank customer CSV and add the binary churn response column.

    Parameters
    ----------
    pth : str
        Path to the CSV file.

    Returns
    -------
    pd.DataFrame
        Customer data with an extra ``Churn`` column, set to 1 for attrited
        customers and 0 for existing customers.

    Raises
    ------
    FileNotFoundError
        If no file exists at ``pth``.
    """
    df = pd.read_csv(pth)
    df[RESPONSE] = (df["Attrition_Flag"] != "Existing Customer").astype(int)
    return df


def _save_figure(output_pth: str) -> None:
    """
    Save the current matplotlib figure and close it.

    Parameters
    ----------
    output_pth : str
        File path where the figure is saved.
    """
    plt.tight_layout()
    plt.savefig(output_pth)
    plt.close()


def perform_eda(df: pd.DataFrame) -> None:
    """
    Run exploratory data analysis and save the figures to ``EDA_DIR``.

    Saves five figures:
    - Churn distribution.
    - Customer age distribution.
    - Marital status distribution.
    - Total transaction count distribution.
    - Correlation heatmap of the numeric columns.

    Parameters
    ----------
    df : pd.DataFrame
        Customer data, as returned by ``import_data``.
    """
    create_output_directories()

    plt.figure(figsize=(20, 10))
    df[RESPONSE].hist()
    plt.title("Churn distribution")
    _save_figure(os.path.join(EDA_DIR, "churn_distribution.png"))

    plt.figure(figsize=(20, 10))
    df["Customer_Age"].hist()
    plt.title("Customer age distribution")
    _save_figure(os.path.join(EDA_DIR, "customer_age_distribution.png"))

    plt.figure(figsize=(20, 10))
    df["Marital_Status"].value_counts(normalize=True).plot(kind="bar")
    plt.title("Marital status distribution")
    _save_figure(os.path.join(EDA_DIR, "marital_status_distribution.png"))

    plt.figure(figsize=(20, 10))
    sns.histplot(df["Total_Trans_Ct"], stat="density", kde=True)
    plt.title("Total transaction count distribution")
    _save_figure(os.path.join(EDA_DIR, "total_trans_ct_distribution.png"))

    plt.figure(figsize=(20, 10))
    corr = df.select_dtypes(include="number").corr()
    sns.heatmap(corr, annot=False, cmap="Dark2_r", linewidths=2)
    plt.title("Correlation heatmap")
    _save_figure(os.path.join(EDA_DIR, "heatmap.png"))


def encoder_helper(
    df: pd.DataFrame,
    category_lst: list[str],
    response: str,
) -> pd.DataFrame:
    """
    Target-encode categorical columns with the mean of the response.

    For each column in ``category_lst``, adds a new column named
    ``<column>_<response>`` holding the mean response for that row's
    category. The original columns are kept and the input is not modified.

    Parameters
    ----------
    df : pd.DataFrame
        Data containing the categorical columns and the response column.
    category_lst : list[str]
        Names of the categorical columns to encode.
    response : str
        Name of the response column used to compute the category means.

    Returns
    -------
    pd.DataFrame
        Copy of ``df`` with one encoded column added per category.
    """
    df = df.copy()
    for category in category_lst:
        category_means = df.groupby(category)[response].mean()
        df[f"{category}_{response}"] = df[category].map(category_means)
    return df


def perform_feature_engineering(
    df: pd.DataFrame,
    response: str,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.Series, pd.Series]:
    """
    Select the model features and split the data into train and test sets.

    Keeps the columns in ``QUANT_COLUMNS`` plus the encoded
    ``<column>_<response>`` columns for ``CAT_COLUMNS``, then splits 70/30
    with a fixed random state.

    Parameters
    ----------
    df : pd.DataFrame
        Data already encoded by ``encoder_helper``.
    response : str
        Name of the response column.

    Returns
    -------
    tuple[pd.DataFrame, pd.DataFrame, pd.Series, pd.Series]
        ``(x_train, x_test, y_train, y_test)``:
        - ``x_train``: training features.
        - ``x_test``: test features.
        - ``y_train``: training response values.
        - ``y_test``: test response values.
    """
    keep_cols = QUANT_COLUMNS + [f"{col}_{response}" for col in CAT_COLUMNS]

    x_data = df[keep_cols]
    y_data = df[response]

    x_train, x_test, y_train, y_test = train_test_split(
        x_data, y_data, test_size=0.3, random_state=42
    )
    return x_train, x_test, y_train, y_test


def _report_image(
    model_name: str,
    train_report: str,
    test_report: str,
    output_pth: str,
) -> None:
    """
    Save one model's train and test classification reports as an image.

    Parameters
    ----------
    model_name : str
        Model name shown in the report titles.
    train_report : str
        Classification report on the training data.
    test_report : str
        Classification report on the test data.
    output_pth : str
        File path where the image is saved.
    """
    plt.figure(figsize=(6, 6))
    font = {"fontsize": 10}
    plt.text(0.01, 1.25, f"{model_name} Train", font,
             fontproperties="monospace")
    plt.text(0.01, 0.7, train_report, font, fontproperties="monospace")
    plt.text(0.01, 0.6, f"{model_name} Test", font,
             fontproperties="monospace")
    plt.text(0.01, 0.05, test_report, font, fontproperties="monospace")
    plt.axis("off")
    plt.savefig(output_pth, bbox_inches="tight")
    plt.close()


# The six-argument signature comes from the project template.
# pylint: disable-next=too-many-arguments,too-many-positional-arguments
def classification_report_image(
    y_train: pd.Series,
    y_test: pd.Series,
    y_train_preds_lr: np.ndarray,
    y_train_preds_rf: np.ndarray,
    y_test_preds_lr: np.ndarray,
    y_test_preds_rf: np.ndarray,
) -> None:
    """
    Save the classification reports of both models as images.

    Writes ``rf_results.png`` and ``logistic_results.png`` to
    ``RESULTS_DIR``.

    Parameters
    ----------
    y_train : pd.Series
        Training response values.
    y_test : pd.Series
        Test response values.
    y_train_preds_lr : np.ndarray
        Training predictions from the logistic regression.
    y_train_preds_rf : np.ndarray
        Training predictions from the random forest.
    y_test_preds_lr : np.ndarray
        Test predictions from the logistic regression.
    y_test_preds_rf : np.ndarray
        Test predictions from the random forest.
    """
    create_output_directories()

    _report_image(
        "Random Forest",
        classification_report(y_train, y_train_preds_rf),
        classification_report(y_test, y_test_preds_rf),
        os.path.join(RESULTS_DIR, "rf_results.png"),
    )
    _report_image(
        "Logistic Regression",
        classification_report(y_train, y_train_preds_lr),
        classification_report(y_test, y_test_preds_lr),
        os.path.join(RESULTS_DIR, "logistic_results.png"),
    )


def feature_importance_plot(
    model: RandomForestClassifier,
    x_data: pd.DataFrame,
    output_pth: str,
) -> None:
    """
    Save a bar plot of the model's feature importances, highest first.

    Parameters
    ----------
    model : RandomForestClassifier
        Fitted model with a ``feature_importances_`` attribute.
    x_data : pd.DataFrame
        Feature data whose column names label the bars.
    output_pth : str
        File path where the figure is saved.
    """
    importances = model.feature_importances_
    indices = np.argsort(importances)[::-1]
    names = [x_data.columns[i] for i in indices]

    plt.figure(figsize=(20, 5))
    plt.title("Feature Importance")
    plt.ylabel("Importance")
    plt.bar(range(x_data.shape[1]), importances[indices])
    plt.xticks(range(x_data.shape[1]), names, rotation=45, ha="right")
    _save_figure(output_pth)


def shap_summary_plot(
    model: RandomForestClassifier,
    x_data: pd.DataFrame,
    output_pth: str,
) -> None:
    """
    Save a SHAP bar summary plot for a tree-based binary classifier.

    Shows the mean absolute SHAP value of each feature, split by class
    (non-churn and churn).

    Parameters
    ----------
    model : RandomForestClassifier
        Fitted tree-based binary classifier.
    x_data : pd.DataFrame
        Feature data to explain.
    output_pth : str
        File path where the figure is saved.
    """
    explainer = shap.TreeExplainer(model)
    shap_values = explainer.shap_values(x_data)
    shap_list = [shap_values[:, :, 0], shap_values[:, :, 1]]

    shap.summary_plot(shap_list, x_data, plot_type="bar", show=False)
    # pylint wrongly infers that summary_plot never returns
    axis = plt.gca()  # pylint: disable=unreachable
    axis.set_xlabel("Mean |SHAP value| (feature importance)")
    handles, _ = axis.get_legend_handles_labels()
    axis.legend(handles, ["Non-Churn (0)", "Churn (1)"], loc="lower right")
    _save_figure(output_pth)


def roc_curve_plot(
    models: dict[str, BaseEstimator],
    x_test: pd.DataFrame,
    y_test: pd.Series,
    output_pth: str,
) -> None:
    """
    Save the ROC curves of several models in one plot.

    Parameters
    ----------
    models : dict[str, BaseEstimator]
        Mapping from the name shown in the legend to a fitted classifier.
    x_test : pd.DataFrame
        Test features.
    y_test : pd.Series
        Test response values.
    output_pth : str
        File path where the figure is saved.
    """
    plt.figure(figsize=(15, 8))
    axis = plt.gca()
    for name, model in models.items():
        RocCurveDisplay.from_estimator(
            model, x_test, y_test, name=name, ax=axis,
            curve_kwargs={"alpha": 0.8})
    _save_figure(output_pth)


def train_models(
    x_train: pd.DataFrame,
    x_test: pd.DataFrame,
    y_train: pd.Series,
    y_test: pd.Series,
) -> None:
    """
    Train the churn models and save the models, plots and reports.

    Trains a random forest tuned with randomized search and a scaled
    logistic regression, then saves:
    - Both models to ``MODELS_DIR``.
    - Classification report images, ROC curves, feature importances and
      a SHAP summary to ``RESULTS_DIR``.

    Parameters
    ----------
    x_train : pd.DataFrame
        Training features.
    x_test : pd.DataFrame
        Test features.
    y_train : pd.Series
        Training response values.
    y_test : pd.Series
        Test response values.
    """
    create_output_directories()

    cv_rfc = RandomizedSearchCV(
        estimator=RandomForestClassifier(random_state=42),
        param_distributions=RF_PARAM_DIST,
        n_iter=12,
        cv=3,
        random_state=42,
        n_jobs=-1,
        error_score="raise",
    )
    lrc = Pipeline([
        ("scaler", StandardScaler()),
        ("model", LogisticRegression(max_iter=3000)),
    ])

    cv_rfc.fit(x_train, y_train)
    lrc.fit(x_train, y_train)
    rfc = cv_rfc.best_estimator_

    joblib.dump(rfc, os.path.join(MODELS_DIR, "rfc_model.pkl"))
    joblib.dump(lrc, os.path.join(MODELS_DIR, "logistic_model.pkl"))

    classification_report_image(
        y_train,
        y_test,
        lrc.predict(x_train),
        rfc.predict(x_train),
        lrc.predict(x_test),
        rfc.predict(x_test),
    )

    roc_curve_plot({"Logistic Regression": lrc, "Random Forest": rfc},
                   x_test, y_test,
                   os.path.join(RESULTS_DIR, "roc_curve_result.png"))
    feature_importance_plot(
        rfc, x_test, os.path.join(RESULTS_DIR, "feature_importances.png"))
    shap_summary_plot(
        rfc, x_test, os.path.join(RESULTS_DIR, "shap_summary.png"))


def main() -> None:
    """
    Run the full churn pipeline.

    Loads the data, runs EDA, encodes the categorical features, splits the
    data and trains the models.
    """
    create_output_directories()

    data = import_data(DATA_PATH)
    perform_eda(data)

    data = encoder_helper(data, CAT_COLUMNS, RESPONSE)
    splits = perform_feature_engineering(data, RESPONSE)
    train_models(*splits)


if __name__ == "__main__":
    main()
