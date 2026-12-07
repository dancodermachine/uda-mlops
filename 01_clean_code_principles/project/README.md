# Predict Customer Churn

Project **Predict Customer Churn** of ML DevOps Engineer Nanodegree (Udacity)

**Repository platform:** GitHub. The code is hosted and version-controlled in
a GitHub repository, in the `01_clean_code_principles/project/` folder. That
repository is the source of truth for the project's history, issues and
changes.

> **Note:** `github.com/example-user/uda-mlops` used in this README is a
> dummy URL for this project only. Replace `example-user` with the real
> GitHub account name.


## Project Description

Banks lose revenue when credit card customers close their accounts ("churn").
This project predicts which customers are likely to churn, so the bank can
reach out to them before they leave.

The starting point was an exploratory notebook (`churn_notebook.ipynb`). It has
been refactored into a tested, logged and PEP 8 compliant Python library that
runs the whole machine learning pipeline from the command line:

1. **Load** the customer data and create a binary `Churn` target.
2. **Explore** the data and save EDA plots.
3. **Encode** each categorical column as the churn rate of its category.
4. **Split** the data into training (70%) and test (30%) sets.
5. **Train** two models and save them to disk.
6. **Evaluate** the models and save classification reports, ROC curves,
   feature importances and a SHAP summary.

Two models are trained:

- **Random forest**, tuned with `RandomizedSearchCV` (12 parameter sets,
  3-fold cross-validation).
- **Logistic regression**, with the features standardised by `StandardScaler`
  in a scikit-learn `Pipeline`.

---

## Files and Data Description

```
.
├── churn_library.py                   # pipeline functions
├── churn_script_logging_and_tests.py  # tests and logging
├── churn_notebook.ipynb               # original exploratory notebook
├── data/
│   └── bank_data.csv                  # input dataset
├── images/
│   ├── eda/                           # EDA plots (generated)
│   └── results/                       # model evaluation plots (generated)
├── logs/                              # test log (generated)
├── models/                            # trained models (generated)
├── pyproject.toml / poetry.lock       # dependencies
└── README.md
```

### Main Files

- `churn_library.py`
  Library of functions that make up the churn pipeline: `import_data`,
  `perform_eda`, `encoder_helper`, `perform_feature_engineering`,
  `classification_report_image`, `feature_importance_plot` and `train_models`,
  plus small plotting helpers. Running it as a script runs the full pipeline.

- `churn_script_logging_and_tests.py`
  Unit tests for the library functions. Each test runs one function, checks
  its output with `assert` statements, and writes the result to
  `logs/churn_library.log`.

- `churn_notebook.ipynb`
  The original notebook the library was refactored from. It is kept for
  reference and is not needed to run the project.

---

### Data

- `data/bank_data.csv`
  Customer data from a bank: 10,127 customers, one row each.

  - **Target:** `Attrition_Flag` ("Existing Customer" or "Attrited Customer").
    It is converted to `Churn` (1 = attrited, 0 = existing). About 16% of
    customers churned, so the classes are imbalanced.
  - **Categorical features (5):** `Gender`, `Education_Level`,
    `Marital_Status`, `Income_Category`, `Card_Category`.
  - **Numeric features used (14):** `Customer_Age`, `Dependent_count`,
    `Months_on_book`, `Total_Relationship_Count`, `Months_Inactive_12_mon`,
    `Contacts_Count_12_mon`, `Credit_Limit`, `Total_Revolving_Bal`,
    `Avg_Open_To_Buy`, `Total_Amt_Chng_Q4_Q1`, `Total_Trans_Amt`,
    `Total_Trans_Ct`, `Total_Ct_Chng_Q4_Q1`, `Avg_Utilization_Ratio`.
  - `CLIENTNUM` (customer ID) and the unnamed index column are not used as
    features.

---

### Output Directories

After running the project, outputs will be saved to:

- EDA images → `images/eda/`
- Model results → `images/results/`
- Models → `models/`
- Logs → `logs/churn_library.log`

The folders are created automatically if they don't exist.

---

## Running the Files

### 0. Get the code and install the dependencies

Clone the repository from GitHub and go into the project folder:

