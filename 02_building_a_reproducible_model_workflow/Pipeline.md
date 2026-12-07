# Building a Reproduciable Workflow
Your job as a data scientist is ultimately not done until there is a working model in production helping the company/organization produce the ROI it's expected to achieve.

* A model is 100% useless until it is in production.
* 70% accuracy in production is infinitely better than 90% accuracy that can't be used.
* Avoid performance drift.
* Reproducibility: The process must be transparent and repeatable.

**MLOps**: A set of practices and methods for an efficient end-to-end development and operation of performant, scalable, reliable, automated and reproduciable ML solutions in a real production setting.

[Hidden Technical Debt in ML Systems](https://proceedings.neurips.cc/paper_files/paper/2015/file/86df7dcfd896fcaf2674f757a2463eba-Paper.pdf) defined most of the problems that MLOps aim to solve around ML systems, while Kubernetes opened a universe of possibilities for scalable, real-world ML systems.

Create a clean, organised, reproduciable, end-to-end ML pipeline:
1. Transform, validate, and verify the data.
2. Run experiments, track data, code, and results.
3. Select the best performing model and promote it to production.
4. Release final pipeline and deployable model.

![ml pipeline](imgs/mlops_pipeline.png)

## 1. ML Pipeline
**ML Pipeline**: A sequence of independent, modular, and reusable components. It can be represented as a Direct Acyclic Graph (DAG).

**Components (or steps)**: Independent, reusable and modular pieces of software that receive one or more inputs and produce one or more output. They can be scripts, notebooks or other executables.

**Artifacts**: The output of a component. It can become the input of one or more subsequent components. Artifacts must be tracked and versioned.

**Training Pipeline**: Takes data as input and produces an inference artifact as output.

![artifact component](imgs/artifact_component.png)

1. **Level 0**:
    - The development target is the model.
    - Monolithic code.
    - Limited reusability / difficult refreshes.
    - Little concern for production time.
    - Data Science / platform split.
    - No monitoring in production.
    - Okay for side projects, studying new techniques, proof of concept, Kaggle competitions.
2. **Level 1**:
    - The development target is the pipeline.
    - Reusable components.
    - Code, artifact and experiment tracking.
    - Easy retrain.
    - Development / production symmetry.
    - Monitoring in production.
    - Allows rapid prototyping of other models. Easy handover. Avoid model drift. Fast to go to market.
3. **Level 2** (CI/CD):
    - The development targets are the pipeline components.
    - Continous Integration (CI): Every change in the components that passes the tests is merged automatically.
    - Continous Deployment (CD): Every change that passes the tests is released in the production pipeline.
    - Continous Training: Every time the pipeline changes or new data arrives the pipeline is automatically triggered, and the new model is released. 
    - Rapid iteration on prod pipelines and models. Easy A/B testing for changes.
    - [Google CI/CD](https://docs.cloud.google.com/architecture/mlops-continuous-delivery-and-automation-pipelines-in-machine-learning)

### 1.1 MLFLow Projects
A package of data science code that is reusable and reproduciable, based primarily on conventions. In addition, the projects component includes an API and command-line tools for running projects, making it possible to chain together into workflows. Made of 3 parts:

1. Code
2. Environment definition: specifies the dependencies of our code. Contain in a YAML file.
    ![environment yaml](imgs/environment_yaml.png)
3. Project definition: it specifies what is contained in the project and how a user should interact with the project. Contain in a YAML file.
    ![project definition yaml](imgs/project_definition_yaml.png)

Run MLFlow project:

![run mlflow project](imgs/run_mlflow_project.png)

Linking components together:

![linking componets](imgs/linking_components.png)

Components directory:

![components directory](imgs/components_directory.png)

* [Databricks ML Projects](https://learn.microsoft.com/en-us/azure/databricks/archive/mlflow/projects)
* [MLflow Projects](https://www.mlflow.org/docs/latest/ml/projects/)

### 1.2 Conda vs Docker
Isolating the environment of our ML Pipeline. To ensure reproducibility:
* Completely define dependencies.
* Run the same independently of the host environment.
* Black-Box behaviour.
* Can run on any host (Linux, Mac, or Windows).

MLflow offers 2 alternatives for isolation: conda and docker.

A container is an entire runtime environment, including the application and all its dependencies and configuration files. A container behaves exactly the same independently of the host executing it. Containers can be started very quickly, much faster than virtual machines, and consume less resources.

## 2. Data Exploration & Validation
**EDA**:
* Maximise data understanding: data types, ranges, cardinality, correlations, outliers.
* Identify and correct data problems: Missing data, uninformative features.
* Test assumptions about the problem.
* Uncover data biases: Biases in the dataset are likely to become biases in your model.

**EDA Strategy**:
1. Variable understanding.
2. Univariate analysis (histograms, distributions).
3. Bivariate analysis (correlations).
4. Anomaly detection.
5. Define strategy to fix missing values.

Use [YDataProfiling](https://docs.profiling.ydata.ai/latest/)

**Preprocessing Operations**:
* Feature reduction: discard irrelevant or uninformative features.
* Imputation: handle missing values appropriately.
* Remove duplicates: avoid redudant data points.

Example: Drop from the dataset features that are not going to be available in production.

Must be implemented in both the training pipeline and inference pipeline.

**Feature Engineering**: Transforming existing features, or generating new features by combining existing features.

**Feature Store**:
1. Centralised implementation of features.
2. Automatic computation (data freshness).
3. Feature registry: Features are discoverable and documented.
4. Batch serving ("cold").
5. Real-time serving ("hot").
6. Examples:
    - Take 2 features, say height and weight and compute a third feature as height/weight^2
    - Update features based on information contained in the user profile every time one or more users update their profile.

## 3. Data Validation
What it is?
* Equivalent of unit testing but for data.
* Validate assumptions fo data. 
* Helps avoiding garbage in / garbage out.

Useful for:
* Catch bugs in pre-processing or data.
* Changes in inputs give changes in outputs.
* Severe changes might take your modeling invalid.
* Necessary for automatic retraining. Don't want to put a biased model in production!

### 3.1 Deterministic Tests
A data test is deterministic when it verifies attributes of the data that can be measured without uncertainty. Some examples are:
* Number of columns in a dataset.
* Length of a dataset.
* Distinct values in categorical variable.
* Legal range for a numerical variable (e.g., length > 10)

Example:
```python
import pytest
import wandb
import pandas as pd

run = wandb.init()

@pytest.fixture(scope="session")
def data():

    local_path = run.use_artifact("exercise_5/preprocessed_data.csv:latest").file()
    df = pd.read_csv(local_path, low_memory=False)

    return df


def test_data_length(data):
    """
    We test that we have enough data to continue
    """
    assert len(data) > 1000


def test_number_of_columns(data):
    """
    We test that we have enough data to continue
    """
    assert data.shape[1] == 19
```

### 3.2 Non-Deterministic Tests
A test is non-deterministic when it involves measuring a quantity with intrinsic uncertainty (random variable). It probes for violation of an assumption about the data by using **Statistical Hypothesis Testing**

Typically, non-deterministic tests compare the current dataset with the previous one, or a fixed reference one. Examples:
* Mean and std dev of columns.
* Correlations between columns. and columns with target.
* Distribution of values within one or more columns.
* Outliers.

Null hypothesis represents our assumption about the data, while the alternative represents a violation of that assumption.

[Statistical Tests]:(https://docs.scipy.org/doc/scipy/reference/stats.html#statistical-tests)
* Kolmogrov Smirnov
* <mark>[TODO: add tests and for what they are for]</mark>

Example:
```python
def test_compatible_mean(sample1, sample2):
    """
    We check if the mean of the two samples is not
    significantly different
    """
    ts, p_value = scipy.stats.ttest_ind(
        sample1, sample2, equal_var=False, alternative="two-sided"
    )

    assert p_value >= 0.05, "T-test rejected the null hyp. at the 2 sigma level"
```

### 3.3 Tools
* PyTest
    ```
    tests/
    ├── conftest.py
    ├── test_group_1.py
    ├── test_group_2.py
    └── test_group_3.py
    ```
* GreatExpectations

## 4. Training, Validation and Experiment Tracking
**Inference Pipeline**: ML pipeline that contains everything that needs to run in production at inference time: a pre-processing step that transforms the data input to the data expected by the model, and then the model.

```python
from sklearn.preprocessing import StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline, make_pipeline

pipe = Pipeline(
    steps=[
        ("imputer", SimpleImputer()),
        ("scaler", StandardScaler()),
        ("model", LogisticRegression)
    ]
)

# Then use as usual:
pipe.fit(X_train, y_train)
pipe.predict(X_test)
pipe.predict_proba(X_test)
```

**An inference artifact**: It is a serialized (i.e, saved to disk) static version of the inference pipeline containing the preprocessing as well as the trained model. Examples:
* Scikit-learn Pipelines
* PyTorch Scripts - `torch.script`

`ColumnTransformer` allows you to have multiple pipelines.

![Column Transformer](imgs/column_transformer.png)

Example:
```python
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline


# Example dataframe from the sklearn docs
df = pd.DataFrame(
    {'city': ['London', 'London', 'Paris', 'Sallisaw'],
     'title': ["His Last Bow", "How Watson Learned the Trick",
               "A Moveable Feast", "The Grapes of Wrath"],
     'expert_rating': [5, 3, 4, 5],
     'user_rating': [4, 5, 4, 3],
     'click': ['yes', 'no', 'no', 'yes']})
y = df.pop("click")
X = df

# Build a Column transformer
categorical_preproc = OneHotEncoder()
text_preproc = TfidfVectorizer()
numerical_preprocessing = make_pipeline(SimpleImputer(), StandardScaler())
preproc = ColumnTransformer(
    transformers=[
        ("cat_transform", categorical_preproc, ['city']),
        ("text_transform", text_preproc, 'title'),
        ("num_transform", numerical_preprocessing, ['expert_rating', 'user_rating'])
    ],
    remainder='drop'
)
pipe = make_pipeline(preproc, LogisticRegression())
pipe.fit(X, y)
```

### 4.1 ML Experimentation
**Experiment Tracking**: The process of recording all the necessary pieces of information needed to inspect and reproduce a run. We need to track the code and its version, the dependencies and their versions, all the metrics of interests, all the produced artifacts (images, model exports, etc.), as well as the environment where the experiment runs.

Controlled chaos:
* Assume you are going to iterate a lot.
* Give yourself time.
* Be systematic: Normally, change one thing at the time.
* Nothing is lost: You learn something with every experiment.
* Perfection is the enemy of good: Be clear on your objectives and stop once you reach it.
* Nothing is fixed: data, code, hyperparameters.

Bring order:
* Version your data
* Version your code
* Track every experiment:
    - Insights on what works and what does not work.
    - Easily back out from dead ends.

### 4.2 Exporting
**Exporting** means packaging your inference pipeline/model into a format that can be saved to disk, and it is understood by downstream tools (for example, production).

[MLFlow flavours](https://www.mlflow.org/docs/latest/ml/model/#built-in-model-flavors):
* Scikit-learn
* PyTorch
* ONNX
* Generic Python Function

When generating the model export we can provide two optional but important elements:
1. A signature, which contains the input and output schema for the data. This allows downstream tools to catch obvious schema products.
2. Some input examples: these are invaluable for testing that everything works in downstream task.

MLflow will:
* Automatic: when using one of the predefined export functions, MLflow will figure out the `conda env` automatically.
* Full control: but you can overide it by using the `conda env` option.
* Docker: Once you have an export, you can transform it into a docker image with a REST API for your model.

Test what you deploy. Test your inference pipeline after the export, so you test exactly what will be used in production.


## 5. Final Pipeline, Release and Deploy
**Release**: A static copy of the code that reflects the state at a particular point in time. It has a version attached to it, and a tag. The tag can be used to restore the repository (or a local copy of the code in the repository) to the state it was when the release was cut.

**Semantic Versioning**: A common schema for versioning releases. A release version is made of 3 numbers, like 1.3.8, called respectively major, minor, and patch. The major number should be incremented for large, backward-incompatible changes. The minor number should be incremented when new features are added in a backward-compatible way. The patch number should be incremented for bug fixes and other small backward-compatible changes.

![semantic versioning](imgs/semantic_versioning.png)

Add semantic versioning in GitHub:

![semantic versioning](imgs/github_semantic_versioning.png)

```bash
# 1. Stage all changes
git add .

# 2. Commit changes
git commit -m "Release pipeline version 1.0.0"

# 3. Create an annotated tag
git tag -a 1.0.0 -m "Pipeline release 1.0.0"

# 4. Push the commit to the remote branch
git push origin main

# 5. Push the tag
git push origin 1.0.0
```

* Latency: Time for a specific inference -> Online (real-time)
* Throughput: Number of inferences per unit time -> Offline (batch)


* Data Scientists -> Experimentation, metrics
* Platform Engineers -> Speed, scaling, standardization

## 6. References
* [Udacity Course](https://github.com/udacity/nd0821-c2-build-model-workflow-exercises)
