# Deploying a Scalable ML Pipeline in Production
In everything you do in your ML pipeline work, not only during development and deployment, please consider which steps - if not all - that can benefit from being automated.

## 1. Performance Testing and Preparing a Model for Production
### 1.1 Data Slicing
**Data Slicing** is when we compute the metrics of our model holding a certain feature fixed.
* [Slice Finder - Paper](https://ieeexplore.ieee.org/document/8731353)
* [Slice-based learning - Paper](https://papers.nips.cc/paper/2019/file/351869bde8b9d6ad1e3090bd173f600d-Paper.pdf)
* [Snorker Data Slicer](https://docs.snorkel.ai/docs/25.4/user-guide/data-dev/using-data-slices/)

Unit tests for data slicing enable:
* Easy reuse both pre- and post- deployment.
* Assertions on the slices to ensure key slices meet minimum performance expectations.
* Software engineering principle of automations.
* Stopping poor performance on a slice from slipping through the cracks.

**Model bias** is when a model performs in favour or against an entity in a way deemed unfair. [IBM - ML Bias](http://developer.ibm.com/articles/machine-learning-and-bias/). Data bias can come from a multitude of sources such as human error. A few examples are:
* *sampling error* - when there is a mismatch between the sample and the intended population, one cause can be too small of a sample or using a biased method of collection.
* *exclusion bias* - exclusion of a group from a survey, it could arise from survey methods (such as only using in-person surveys) or perhaps only collecting data from a platform that certain age-groups frequent when instead an all-age sample is desired.
* *recall bias* - the human error that occurs when people are asked to recall events from the past. Data could be unreliable or clouded by external perspective.
* Data bias can also be more systemic and stem from society-level errors such as unjust and unfair systems or stereotypes.
* Data bias can arise during data collection, data annotation, and/or data preprocessing. 

**Aequitas** overview:
* Aequitas can be used as webapp, CLI tool, or Python package.
* Requires model score, a binary classification, and at least one feature.
* Compute cross-tabulation using the `Group()` class.
* Compute bias using the `Bias()` class.
* Compute fairness using the `Fairness()` class.
* Lastly, use the plotting module to visualise.

**Aequitas** key features:
1. *Bias Assesment*: Aequitas offers various metrics to assess bias across different groups in the dataset, such as race, gender, age, or any other protected attribute. It helps identify whether the model predictions exhibit disparities across these groups.
2. *Fairness Evaluation*: The library provides methods for evaluating fainess based on different criteria and definitions. These criteria include disparate impact, equal opportunity, and statistical party.
3. *Group-based Analysis*: Aequitas allows users to perform group-based analyses to compare model performance and outcomes across different demographic groups. This helps identify whether the model's predictions systematically disadvantage or advantage certain groups.
4. *Visualisations*: The package offers visualitsation tools to help interpret bias assesment results. Visualisations such as group-level fairness metrics, disparity metrics, and ROC curves can provide insights into the model's fairness.
5. *Bias Mitigation Strategies*: Aequitas also includes utilities for mitigating bias in ML models. These may involve adjusting the model's predictions or retraining it with fairness constraints to ensure equitable outcomes across different groups.

Other tools:
* What-If tool
* FairLearn
* FairML

### 1.2 Model Cards
Model cards are a succinct approach for documenting the creation, use, and shortcomings of a model. They should be written such that a non-expert can understand the model card's contents. Suggested sections include:
1. *Model Details* such as who made it, type of model, training/hyperparameters details, and links to any additional documentation like a paper reference.
2. *Intended use* for the model and the intended users.
3. *Metrics* of how the model peforms. Include overall performance and also key slices. A figure or two can convey a lot.
4. *Data* including the training and validation data. How it was acquired and processed.
5. *Bias* inherent either in data or model. This could also be included in the metrics or data section.
6. *Caveats*, if there are any.

![Model Card Example](imgs/model_card_example.jpg)

References:
* [Model Cards for Model Reporting - Paper](https://arxiv.org/pdf/1810.03993)
* [Google Model Cards](https://modelcards.withgoogle.com/)
* [Udacity Model Cards](https://github.com/udacity/nd0821-c3-deploying-a-scalable-pipeline-in-prod-demos/tree/main/Performance_testing_FinalExercise)


## 2. Data and Model Versioning
Data provenance is the complete origin, movement, and manipulation of data.
* **Origin** can include not only where the data was retrieved from, but also how the dataset was generated. For example, Census data may be retrieved from an API and originally collected by the American Community Survey in a particular year.
* **Movement** may not always apply, but when it does it would encompass data that you or your team received from someone else. In other words, it's the origin plus any other jumps the data has made, e.g. data pulled from an API and moved to a company's S3 bucket for storage only to later be moved to HDFS for analysis.
* Lastly is **manipulation**. Data may come to you completely raw, and then the manipulation will be any transforms or alterations you do on the data. Alternatively, data may come to you in a baked form and the various transformations will ideally be documented. A common example in NLP is documentation on how a data set is processed such as by changing the case or removing numbers or punctuation.

Strict data regulations:
* Must keep track of data and its entire record.
* Common in government, healthcare, etc.
* Future-proofing data.
* Compliance and audits.

Data version control:
* Managing data
* Managing models
* Creating and running pipelines
* Tracking experiments

References:
* [DVC Documentation](https://doc.dvc.org/start)
* [DVC Discovering and Accessing Data]( https://doc.dvc.org/user-guide/data-management/discovering-and-accessing-data)
* [DVC Supported Storages]( https://doc.dvc.org/command-reference/remote/add#supported-storage-types)
* [DVC Data Pipelines](https://doc.dvc.org/start/data-pipelines)
* [DVC Running Pipelines]( https://doc.dvc.org/command-reference/stage/add)
* [DVC Metrics, Parameters, Plots]( https://doc.dvc.org/start/data-pipelines/metrics-parameters-plots)
* [DVC Experiments](https://doc.dvc.org/start/experiments)

### 2.1 Pipelines
Creating a pipeline:
* Pipelines are composed of stages:
    - Stages contains: dependencies/inputs, outputs, and a command that is run.
* Output of a stage can input into another to create a Direct Acyclic Graph (DAG).
    ```bash
    dvc run -n clean_data \
            -p param \
            -d clean.py \
            -d data/data.csv \
            -o data/clean_data.csv python clean.py data/data.csv
    ```
    - `-n` specifies the stage name (as defined in the `dvc.ymal`)
    - `-p` specifies the parameters (as defined in the `params.ymal`)
    - `-d` provides the required files for this stage to run.
    - `-o` specifies the output directory when the stage is completed.
* Specified parameters get stored in `params.yamal` by default.
* Specification of a pipeline is stored in `dvc.yaml`
* Pipelines can be version controlled.
    - Just version control `param.yaml` and `dvc.yaml`
* DVC Pipelines fit into your existing workflow.
    - You define data flow, DVC just tracks if files changes.
* Pipelines set us up experiment tracking.

### 2.2 Experiment Tracking
Track experiments:
* Permutations in the pipeline and track experiments.
* Pipeline needs to include metrics.
* To do this, pipeline needs to include a metric (or metrics).
    ```bash
    dvc run -n evaluate \
            -d validate.py \
            -d model.pkl \
            -M validation.json python validate.py model.pkl validation.json
    ```
* To run our experiment: `dvc exp run --set-param param=100`
* View experiments: `dvc exp show`
* Multiple experiments can be queued up and analyzed all together.

## 3. Continous Improvement (CI) & Continous Deployment (CD)
Software engineering principles:
* Automation
* Testing
* Versioning

CI/CD is a core driver of putting software engineering principles into practice.

### 3.1 Automation
It is the principle where we set up processes to do rote tasks for us routinely, such as on a schedule or when another action happens. Examples:
* Code formatters (e.g., black - never have to manually fiddle with spacing!)
* Editor features: Configure Vim to automatically remove end-of-line (EOL) whitespace when saving a file.
* Pre-commit hook: Allow us to run code, like formatters, before we commit a change. 
* Running tests in a CI pipeline.

Using automation helps you save time and reduces the risk of errors.

A related principle to automation is **Don't repeat yourself (DRY)**. While not automation per so, it's a close cousin. We write functions instead of copy and pasting or rewriting code, and with automation, we set up processes instead of needing to retype or copy commands into the development environment.

### 3.2 Testing
* Ensures code behaves as expected.
* Potentially catch edge cases.
* Ensures changes to the code don't alter behaviour unexpectedly.
* Create trust in code.

References:
* [Jeremy Jordan – Testing ML](https://www.jeremyjordan.me/testing-ml/)
* [Deep Learning Unit Tests](https://krokotsch.eu/posts/deep-learning-unit-tests/)


### 3.3 Semantic Versioning
X.Y.Z:
* X - Major version: Increment this when there are API breaking changes.
* Y - Minor version: Increment when you make backward-of-compatible changes.
* Z - Patch version: Increment when you squash bugs or make smaller features.

Example: NumPy 1.20.0 released on January 30, 2021, before that was version 1.19.2. Going from 1.19.1 to 1.19.2 there were a handful of bug fixes. To jump to 1.20.0 included entirely new functions, type annotations throughout the code base, and deprecation of some old functions. By time you read this there might even be a NumPy 1.20.1 or beyond!

![Semantic Versioning](imgs/semantic_versioning.png)

References:
* [Semantic Versioning](https://semver.org/)

### 3.4 CI
The practice of often fitting code into the overall code base. Accomplished by running our test suite and attempting to build/compile the code whenever we push changes. A robust testing suite is the backbone of a reliable continous integration procedure.

Tools:
* Jenkins
* GihHub Actions

GitHub provides many pre-built workflows (e.g., running PyTest or Flake8).

Setting up a GitHub Action is as straightforward as specififying when the action occurs, such as on a push, what sort of VM it runs on, what programs and packages it installs, and then ultimately what commands get run. Here is a portion of the template workflow for Python that GitHub provides:
```yaml
name: Python package # Name of the Action.

on: [push] # When this action runs.

jobs:
  build:

    runs-on: ubuntu-latest # Which OS this runs on, you can also build on Windows or MacOS.
    strategy:
      matrix:
        python-version: [3.6, 3.7, 3.8] # You can build against multiple Python versions.

    steps:
    - uses: actions/checkout@v2 # Calling a pre-built GitHub Action which allows your Action to access your repository.
    - name: Set up Python ${{ matrix.python-version }} # Name of an action that sets up Python.
      uses: actions/setup-python@v2 # A pre-built GitHub Action that sets up a Python environment.
      with:
        python-version: ${{ matrix.python-version }}
    - name: Install dependencies # The first step that isn't just calling another action.
      run: |
        python -m pip install --upgrade pip # Upgrade pip to the latest version.
        pip install pytest # Install pytest.
        if [ -f requirements.txt ]; then pip install -r requirements.txt; fi # If we have a requirements.txt, then install it.
    - name: Test with pytest # Final action which runs pytest. If any test fails, then this Action fails.
      run: |
        pytest
```

![Github Actions](imgs/github_actions.png)

References:
* [GiHub Actions Doc 1](https://github.com/features/actions)
* [GiHub Actions Doc 2](https://docs.github.com/en/actions)
* [GiHub Actions Example](https://github.com/actions/starter-workflows)


### 3.5 CD
The practice of making our code always deployed. Code gets verified by CI then auto-pushed into production.

Tools:
* Heroku

#### 3.5.1 Heroku
* Built on lightweight containers called dynos.
* Dynos are designed to be scalable and adaptable.
* Instructions for launching an app are contained in a Procfile.
    ```bash
    web: uvicorn main:app
    ```
References:
* [Heroku - Python]( https://devcenter.heroku.com/articles/getting-started-with-python)
* [Heroku - Dynos]( https://devcenter.heroku.com/articles/dynos)
* [Heroku – Slug Compiler]( https://devcenter.heroku.com/articles/slug-compiler)
* [Heroku - Pipelines]( https://devcenter.heroku.com/articles/pipelines)

Deployment:
* Heroku provides multiple deployment options, such as Git and Docker.
* Be mindful of your slug - the slug is your app and all of its dependencies.
    - Size limit of 500MB.
    - Can be trimmed using `.slugignore`.

App vs Pipeline:
* Pipeline is a group of Heroku apps that run the same code.
* Stages of pipeline include:
    - Development
    - Review
    - Staging
    - Production
* Used for testing the changes on an app: (e.g., developer makes PR which then creates a review app for testing. When ready, merge into main branch and deploy staging app for testing. Finally deploy to production).

## 4. API Deployment - FastAPI
### 4.1 Python Type Hinting
* Type hints are hints and not declarations.
* Provides additional functionality to the Python development.
```python
from typing import Union

def foo(a: Union[list, str], b: int = 5) -> str:
    pass
```

### 4.2 FastAPI
* Build to be fast both execution and development.
* Built for maximum flexibility.
* Run the following code: `web: uvicorn main:app --reload`. The `--reload` causes uvicorn to redeploy automatically when the code changes.

[Postman](https://www.postman.com/): Developers use this tool to design, build, test, and iterate their APIs.

Example:
`bar.py`
```python
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()

class Value(BaseModel):
    value: int

# Use POST action to send data to the server
@app.post("/{path}")
async def exercise_function(path: int, query: int, body: Value):
    return {"path": path, "query": query, "body": body}
```

`test.py`
```python
import json
from fastapi.testclient import TestClient
from bar import app

client = TestClient(app)

def test_post():
    data = json.dumps({"value": 10})
    r = client.post("/42?query=5", data=data)
    print(r.json())
    assert r.json()["path"] == 42
    assert r.json()["query"] == 5
    assert r.json()["body"] == {"value": 10}
```

**Path and Query Parameters**
```python
@app.get("/items/{item_id}")
async def get_items(item_id: int, count: int = 1):
    return {"fetch": f"Fetched {count} of {item_id}"}
```
Keep in mind the following:
* Parameters not declared in the path are automatically query parameters. 
* Path and query parameters are "naturally" strings since they appear in the endpoint URL - type hints automatically convert their types. 
* We can make query parameters optional using `Optional` from the `typing` module.

[Best Practices for API Design](https://stackoverflow.blog/2020/03/02/best-practices-for-rest-api-design/)

### 4.3 FastAPI Testing
**Local API testing**

As we saw previously, running FastAPI locally is straightforward: `uvicorn main:app --reload`. However, this is clunky and like impossible if we want to run our tests automatically in our Continous Integration framework.

Before you deploy your APIs to production, you should create and pass all the unit tests. To do so, create a new Python file in an App folder e.g., `test_main.py`, and use FastAPI's built-in testing framework by importing `TestClient`.

```python
from fastapi.testclient import TestClient

# Import our app from main.py.
from main import app

# Instantiate the testing client with our app.
client = TestClient(app)

# Write tests using the same syntax as with the requests module.
def test_api_locally_get_root():
    r = client.get("/")
    assert r.status_code == 200
```

Next, run this command to run the unit tests with `PyTest`
```bash
python -m pytest test_main.py
```

Another example:
```python
from fastapi.testclient import TestClient
from foo import app

client = TestClient(app)

def test_get_path():
    r = client.get("/items/42")
    assert r.status_code == 200
    assert r.json() == {"fetch": "Fetched 1 of 42"}

def test_get_path_query():
    r = client.get("/items/42?count=5")
    assert r.status_code == 200
    assert r.json() == {"fetch": "Fetched 5 of 42"}

def test_get_malformed():
    r = client.get("/items")
    assert r.status_code != 200
```

### 4.4 Heroku Deployment
* Built on virtualised containers called dynos.
* Stateless: does not store or cache any data.
* Processes are disposable & can be started or stopped at any time.
* Focused on a cycle of "build release, run".

Return of the Procfile:

![Procfile](imgs/procfile.png)

Definitions:
* Heroku containers -> dyno
* Heroku does not cache any data -> statelesness
* Compressed copy of your app -> slug
* Processes can be started or stopped at any time -> disposable
* File that Heroku use to launch commands on startup -> Procfile

### 4.5 References:
Udacity Examples:
* [Udacity Deployment Example 1]( https://github.com/udacity/cd0582-api-deployment-with-fastapi/tree/3-hello-world)
* [Udacity Deployment Example 2]( https://github.com/udacity/nd0821-c3-deploying-a-scalable-pipeline-in-prod-demos/tree/main/params_inputs_FastAPI)
* [Udacity Local Testing Example](https://github.com/udacity/nd0821-c3-deploying-a-scalable-pipeline-in-prod-demos/tree/main/local_api_testing)
* [Udacity ML Example]( https://github.com/udacity/nd0821-c3-deploying-a-scalable-pipeline-in-prod-demos/tree/main/API_Deployment_with_FastAPI_FinalExercise)


Local Testing:
* [FastAPI local testing doc](https://fastapi.tiangolo.com/tutorial/testing/)

Heroku:
* [Heroku Runtime Principles](https://devcenter.heroku.com/articles/runtime-principles)
* [Heroku CLI]( https://devcenter.heroku.com/articles/heroku-cli)

FastAPI:
* [FastAPI-Handling Errors]( https://fastapi.tiangolo.com/tutorial/handling-errors/)
* [FastAPI-Metadata API](https://fastapi.tiangolo.com/tutorial/metadata/#metadata-for-api)

Public APIs:
* [Public APIs]( https://github.com/public-apis/public-apis)

Pydantic:
* [Pydantic – Field Validator]( https://docs.pydantic.dev/latest/concepts/validators/#field-validators)
* [Pydantic – Field Customization]( https://docs.pydantic.dev/latest/concepts/json_schema/#field-customization)
* [Pydantic – Types]( https://docs.pydantic.dev/latest/concepts/types/#pydantic-types)