```bash
git clone https://github.com/example-user/uda-mlops.git  # dummy URL, see note at the top
cd uda-mlops/01_clean_code_principles/project
```

The project uses Python 3.14 and [Poetry](https://python-poetry.org/).
Run all commands from this `project/` folder, because the file paths are
relative to it.

```bash
poetry install --no-root
```

### 1. Run the Pipeline

```bash
poetry run python churn_library.py
```

This runs the full pipeline: it loads `data/bank_data.csv`, saves the EDA
plots, encodes the categorical columns, splits the data, trains both models,
then saves the models and evaluation images. Training takes about a minute.

---

### 2. Run Tests and Logging

```bash
poetry run python churn_script_logging_and_tests.py
```

The script tests each library function in turn:

| Test | What it checks |
|---|---|
| `test_import` | The CSV loads and the dataframe has rows and columns. |
| `test_eda` | All 5 EDA plots are saved to `images/eda/`. |
| `test_encoder_helper` | The `Churn` column exists, and a `<column>_Churn` column with no missing values is added for each categorical column. |
| `test_perform_feature_engineering` | The train and test splits are not empty, `X` and `y` sizes match, no rows are lost, and `Churn` is not among the features. |
| `test_train_models` | Both model files and all 5 result images are saved. |

Before checking for files, the tests delete any outputs from earlier runs, so
a test can only pass if the function created them again.

Each result is written to `logs/churn_library.log`: `INFO` for a passed test
and `ERROR` with the reason for a failed one. A failing test also stops the
script with the error. The log file is overwritten on each run. Example:

```
2026-11-09 11:42:40,880 - __main__ - INFO - Testing import_data: SUCCESS
2026-11-09 11:42:42,704 - __main__ - INFO - Testing perform_eda: SUCCESS
2026-11-09 11:42:42,733 - __main__ - INFO - Testing encoder_helper: SUCCESS
2026-11-09 11:42:42,762 - __main__ - INFO - Testing perform_feature_engineering: SUCCESS
2026-11-09 11:43:55,550 - __main__ - INFO - Testing train_models: SUCCESS
```

### 3. Check code quality (optional)

```bash
poetry run pylint churn_library.py churn_script_logging_and_tests.py
```

Both files score 10.00/10.

---

## Expected Outputs

- **Models**
  - `models/rfc_model.pkl` – best random forest from the search
  - `models/logistic_model.pkl` – scaler and logistic regression pipeline

- **EDA plots** in `images/eda/`
  - `churn_distribution.png` – number of churned and existing customers
  - `customer_age_distribution.png` – histogram of customer age
  - `marital_status_distribution.png` – share of each marital status
  - `total_trans_ct_distribution.png` – total transaction count with a
    density curve
  - `heatmap.png` – correlation between the numeric columns

- **Model evaluation plots** in `images/results/`
  - `rf_results.png` – random forest classification report (train and test)
  - `logistic_results.png` – logistic regression classification report
    (train and test)
  - `roc_curve_result.png` – ROC curves of both models on the test set
  - `feature_importances.png` – random forest feature importances
  - `shap_summary.png` – mean SHAP value per feature for each class

- **Logs**
  - `logs/churn_library.log`

On the test set, the random forest reached a ROC AUC of 0.99 and an accuracy of
0.95. The logistic regression reached a ROC AUC of 0.92.

---

## Notes

- **Logging:** only the test script writes logs. The library itself does not
  log, so it can be imported without side effects.
- **Dataset assumptions:** the CSV must have the columns listed above, and
  `Attrition_Flag` must use the value "Existing Customer" for customers who
  stayed. Every other value is counted as churn.
- **Encoding leakage:** as in the original notebook, the category churn rates
  are computed on the full dataset before the train/test split, so the test
  set slightly influences the encoded features. Computing them on the
  training set only would give a fairer test score.
- **Class imbalance:** only about 16% of customers churned. Neither model
  corrects for this, which explains why the recall for churners (0.76 for the
  random forest) is lower than for existing customers.
- **Reproducibility:** the split, the random forest and the parameter search
  all use `random_state=42`.
- **Headless plotting:** matplotlib uses the non-interactive `Agg` backend, so
  the plots are saved to files and no window is opened.
