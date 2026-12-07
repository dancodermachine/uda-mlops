# ML Model Scoring & Monitoring

## 1. Model Training & Deployment
* Automated Ingestion
    - Data Ingestion: The process of finding, reading, aggregating, cleaning, and outputting training data.
* Record Keeping
    - Name and location of every file you read as a source.
    - Date when you perform data ingestion.
    - Datasets you worked with.
    - Name and location of the final output file you wrote.
    - Others (e.g., duplicates, # formatting changes you made).
* Re-training & Deployment:
    - Train ML models using ingested data.
    - Export the trained models to production environments.
* Edge Cases: Comparisons & Big Data
    - Advanced comparisons of 2 datasets.
    - Big Data - distributed across multiple machines.

### 1.1 Cron Jobs
* Linux machines have a file called **cron tab**.
* Every line on the crontab file contains a **cron job**.
* Cron jobs enable you to schedule commands to run.
    - Any time of day/day of the week.
    - Regular recurrence (every day, twice a day, once a week, ...)
* Run any command, specially Python scripts.
* Good script + cron job = no manula intervention.
* `crontab -e` opens a file to list all crontab entries to jobs.
* Example:
    - `o	59 12 * * * python3 /home/bradfordtuckield/Downloads/demo1.py`
    - Minute, hour, date of month, day of the week, and a month.
    - Asterik means -> run at every interval (e.g., in the minute field, * means “every minute”).
    - Run our script at 12:59 once per day.
Setting up cron jobs is the best way to automate any processes.

Steps:
1. You can open your workspace and make sure that the cron service is running as follows:
```bash
service cron start
```
2. Next, you can open your machine's crontab:
```bash
crontab -e
```
3. After the crontab is open, you can add cron jobs to it. Each cron job is exactly one line long (e.g., run on Fridays, once per hour at 59 minutes past every hour)
```bash
59 * * * 5 python /home/workspace/L2/demo1/crondemo.py
```

References:
* [Cron Job - Editor]( https://crontab.guru/)
* [Cron Job - Blog](https://www.hostinger.com/tutorials/cron-job)

### 1.2 Data Comparsion
Advanced Code Comparisons:
```python
df_all = df1.merge(df2.drop_duplicates(),
                   on=['col1','col2'],
                   how='outer', 
                   indicator=True)
```

![Data Comparison](imgs/merge_indicator.png)

## 2. Model Scoring & Model Drift
There are a few things that can cause model performance to decrease over time:
* **Changes in the target variable**: in the example illustrated above, you can see a hypothetical ML model predicting house prices. When prices change, as they do almost constantly, a previously trained model will become less accurate, and obsolete.
* **Changes in the predictor variable**: if the model was trained to predict prices of houses with 2 or 3 bedrooms, but builders start to build houses with 4 or 5 bedrooms, it's possible that the model will perform worse because the predictor variable is outside the range where the model was trained.
* **Changes in the relationship between predictor and target**: many factors, such as utility prices, changing tastes, and new technology, can cause the relationship between predictors and targets to change, which can make models perform worse.

The world is always changing. Changes in the world can cause models to perform worse over time - in other words, it can cause models to drift. You need to constantly check for model drift, and retrain and re-deploy your models whenever drift occurs.

### 2.1 Model Scoring
**Automatic Scoring**: Reading data and models, making predictions, and comparing predictions to actual values. All automatically.
* Define expectations of performance.
* Check for model drift.
* Automation makes it easy.

**Recording Scores**: Keeping records of model records in persistent storage in a workspace or server.
* Required for detecting model drift.
* Required for comparing models.
* Important for historical analysis.

|   | metric | version | score |
|---|--------|---------|-------|
| 0 | r2     | 1       | 0.1   |


### 2.2. Model Drift
**Model Drift**: Check whether the model performs as well on the latest data as it did on previous data.

#### 2.2.1 Parametric Significance Test
Calculate the mean and standard deviation of all previous model scores. If the newest model score is worse than 2 standard deviations away from the mean, model drift has occurred.

![Parametric Significance Test](imgs/parametric_significance_test.png)

```python
secondtest = newf1 < np.mean(f1list) - 2*np.std(f1list)
print(secondtest)
```

Disadvantages:
* Requires data to be in standard distribution (like a bell curve).
* Sensitive to outliers.

#### 2.2.2 Non-parametric Outlier Test
Measure how far a score is away from the mean of all previous scores. Model drift happens when new model score is an outlier and is worse than previous scores. Advantages:
* Doesn't have any requirements for data distributions.
* Interquartile range (IQR) = q75 - q25
* Not sensitive to outliers.

![Non-parametric Outlier Test](imgs/non_parametric_outlier_test.png)

```python
iqr = np.quantile(f1list, 0.75) - np.quantile(f1list, 0.25)
thirdtest = newf1 < np.quantile(f1list, 0.25) - iqr * 1.5
print(thirdtest)
```

#### 2.2.3 Edge Cases - Hypothesis Testing
Statistical methods for testing differences between recent scores and historic scores.

Use t-test to compare the 2 sets of scores (p<0.05).
* p-value: a numerical result from t-test used to determine whether 2 sets of numbers differ.
* statistical significance: a concept describing the degree of evidence that 2 sets differ.


[Evidently](https://github.com/evidentlyai/evidently) helps analyze and track data and ML model quality throughout the model lifecycle. You can think of it as an evaluation layer that fits into the existing ML stack.

## 3. Diagnosing & Fixing Operational Problems
Operational issues:
* **Missing data**: when you ingest new data, you may find that some entries are missing. Missing data can cause your model to make inaccurate predictions.
* **Unstable data**: you may find that the data is not stable, that its values and means have changed substantially. Unstable data can also lead to inaccurate predictions.
* **Timing problems**: some parts of your project may suddenly have delays and timing problems. This can cause your predictions to arrive late or not arrive at all.
* **Dependency issues**: some modules that your code depends on may be outdated or buggy. This can cause your model to make inaccurate or useless predictions.

### 3.1 Process Timing
Measure the timing of your project’s ML processes.

![Timing](imgs/timing.png)

```python
import timeit

starttime = timeit.default_timer()
#[code for any process you want to time]
timing=timeit.default_timer() - starttime
```

* **Latency**: It refers to the time delay in a program or the amount of time one part of your program has to wait for another part. If your processes take long time to execute, it can cause latency in your project, and this could cause problems.
* **timestamp**: A timestamp is a representation of a specific date and time in a standard format. Modules related to time and timing often record timestamps to keep track of when processes begin and end.
* `timeit`: the name of the module that we've used as a timer.

The method used to run terminal commands from a Python script: `os.system()`

### 3.2 Integrity & Stability
Diagnose integrity and stability issues in data. Ensuring that data remains populated, clean, and stable.

* **Data Integrity**: When data is missing or invalid, we say that there's data integrity issue. Solve it by:
    - Remove all rows with NA values.
    - Data imputation: replacing NA values with educated guesses.
        - Zero Imputation: The simplest way to make guesses about data is to simply guess that all missing values are equal to zero. This is simple and easy, although it's rarely highly accurate. 
        - Mean Imputation: You can take the means of every column of your data, and set every missing entry to be equal to the mean of the column where it appears.
        - Mode Imputation.
        - Regression Imputation: You can use linear regression to predict the value of each missing data entry, and replace every missing entry with the regression prediction.
    - Pandas useful functions:
        - `mean()`
        - `isna()`
        - `sum()`
        - `.index`
        - `len()`


* **Data Stability**: When data contains values that are different from what we expect, we say there's data stability issue. Solve it by:
    - Retrain and deploy your model using the new data.
    - Consider increasing the frequency of retraining and redeployment.

* If there is substantial data drift then you should reweigh samples in the training data, giving more importance to newer patterns.
* Identify new segments where the model fails, and create a different model for it. Consider using an ensemble of several models for different segments of the data.
* Change the prediction target. For example, switch from weekly to daily forecast or replace the regression model with classification into categories from "high" to "low."
* Pick a different model architecture to account for ongoing drift. You can consider incremental or online learning, where the model continuously adapts to new data.
* Apply domain adaptation strategies. There are a number of approaches to help the model better generalize to a new target domain.

![Integrity & Stability Issues](imgs/integrity_stability_issues.png)

References:
* [Data Imputation](https://sites.stat.columbia.edu/gelman/arm/missing.pdf)
* [Data Integrity](https://www.varonis.com/blog/data-integrity)
* [Data Stability](https://learn.microsoft.com/en-us/azure/machine-learning/concept-model-monitoring?view=azureml-api-2)

### 3.3 Dependencies
Check 3rd-party modules that ML scripts depend on, to see if any dependencies are outdated and need to be updated.

`pip`: package installer for Python.

We can use the software tool called `pip` to install and work with Python dependencies:
* `pip list`: Return a list of all installed Python modules.
* `pip list --outdated`: Show only the outdated modules.
* `pip freeze`: Provides an output in requirements format.
* `pip show pandas`: Provide specific information an installed module. 
* `pip install pandas`: Install modules.
* `python -m pip list`: Run pip through python.

```python
import subprocess

broken=subprocess.check_output(['pip', 'check'])

with open('broken.txt', 'wb') as f:
    f.write(broken)

installed = subprocess.check_output(['pip', 'list'])

with open('installed.txt', 'wb') as f:
    f.write(installed)

requirements = subprocess.check_output(['pip', 'freeze'])

with open('requirements.txt', 'wb') as f:
    f.write(requirements)

sklearninfo=subprocess.check_output(['pip', 'show', 'scikit-learn'])

with open('sklearninfo.txt', 'wb') as f:
    f.write(sklearninfo)
```

## 4. Model Reporting & Monitoring API's

Definitions - Configuring APIs:
* **endpoint**: A specification for how API users interact with an API.
* **host**: an IP address that specifies where an API will be hosted.
* **port**: A number that users and API's both need to specify in order to interact.

Definitions - Endpoint Scripting:
* **route**: the name by which a particular endpoint can be accessed by users
* **auxiliary function**: a function that helps the rest of a script accomplish its purpose
* **return statement**: a final line in a Python function that returns a specified value

Defintions - Calling APIs:
* **localhost**: a special IP address, `127.0.0.1`, that refers to the machine where the code is currently running.
* **query string**: a string that comes after an IP address or URL, and specifies arguments to be passed to an API.
* **method**: a standard procedure for calling an API in a perticular way.
* **GET**: used to obtain information from a project.
* **POST**: a type of API called used to upload information or files to a project.

### 4.1 Calling APIs
#### 4.1.1 Command Line
You need to use the `curl` command to call API's from the terminal's command line. When you use `curl`, you need 3 things to call an API:
* An IP address or URL, like `127.0.0.1`. This IP address is called the localhost IP. It always accesses the current machine where your code is running.
* A port number, like `8000`. This needs to be the same port that is mentioned in your `app.py` configuration file.
* A query string: this is any string that you want to pass to your API to specify an endpoint and any argument your API endpoint needs.
```bash
curl 127.0.0.1:8000?user=brand
``` 
#### 4.1.2 Python Script
You can also call your API's from within a Python script. Just like a command line API call, you need to specify 3 important things:
* an API address or URL, like `127.0.0.1`. This IP address is called the localhost IP: it always accesses the current machine where your code is running.
* a port number, like 8000. This needs to be the same port that is mentioned in your `app.py` configuration file.
* a query string: this is any string that you want to pass to your API to specify an endpoint and any argument your API endpoint needs.
```python
requests.get('http://127.0.0.1:8000?user-brand').content
```

#### 4.1.3 FastAPI
| Category | FastAPI |
|----------|---------|
| Advantages | High performance and built-in support for asynchronous programming. Uses Python type hints for automatic data validation and serialization, reducing errors and improving productivity. Supports OpenAPI and JSON Schema for automatic API documentation. Simple, modern, and ideal for building high-performance APIs. |
| Disadvantages | Smaller ecosystem and community compared to more established frameworks like Flask and Django. Asynchronous programming can introduce complexity for developers unfamiliar with async concepts. May offer limited benefits for applications that do not require asynchronous functionality. |
| Use Cases | Ideal for high-performance APIs, microservices, and scalable applications. Well-suited for heavy I/O operations, real-time data processing, and streaming services. Particularly useful for projects requiring automatic validation, well-defined API contracts, and comprehensive API documentation. |

### 4.2 References
* [How to Use an API - Blog](https://technologyadvice.com/blog/information-technology/how-to-use-an-api/)